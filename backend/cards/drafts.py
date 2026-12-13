"""The card fields every source of cards (Gemini or a template) produces."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CardContext:
    """What a drafter sees: the form of address, the category and the eligible sources (id and text only)."""

    address: str
    category: str
    sources: list[dict[str, Any]]


@dataclass
class CardDraft:
    opener: str
    question: str
    choices: list[str] = field(default_factory=list)
    source_ids: list[int] = field(default_factory=list)

    def texts(self) -> list[str]:
        return [self.opener, self.question, *self.choices]


def parse_draft(raw: Any) -> CardDraft | None:
    """Read a model's output (a dict or JSON text); return None when it is not a usable card."""
    if isinstance(raw, str):
        try:
            raw = json.loads(raw)
        except ValueError:
            return None
    if not isinstance(raw, dict):
        return None
    opener, question = raw.get("opener"), raw.get("question")
    choices, source_ids = raw.get("choices", []), raw.get("source_ids")
    if not (isinstance(opener, str) and opener.strip() and isinstance(question, str) and question.strip()):
        return None
    if not (isinstance(choices, list) and all(isinstance(choice, str) and choice.strip() for choice in choices)):
        return None
    if not (isinstance(source_ids, list)
            and all(isinstance(i, int) and not isinstance(i, bool) for i in source_ids)):
        return None
    return CardDraft(opener=opener.strip(), question=question.strip(),
                     choices=[choice.strip() for choice in choices], source_ids=list(source_ids))
