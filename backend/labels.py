"""Category labels and the rule that OTHER stands alone."""

from __future__ import annotations

from typing import Literal

Label = Literal["FAMILY", "CAREER", "HOBBY", "TRAVEL", "FOOD", "OTHER"]
LABELS: tuple[str, ...] = ("FAMILY", "CAREER", "HOBBY", "TRAVEL", "FOOD", "OTHER")


def canonical_labels(labels: list[str]) -> list[str]:
    """Deduplicate, order as in LABELS and enforce the labeling guide's rules."""
    unique = set(labels)
    unknown = unique - set(LABELS)
    if unknown:
        raise ValueError(f"Unknown labels: {sorted(unknown)}")
    if not unique:
        raise ValueError("At least one label is required.")
    if "OTHER" in unique and len(unique) > 1:
        raise ValueError("OTHER cannot be combined with another label.")
    return [label for label in LABELS if label in unique]
