"""Build versioned, auditable releases from author-written synthetic memories."""

import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import random
import re
from tempfile import TemporaryDirectory

from .quality import ROOT, SCHEMA_PATH, audit, distribution, is_identifier, load_json, load_memories


LEGACY_PATH = ROOT / "data" / "synthetic" / "synthetic_memories_combined_200.json"
HISTORY_PATH = Path(__file__).with_name("historical_profiles.json")
BASELINE_CONFIG = ROOT / "ml" / "artifacts" / "model_config.json"
SPLITS = ("train", "validation", "test")
DATASET_NAME = "synthetic_memories_combined_2000.json"


class QualityError(ValueError):
    """Carry the audit so a rejected batch can be recorded and corrected."""

    def __init__(self, report):
        super().__init__("Resolve validation findings and similarity reviews before publishing this dataset.")
        self.report = report


def sha256_file(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def json_text(payload):
    return json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def write_bundle(directory, datasets, manifest):
    """Stage complete output and publish it as a new directory."""
    directory = Path(directory)
    if directory.exists() or directory.is_symlink():
        raise FileExistsError(f"Output already exists: {directory}")
    directory.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".dataset-stage-", dir=directory.parent) as temporary:
        staged = Path(temporary) / "bundle"
        staged.mkdir()
        hashes = {}
        for name, memories in datasets.items():
            path = staged / name
            path.write_bytes(json_text({"memories": memories}).encode("utf-8"))
            hashes[name] = sha256_file(path)
        manifest["dataset_hashes"] = hashes
        (staged / "manifest.json").write_bytes(json_text(manifest).encode("utf-8"))
        staged.rename(directory)
    return manifest


def make_profiles(count, namespace, split, families, seed):
    """Produce fictional profile prompts with declared split and scenario families."""
    if count < 1 or not is_identifier(namespace) or split not in SPLITS:
        raise ValueError("Profiles require a positive count, an ASCII namespace and a valid split.")
    if not families or any(not is_identifier(family) for family in families):
        raise ValueError("Provide one or more ASCII scenario-family identifiers.")
    rng = random.Random(seed)
    profiles = []
    for number in range(1, count + 1):
        profiles.append({
            "profile_id": f"v2_{namespace}_p{number:04d}",
            "split": split,
            "scenario_family": rng.choice(families),
            "period_focus": rng.choice(("1960s–1970s", "1980s–1990s", "2000s–2010s", "2020s")),
            "setting_prompt": rng.choice(("rural", "small town", "urban", "rural and urban")),
            "life_stage_prompt": rng.choice(("childhood", "student years", "working years", "retirement")),
            "occupation_prompt": rng.choice(("trade", "agriculture", "service", "education", "healthcare",
                                            "transport", "office", "self-employment", "digital work")),
            "interest_prompt": rng.choice(("music", "making and repair", "reading", "sports", "cooking",
                                          "gardening", "local history", "photography")),
        })
    return {"schema_version": 1, "seed": seed, "namespace": namespace, "profiles": profiles}


def legacy_history():
    """Reconstruct and verify the frozen profile assignment against the baseline hash."""
    history = load_json(HISTORY_PATH)
    training = load_json(BASELINE_CONFIG)["training"]
    legacy = load_memories(LEGACY_PATH)
    original_bytes = LEGACY_PATH.read_bytes()
    checkout_hashes = {sha256(data).hexdigest() for data in (original_bytes, original_bytes.replace(b"\r\n", b"\n"))}
    if history["dataset_sha256"] not in checkout_hashes or history["dataset_sha256"] != training["dataset_sha256"]:
        raise ValueError("The original dataset differs from the historical split snapshot.")
    profiles = {}
    for split in SPLITS:
        for profile in history["profiles"][split]:
            if profile in profiles:
                raise ValueError(f"Duplicate historical profile: {profile}")
            profiles[profile] = split
    if set(profiles) != {row["profile_id"] for row in legacy}:
        raise ValueError("Historical profile assignments do not match the original dataset.")

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["Memory ID", "Profile ID", "Source ID", "Split"])
    for record in sorted(legacy, key=lambda row: row["memory_id"]):
        writer.writerow([record["memory_id"], record["profile_id"], record["source_id"],
                         profiles[record["profile_id"]].title()])
    fingerprint = sha256(buffer.getvalue().encode("utf-8")).hexdigest()
    if fingerprint != history["split_sha256"] or fingerprint != training["split_sha256"]:
        raise ValueError("The frozen historical split hash does not match the baseline.")
    return legacy, profiles, history


def read_reviews(path):
    if path is None:
        return {}
    reviews = {}
    for item in load_json(path)["distinct_events"]:
        identifiers, reason = item["memory_ids"], item["reason"]
        text_hashes = item["text_sha256"]
        if (not isinstance(identifiers, list) or len(identifiers) != 2
                or any(not is_identifier(identifier) for identifier in identifiers)
                or identifiers[0] == identifiers[1] or not isinstance(reason, str) or not reason.strip()):
            raise ValueError("A review requires two different memory IDs and a reason.")
        if (not isinstance(text_hashes, dict) or set(text_hashes) != set(identifiers)
                or any(not isinstance(value, str) or not re.fullmatch(r"[a-f0-9]{64}", value)
                       for value in text_hashes.values())):
            raise ValueError("Copy both normalized text hashes from the similarity report when reviewing a pair.")
        pair = tuple(sorted(identifiers))
        if pair in reviews:
            raise ValueError(f"Duplicate similarity review: {pair}")
        reviews[pair] = {"reason": reason.strip(), "text_sha256": text_hashes}
    return reviews


def read_rejections(path, section, id_key):
    if path is None:
        return {}
    result = {}
    for item in load_json(path)[section]:
        identifier, reason = item[id_key], item["reason"]
        if not is_identifier(identifier) or not isinstance(reason, str) or not reason.strip():
            raise ValueError(f"{section}: each entry requires {id_key} and a reason.")
        if identifier in result:
            raise ValueError(f"Duplicate rejection entry: {identifier}")
        result[identifier] = reason.strip()
    return result


def require_quality(memories, references, reviews, threshold):
    report = audit(memories, references=references, reviewed_pairs=reviews, threshold=threshold)
    if report["issues"] or report["unresolved_candidates"]:
        raise QualityError(report)
    return report


def previous_reviews(report):
    return {tuple(pair["memory_ids"]): {"reason": pair["review"]["reason"], "text_sha256": pair["text_sha256"]}
            for pair in report["near_duplicate_candidates"] if "review" in pair}


def ingest(notes_path, profile_paths, output, *, batch_id, seed, method, reviews, threshold, rejections=None):
    """Turn an authored batch into a checked schema-only dataset and manifest."""
    if not is_identifier(batch_id) or batch_id == "legacy" or not method.strip():
        raise ValueError("Use a new ASCII batch ID and describe the drafting method.")
    legacy, _, _ = legacy_history()
    profiles = {}
    for path in profile_paths:
        for profile in load_json(path)["profiles"]:
            identifier = profile["profile_id"]
            if not is_identifier(identifier) or identifier in profiles:
                raise ValueError(f"Invalid or duplicate profile ID: {identifier!r}")
            if profile["split"] not in SPLITS or not is_identifier(profile["scenario_family"]):
                raise ValueError(f"Invalid split or scenario family for {identifier}.")
            profiles[identifier] = profile
    if {row["profile_id"] for row in legacy} & profiles.keys():
        raise ValueError("An authored batch must use fresh profile IDs.")

    drafts = load_json(notes_path)["drafts"]
    if not isinstance(drafts, list) or not drafts:
        raise ValueError("Provide at least one authored draft.")
    expected = {"draft_id", "profile_id", "scenario_id", "memory_text", "labels"}
    draft_ids, event_ids = set(), set()
    for draft in drafts:
        if not isinstance(draft, dict) or set(draft) != expected:
            raise ValueError(f"Each draft must contain exactly: {', '.join(sorted(expected))}.")
        draft_id, event_id = draft["draft_id"], draft["scenario_id"]
        if not is_identifier(draft_id) or draft_id in draft_ids:
            raise ValueError(f"Invalid or duplicate draft ID: {draft_id!r}")
        if not is_identifier(event_id) or event_id in event_ids:
            raise ValueError(f"Invalid or repeated event ID: {event_id!r}")
        if not is_identifier(draft["profile_id"]) or draft["profile_id"] not in profiles:
            raise ValueError(f"Unknown profile for draft {draft_id}.")
        draft_ids.add(draft_id)
        event_ids.add(event_id)
    rejected = read_rejections(rejections, "rejected_drafts", "draft_id")
    if draft_ids & rejected.keys():
        raise ValueError("An accepted draft also appears in the rejection log.")

    ordered = sorted(drafts, key=lambda draft: draft["draft_id"])
    random.Random(seed).shuffle(ordered)
    records, provenance = [], []
    for number, draft in enumerate(ordered, start=1):
        profile = profiles[draft["profile_id"]]
        memory_id = f"v2_{batch_id}_m{number:04d}"
        records.append({
            "memory_id": memory_id,
            "profile_id": draft["profile_id"],
            "memory_text": draft["memory_text"],
            "labels": draft["labels"],
            "approval_status": "approved",
            "sensitive": False,
            "source_id": f"v2_{batch_id}_s{number:04d}",
            "is_synthetic": True,
        })
        provenance.append({
            "memory_id": memory_id,
            "profile_id": draft["profile_id"],
            "split": profile["split"],
            "scenario_family": profile["scenario_family"],
            "scenario_id": draft["scenario_id"],
            "draft_id": draft["draft_id"],
            "batch_id": batch_id,
        })

    check_assignments(records, provenance)
    report = require_quality(records, legacy, reviews, threshold)
    manifest = {
        "schema_version": 1,
        "kind": "batch",
        "dataset": "memories.json",
        "batch_id": batch_id,
        "method": method,
        "seed": seed,
        "draft_source_sha256": sha256_file(notes_path),
        "profile_source_sha256": [sha256_file(path) for path in profile_paths],
        "rejected_drafts": rejected,
        "provenance": provenance,
        "quality": report,
    }
    return write_bundle(output, {"memories.json": records}, manifest)


def revise_drafts(drafts_path, revisions_path, output):
    """Apply a reviewed text revision log to one drafts file and write the result to a new path.

    Each change names a draft, the exact text it replaces and the new text. Labels, profiles and
    event IDs stay as they are, so a revised note keeps its split and provenance. The revised batch
    then goes through ingest again, with the same seed, for the duplicate and similarity checks.
    """
    drafts_path, output = Path(drafts_path), Path(output)
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Output already exists: {output}")
    log = load_json(revisions_path)
    if not is_identifier(log.get("revision_id")):
        raise ValueError("A revision log needs an ASCII revision_id.")
    payload = load_json(drafts_path)
    by_id = {draft["draft_id"]: draft for draft in payload["drafts"]}
    target = drafts_path.resolve()
    entries = [entry for entry in log["revisions"] if (ROOT / entry["drafts"]).resolve() == target]
    if len(entries) != 1:
        raise ValueError(f"The revision log must list {drafts_path} exactly once.")
    seen = set()
    for change in entries[0]["changes"]:
        draft_id, old, new = change["draft_id"], change["old_text"], change["new_text"]
        if draft_id in seen or draft_id not in by_id:
            raise ValueError(f"Unknown or repeated draft in revision log: {draft_id!r}")
        if by_id[draft_id]["memory_text"] != old:
            raise ValueError(f"Draft {draft_id} no longer matches the logged original text.")
        if not isinstance(new, str) or not new.strip() or new == old:
            raise ValueError(f"Draft {draft_id} needs a new, non-empty text.")
        by_id[draft_id]["memory_text"] = new
        seen.add(draft_id)
    text = json_text(payload)
    if b"\r\n" in drafts_path.read_bytes():
        text = text.replace("\n", "\r\n")  # Keep the source's line endings so diffs show only the edits.
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("xb") as handle:
        handle.write(text.encode("utf-8"))
    return {"file": str(output), "revision_id": log["revision_id"], "revised": len(seen)}


def read_bundle(directory, kind):
    root = Path(directory)
    manifest = load_json(root / "manifest.json")
    name = manifest["dataset"]
    if manifest["kind"] != kind or not isinstance(name, str) or not re.fullmatch(r"[\w-]+\.json", name, re.ASCII):
        raise ValueError(f"Expected a {kind} bundle at {directory}.")
    data_path = root / name
    if sha256_file(data_path) != manifest["dataset_hashes"][name]:
        raise ValueError(f"Dataset hash mismatch at {directory}.")
    return load_memories(data_path), manifest


def check_assignments(records, provenance):
    by_memory = {}
    profile_splits, family_splits = {}, {}
    event_ids = set()
    for entry in provenance:
        memory_id, profile_id, split = entry["memory_id"], entry["profile_id"], entry["split"]
        if (not is_identifier(memory_id) or not is_identifier(profile_id)
                or split not in SPLITS or memory_id in by_memory):
            raise ValueError(f"Invalid or repeated split assignment for {memory_id}.")
        by_memory[memory_id] = entry
        if profile_splits.setdefault(profile_id, split) != split:
            raise ValueError(f"Profile crosses splits: {profile_id}")
        family = entry.get("scenario_family")
        if family is not None and (not is_identifier(family) or family_splits.setdefault(family, split) != split):
            raise ValueError(f"Scenario family crosses splits or is invalid: {family}")
        event_id = entry.get("scenario_id")
        if event_id is not None:
            if not is_identifier(event_id) or event_id in event_ids:
                raise ValueError(f"Repeated or invalid event ID: {event_id}")
            event_ids.add(event_id)
    if (len(by_memory) != len(records)
            or set(by_memory) != {row["memory_id"] for row in records}
            or any(by_memory[row["memory_id"]]["profile_id"] != row["profile_id"] for row in records)):
        raise ValueError("Manifest assignments must match every dataset record.")
    return by_memory


def check_legacy_assignments(records, provenance, legacy, historical):
    by_memory = check_assignments(records, provenance)
    original = {row["memory_id"]: row for row in legacy}
    for row in records:
        identifier = row["memory_id"]
        entry = by_memory[identifier]
        profile = row["profile_id"]
        if historical.get(profile) == "test":
            raise ValueError(f"Historical test profile is reserved: {profile}")
        if entry["batch_id"] == "legacy":
            if original.get(identifier) != row or entry["split"] != historical.get(profile):
                raise ValueError(f"Retained original record or split differs from baseline: {identifier}")
        else:
            if profile in historical or identifier in original or not entry.get("scenario_family") or not entry.get("scenario_id"):
                raise ValueError(f"New record needs a fresh profile and complete provenance: {identifier}")
            if row.get("approval_status") != "approved" or row.get("sensitive") is not False:
                raise ValueError(f"New records must be cleared for synthetic classification development: {identifier}")
    return by_memory


def merge_batches(batch_paths, output, *, include_legacy, reviews, threshold, exclusions=None):
    """Merge checked batches and eligible originals without editing input files."""
    legacy, historical, history = legacy_history()
    omitted = read_rejections(exclusions, "excluded_records", "memory_id")
    eligible = {row["memory_id"] for row in legacy if historical[row["profile_id"]] != "test"}
    if omitted and (not include_legacy or not omitted.keys() <= eligible):
        raise ValueError("Legacy exclusions must refer to eligible original records in an include-legacy release.")

    records, provenance = [], []
    if include_legacy:
        for row in legacy:
            identifier = row["memory_id"]
            if identifier in eligible and identifier not in omitted:
                records.append(row)
                provenance.append({"memory_id": identifier, "profile_id": row["profile_id"],
                                   "split": historical[row["profile_id"]], "batch_id": "legacy"})

    batches, inherited_reviews = {}, {}
    for path in batch_paths:
        memories, manifest = read_bundle(path, "batch")
        batch_id = manifest["batch_id"]
        if not is_identifier(batch_id) or batch_id == "legacy" or batch_id in batches:
            raise ValueError(f"Batch ID is reserved, invalid, or repeated: {batch_id!r}")
        if any(entry["batch_id"] != batch_id for entry in manifest["provenance"]):
            raise ValueError(f"Provenance names the wrong batch: {batch_id}")
        check_assignments(memories, manifest["provenance"])
        records.extend(memories)
        provenance.extend(manifest["provenance"])
        inherited_reviews.update(previous_reviews(manifest["quality"]))
        batches[batch_id] = {key: manifest[key] for key in
                             ("method", "seed", "draft_source_sha256", "profile_source_sha256",
                              "dataset_hashes", "rejected_drafts", "quality")}

    by_memory = check_legacy_assignments(records, provenance, legacy, historical)
    if not records:
        raise ValueError("Cannot merge an empty release.")
    references = [row for row in legacy if row["memory_id"] not in by_memory]
    report = require_quality(records, references, {**inherited_reviews, **reviews}, threshold)
    manifest = {
        "schema_version": 1,
        "dataset_version": "v2",
        "kind": "release",
        "dataset": DATASET_NAME,
        "historical_source": {
            "dataset_sha256": history["dataset_sha256"],
            "split_sha256": history["split_sha256"],
            "retained_memories": sum(entry["batch_id"] == "legacy" for entry in provenance),
            "reserved_test_profiles": len(history["profiles"]["test"]),
            "excluded_records": omitted,
        },
        "batches": batches,
        "provenance": provenance,
        "quality": report,
    }
    return write_bundle(output, {DATASET_NAME: records}, manifest)


def freeze_splits(release, output, *, reviews, threshold):
    """Publish predeclared, profile-disjoint files and their reproducibility metadata."""
    records, release_manifest = read_bundle(release, "release")
    legacy, historical, _ = legacy_history()
    provenance = release_manifest["provenance"]
    assignments = check_legacy_assignments(records, provenance, legacy, historical)
    references = [row for row in legacy if row["memory_id"] not in assignments]
    report = require_quality(records, references, {**previous_reviews(release_manifest["quality"]), **reviews}, threshold)
    partitions = {split: [] for split in SPLITS}
    for record in records:
        partitions[assignments[record["memory_id"]]["split"]].append(record)
    if any(not records_in_split for records_in_split in partitions.values()):
        raise ValueError("Freezing requires nonempty training, validation and independent test sets.")
    labels = load_json(SCHEMA_PATH)["labels"]
    manifest = {
        "schema_version": 1,
        "kind": "splits",
        "dataset_version": release_manifest["dataset_version"],
        "release_dataset_sha256": release_manifest["dataset_hashes"][release_manifest["dataset"]],
        "release_manifest_sha256": sha256_file(Path(release) / "manifest.json"),
        "historical_source": release_manifest["historical_source"],
        "assignments": provenance,
        "distribution": {split: distribution(rows, labels) for split, rows in partitions.items()},
        "quality": report,
    }
    datasets = {f"{split}.json": rows for split, rows in partitions.items()}
    return write_bundle(output, datasets, manifest)
