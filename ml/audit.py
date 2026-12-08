"""List memories whose labels the classifier confidently disputes.

Usage, from the repository root:

    python -m ml.audit --out docs/reviews/2026-12-08-label-audit.md

Probabilities are out-of-fold (profile-grouped), so a memory is never scored by
a model that saw it. A row is listed when a missing label scores at least
``margin`` above its threshold, or a present label at least ``margin`` below it.
The default margin is 0.10 because, with about 160 training notes, scores stay
between roughly 0.3 and 0.7.
The report is a review aid: labels change only after a person approves a row.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from ml.data import DEFAULT_DATASET, SPECIFIC_LABELS, encode, load_records
from ml.train import out_of_fold_probabilities, shuffled_groups, tune_thresholds


def disagreements(records: list[dict], probabilities: np.ndarray, thresholds: np.ndarray,
                  margin: float = 0.25) -> list[dict]:
    rows = []
    for record, scores in zip(records, probabilities):
        add, remove, gaps = [], [], []
        for j, label in enumerate(SPECIFIC_LABELS):
            gap = scores[j] - thresholds[j]
            if label not in record["labels"] and gap >= margin:
                add.append(label)
                gaps.append(gap)
            elif label in record["labels"] and -gap >= margin:
                remove.append(label)
                gaps.append(-gap)
        if add or remove:
            rows.append({
                "memory_id": record["memory_id"],
                "memory_text": record["memory_text"],
                "labels": list(record["labels"]),
                "suggest_add": add,
                "suggest_remove": remove,
                "scores": {label: round(float(s), 2) for label, s in zip(SPECIFIC_LABELS, scores)},
                "strength": round(float(max(gaps)), 3),
            })
    return sorted(rows, key=lambda row: row["strength"], reverse=True)


def render_markdown(rows: list[dict], total: int) -> str:
    lines = [
        "| Memory | Text | Current labels | Model suggests | Scores |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        suggestion = ", ".join([f"+{label}" for label in row["suggest_add"]] +
                               [f"−{label}" for label in row["suggest_remove"]])
        scores = ", ".join(f"{label} {score:.2f}" for label, score in row["scores"].items())
        lines.append(f"| {row['memory_id']} | {row['memory_text']} | {', '.join(row['labels'])} | {suggestion} | {scores} |")
    return f"{len(rows)} of {total} memories are listed.\n\n" + "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="List memories whose labels the classifier confidently disputes.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--margin", type=float, default=0.10)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    records = load_records(args.data)
    texts, targets, groups = encode(records)
    probabilities = out_of_fold_probabilities(
        texts, targets, shuffled_groups(groups, np.random.default_rng(args.seed)), args.folds)
    table = render_markdown(disagreements(records, probabilities, tune_thresholds(probabilities, targets), args.margin),
                            total=len(records))
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(table, encoding="utf-8")
    print(table)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
