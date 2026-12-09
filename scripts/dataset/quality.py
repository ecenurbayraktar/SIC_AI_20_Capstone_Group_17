"""Validate the documented memory shape and audit synthetic text quality."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import re
from statistics import median

from ml.inference import normalize_memory_text


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "data" / "hatiranyeter_dataset_schema.json"
WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")
IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
PRIVATE_PATTERN = re.compile(
    r"[\w.+-]+@[\w.-]+\.\w{2,}|(?<!\d)\d{10,11}(?!\d)"
    r"|(?<!\w)(?:\+90[\s-]*|0[\s-]*)\d{3}[\s-]+\d{3}[\s-]+\d{2}[\s-]+\d{2}(?!\d)"
)


def load_json(path):
    """Read JSON and reject repeated object keys."""
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"{path}: duplicate JSON key {key!r}")
            result[key] = value
        return result

    return json.loads(Path(path).read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object)


def load_memories(path):
    data = load_json(path)
    if not isinstance(data, dict) or set(data) != {"memories"} or not isinstance(data["memories"], list):
        raise ValueError(f"{path}: expected a JSON object containing a memories list")
    return data["memories"]


def is_identifier(value):
    return isinstance(value, str) and IDENTIFIER.fullmatch(value) is not None


def record_issues(record, fields, labels):
    if not isinstance(record, dict):
        return ["Record must be a JSON object."]
    issues = []
    for field, example in fields.items():
        value = record.get(field)
        if type(value) is not type(example):
            issues.append(f"{field} must be {type(example).__name__}.")
        elif isinstance(value, str) and not value.strip():
            issues.append(f"{field} must contain a value.")
    if extra := sorted(record.keys() - fields.keys()):
        issues.append(f"Unexpected fields: {', '.join(extra)}.")
    for key in ("memory_id", "profile_id", "source_id"):
        if not is_identifier(record.get(key)):
            issues.append(f"{key} must be a stable ASCII identifier.")
    assigned = record.get("labels")
    if isinstance(assigned, list):
        if not assigned or any(not isinstance(label, str) or label not in labels for label in assigned):
            issues.append("labels must contain one or more supported categories.")
        elif len(set(assigned)) != len(assigned):
            issues.append("labels must be unique within a memory.")
        if "OTHER" in assigned and len(assigned) > 1:
            issues.append("OTHER must be the only label when it is used.")
    if record.get("is_synthetic") is not True:
        issues.append("The record must be explicitly synthetic.")
    text = record.get("memory_text")
    if isinstance(text, str):
        if not 8 <= len(WORD.findall(text)) <= 45:
            issues.append("memory_text must contain 8 to 45 words.")
        if PRIVATE_PATTERN.search(text):
            issues.append("memory_text contains a possible email, phone number, or long identifier.")
    return issues


def near_matches(memories, references, threshold):
    """Screen new-new and new-reference pairs for lexical similarity."""
    if not memories or len(memories) + len(references) < 2:
        return []
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.neighbors import NearestNeighbors

    rows = [*memories, *references]
    texts = [normalize_memory_text(row["memory_text"]) for row in rows]
    text_hashes = [sha256(text.encode("utf-8")).hexdigest() for text in texts]
    vectors = TfidfVectorizer(
        analyzer="char_wb", ngram_range=(3, 5), lowercase=False,
    ).fit_transform(texts)
    search = NearestNeighbors(metric="cosine", algorithm="brute").fit(vectors)
    distances, neighbors = search.radius_neighbors(vectors[:len(memories)], radius=1 - threshold)
    candidates = []
    for left, (scores, indices) in enumerate(zip(distances, neighbors)):
        for distance, right in zip(scores, indices):
            if right <= left or texts[left] == texts[right]:
                continue
            candidates.append({
                "memory_ids": sorted([rows[left]["memory_id"], rows[right]["memory_id"]]),
                "text_sha256": {rows[index]["memory_id"]: text_hashes[index] for index in (left, right)},
                "similarity": round(1 - float(distance), 6),
                "reference_match": bool(right >= len(memories)),
            })
    return sorted(candidates, key=lambda row: (-row["similarity"], row["memory_ids"]))


def distribution(memories, labels):
    lengths = [len(WORD.findall(record["memory_text"])) for record in memories]
    profiles = Counter(record["profile_id"] for record in memories)
    cardinality = Counter(len(record["labels"]) for record in memories)
    counts = Counter(label for record in memories for label in record["labels"])
    cooccurrence = {label: dict.fromkeys(labels, 0) for label in labels}
    for record in memories:
        for left, right in combinations(record["labels"], 2):
            cooccurrence[left][right] += 1
            cooccurrence[right][left] += 1
    for label in labels:
        cooccurrence[label][label] = counts[label]

    bands = ((8, 13), (14, 24), (25, 35), (36, 45))
    prefixes = Counter(record["source_id"].split("_", 1)[0] for record in memories)
    return {
        "memories": len(memories),
        "profiles": len(profiles),
        "label_counts": {label: counts[label] for label in labels},
        "label_cooccurrence": cooccurrence,
        "labels_per_memory": dict(sorted(cardinality.items())),
        "multilabel_share": round(
            sum(count for labels_per_row, count in cardinality.items() if labels_per_row > 1)
            / len(memories), 4,
        ) if memories else 0.0,
        "memories_per_profile": dict(sorted(Counter(profiles.values()).items())),
        "word_lengths": {
            "minimum": min(lengths, default=None),
            "median": median(lengths) if lengths else None,
            "maximum": max(lengths, default=None),
            "bands": {f"{low}-{high}": sum(low <= length <= high for length in lengths) for low, high in bands},
        },
        "source_prefixes": dict(sorted(prefixes.items())),
        "approval_status": dict(sorted(Counter(row["approval_status"] for row in memories).items())),
        "sensitivity": dict(sorted(Counter(str(row["sensitive"]).lower() for row in memories).items())),
    }


def audit(memories, *, references=(), reviewed_pairs=None, threshold=0.50):
    """Return blocking issues, statistics, and possible duplicate pairs for review."""
    if not 0 < threshold < 1:
        raise ValueError("Similarity threshold must be between 0 and 1.")
    schema = load_json(SCHEMA_PATH)
    labels, fields = schema["labels"], schema["record_example"]
    issues, valid = [], []
    reviewed_pairs = reviewed_pairs or {}
    references = list(references)
    for number, row in enumerate(references, start=1):
        if reasons := record_issues(row, fields, labels):
            raise ValueError(f"Invalid reference row {number}: {' '.join(reasons)}")
    for number, row in enumerate(memories, start=1):
        reasons = record_issues(row, fields, labels)
        if reasons:
            issues.append({"row": number, "memory_id": row.get("memory_id") if isinstance(row, dict) else None,
                           "reasons": reasons})
        else:
            valid.append(row)

    exact_checks = {
        "memory_id": lambda row: row["memory_id"],
        "source_id": lambda row: row["source_id"],
        "normalized_text": lambda row: normalize_memory_text(row["memory_text"]),
    }
    for field, key in exact_checks.items():
        groups = defaultdict(list)
        reference_keys = {key(row): row["memory_id"] for row in references}
        for row in valid:
            value = key(row)
            groups[value].append(row["memory_id"])
            if value in reference_keys:
                issues.append({"field": field, "memory_ids": [row["memory_id"], reference_keys[value]],
                               "reason": "Exact match with a reference record."})
        for identifiers in groups.values():
            if len(identifiers) > 1:
                issues.append({"field": field, "memory_ids": identifiers, "reason": "Exact duplicate."})

    candidates = near_matches(valid, references, threshold)
    for pair in candidates:
        review = reviewed_pairs.get(tuple(pair["memory_ids"]))
        if review and review["text_sha256"] == pair["text_sha256"]:
            pair["review"] = {"decision": "distinct_events", "reason": review["reason"]}

    return {
        "records_checked": len(memories),
        "records_with_valid_fields": len(valid),
        "reference_records_checked": len(references),
        "similarity_threshold": threshold,
        "issues": issues,
        "near_duplicate_candidates": candidates,
        "unresolved_candidates": sum("review" not in pair for pair in candidates),
        "distribution": distribution(valid, labels),
    }
