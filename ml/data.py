"""Load, validate and encode HatıranYeter memory records."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from ml.text import normalize_memory_text

LABELS = ("FAMILY", "CAREER", "HOBBY", "TRAVEL", "FOOD", "OTHER")
SPECIFIC_LABELS = LABELS[:-1]
DEFAULT_DATASET = Path(__file__).resolve().parents[1] / "data" / "synthetic" / "synthetic_memories_combined_200.json"
FIELD_TYPES = {
    "memory_id": str,
    "profile_id": str,
    "memory_text": str,
    "labels": list,
    "approval_status": str,
    "sensitive": bool,
    "source_id": str,
    "is_synthetic": bool,
}
MIN_WORDS, MAX_WORDS = 8, 45


@dataclass(frozen=True)
class Issue:
    memory_id: str
    problem: str
    blocking: bool = True

    def __str__(self) -> str:
        return f"[{'ERROR' if self.blocking else 'WARN'}] {self.memory_id}: {self.problem}"


def load_records(path: str | Path = DEFAULT_DATASET) -> list[dict]:
    """Read a dataset file of the form {"memories": [...]}."""
    data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("memories"), list):
        raise ValueError("Expected a JSON object with a 'memories' list.")
    return data["memories"]


def _label_issues(memory_id: str, labels: list) -> list[Issue]:
    issues = []
    if not labels:
        issues.append(Issue(memory_id, "no labels"))
    unknown = [label for label in labels if label not in LABELS]
    if unknown:
        issues.append(Issue(memory_id, f"unknown labels {unknown}"))
    if len(set(map(str, labels))) != len(labels):
        issues.append(Issue(memory_id, "repeated label"))
    if "OTHER" in labels and len(labels) > 1:
        issues.append(Issue(memory_id, "OTHER combined with another label"))
    return issues


def validate_records(records: list[dict]) -> list[Issue]:
    """Check fields, labels, duplicates and the v1.1 length range.

    Blocking issues stop training; warnings are reported for review.
    """
    issues: list[Issue] = []
    seen = {"memory_id": Counter(), "source_id": Counter(), "normalized text": Counter()}
    for row, item in enumerate(records, start=1):
        if not isinstance(item, dict):
            issues.append(Issue(f"row {row}", "record is not a JSON object"))
            continue
        memory_id = str(item.get("memory_id") or f"row {row}")
        for field, expected in FIELD_TYPES.items():
            if field not in item:
                issues.append(Issue(memory_id, f"missing field '{field}'"))
            elif type(item[field]) is not expected:
                issues.append(Issue(memory_id, f"field '{field}' should be {expected.__name__}"))
        if isinstance(item.get("labels"), list):
            issues.extend(_label_issues(memory_id, item["labels"]))
        text = item.get("memory_text")
        if isinstance(text, str):
            words = len(text.split())
            if words == 0:
                issues.append(Issue(memory_id, "empty text"))
            elif not MIN_WORDS <= words <= MAX_WORDS:
                issues.append(Issue(memory_id, f"{words} words, outside {MIN_WORDS}-{MAX_WORDS}", blocking=False))
            seen["normalized text"][normalize_memory_text(text)] += 1
        for field in ("memory_id", "source_id"):
            if isinstance(item.get(field), str):
                seen[field][item[field]] += 1
    for name, counter in seen.items():
        for value, count in counter.items():
            if count > 1:
                issues.append(Issue(value[:40], f"duplicate {name} ({count} records)"))
    return issues


def encode(records: list[dict]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return normalized texts, a 0/1 matrix over SPECIFIC_LABELS and profile groups.

    OTHER is not a target column: a memory is OTHER when no specific label applies.
    """
    texts = np.array([normalize_memory_text(r["memory_text"]) for r in records], dtype=object)
    targets = np.array([[int(label in r["labels"]) for label in SPECIFIC_LABELS] for r in records], dtype=int)
    groups = np.array([r["profile_id"] for r in records], dtype=object)
    return texts, targets, groups


def with_other(targets: np.ndarray) -> np.ndarray:
    """Append the derived OTHER column (1 when no specific label is set)."""
    other = (np.asarray(targets).sum(axis=1) == 0).astype(int)[:, None]
    return np.hstack([targets, other])
