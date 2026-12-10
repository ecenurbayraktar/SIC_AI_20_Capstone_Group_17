"""Which memories may feed a conversation card (card guidelines, section 1 and section 4)."""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from typing import Any

from ml.text import normalize_memory_text


def matches_topic(text: str, topic: str) -> bool:
    """True when a normalized topic starts a word in the normalized text.

    Matching at the start of a word lets a topic stem catch Turkish suffixes
    ("hastane" matches "hastanede") without matching inside another word.
    """
    needle = normalize_memory_text(topic)
    if not needle:
        return False
    return re.search(rf"(?<!\w){re.escape(needle)}", normalize_memory_text(text)) is not None


def ineligibility_reasons(memory: Mapping[str, Any], excluded_topics: Iterable[str],
                          category: str | None = None) -> list[str]:
    """Return why a memory cannot be used for a card; an empty list means it is eligible."""
    reasons = []
    if memory["approval_status"] != "approved":
        reasons.append("not_approved")
    if memory["sensitive"]:
        reasons.append("sensitive")
    if any(matches_topic(memory["memory_text"], topic) for topic in excluded_topics):
        reasons.append("excluded_topic")
    if category is not None and category not in memory["labels"]:
        reasons.append("category_mismatch")
    return reasons
