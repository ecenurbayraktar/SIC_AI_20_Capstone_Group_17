"""Command-line interface for the synthetic dataset workflow."""

import argparse
from pathlib import Path
import sys

from .pipeline import (
    QualityError, SPLITS, freeze_splits, ingest, json_text, legacy_history,
    make_profiles, merge_batches, read_reviews, revise_drafts, sha256_file,
)
from .quality import audit, load_memories


def audit_arguments(command):
    command.add_argument("--threshold", type=float, default=0.50, help="Cosine similarity cutoff for review")
    command.add_argument("--reviews", type=Path, help="Reviewed pairs confirmed to describe distinct events")


def parser():
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)

    profiles = commands.add_parser("profiles", help="Create fictional profile prompts")
    profiles.add_argument("--count", type=int, required=True)
    profiles.add_argument("--namespace", required=True)
    profiles.add_argument("--split", choices=SPLITS, required=True)
    profiles.add_argument("--scenario-family", action="append", required=True)
    profiles.add_argument("--seed", type=int, required=True)
    profiles.add_argument("--out", type=Path, required=True)

    batch = commands.add_parser("ingest", help="Validate and package authored notes")
    batch.add_argument("notes", type=Path)
    batch.add_argument("--profiles", type=Path, action="append", required=True)
    batch.add_argument("--batch-id", required=True)
    batch.add_argument("--seed", type=int, required=True)
    batch.add_argument("--method", required=True)
    batch.add_argument("--rejections", type=Path, help="Log of drafts excluded before acceptance")
    batch.add_argument("--out-dir", type=Path, required=True)
    audit_arguments(batch)

    for name, help_text in (("validate", "Audit a dataset and fail on blocking findings"),
                            ("report", "Print the dataset audit and distribution tables as JSON")):
        command = commands.add_parser(name, help=help_text)
        command.add_argument("dataset", type=Path)
        command.add_argument("--against", type=Path, action="append", default=[],
                             help="Additional datasets to use as duplicate references")
        audit_arguments(command)

    merge = commands.add_parser("merge", help="Combine checked batches into a v2 release")
    merge.add_argument("--batch", type=Path, action="append", required=True)
    merge.add_argument("--include-legacy", action="store_true", help="Retain eligible original train/validation records")
    merge.add_argument("--legacy-exclusions", type=Path, help="Reviewed original IDs excluded from this release")
    merge.add_argument("--out-dir", type=Path, required=True)
    audit_arguments(merge)

    split = commands.add_parser("split", help="Freeze planned profile-disjoint partitions")
    split.add_argument("release", type=Path)
    split.add_argument("--out-dir", type=Path, required=True)
    audit_arguments(split)
    revise = commands.add_parser("revise", help="Apply a reviewed text revision log to a drafts file")
    revise.add_argument("drafts", type=Path)
    revise.add_argument("--revisions", type=Path, required=True)
    revise.add_argument("--out", type=Path, required=True)
    commands.add_parser("history", help="Verify the frozen original profile assignments")
    return root


def run(args):
    if args.command == "profiles":
        payload = make_profiles(args.count, args.namespace, args.split, args.scenario_family, args.seed)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("xb") as output:
            output.write(json_text(payload).encode("utf-8"))
        return {"file": str(args.out), "profiles": len(payload["profiles"])}, 0

    if args.command == "revise":
        return revise_drafts(args.drafts, args.revisions, args.out), 0

    if args.command == "history":
        _, _, history = legacy_history()
        return history, 0

    reviews = read_reviews(args.reviews)
    if args.command in {"validate", "report"}:
        references = [row for path in args.against for row in load_memories(path)]
        result = audit(load_memories(args.dataset), references=references,
                       reviewed_pairs=reviews, threshold=args.threshold)
        result["dataset_sha256"] = sha256_file(args.dataset)
        ready = not result["issues"] and not result["unresolved_candidates"] and result["records_checked"] > 0
        result["ready"] = ready
        return result, int(args.command == "validate" and not ready)

    if args.command == "ingest":
        result = ingest(args.notes, args.profiles, args.out_dir, batch_id=args.batch_id,
                        seed=args.seed, method=args.method, reviews=reviews,
                        threshold=args.threshold, rejections=args.rejections)
    elif args.command == "merge":
        result = merge_batches(args.batch, args.out_dir, include_legacy=args.include_legacy,
                               reviews=reviews, threshold=args.threshold, exclusions=args.legacy_exclusions)
    else:
        result = freeze_splits(args.release, args.out_dir, reviews=reviews, threshold=args.threshold)
    return {"output": str(args.out_dir), "kind": result["kind"],
            "dataset_hashes": result["dataset_hashes"]}, 0


def main():
    try:
        result, exit_code = run(parser().parse_args())
    except QualityError as error:
        print(json_text({"error": str(error), "audit": error.report}), end="")
        return 1
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Dataset workflow error: {error}", file=sys.stderr)
        return 1
    print(json_text(result), end="")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
