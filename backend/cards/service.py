"""Turn eligible memories into one card: Gemini first, the fixed template when the draft fails."""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from backend.cards.checks import check_card
from backend.cards.drafts import CardContext, parse_draft
from backend.cards.templates import template_card

logger = logging.getLogger(__name__)

CardDrafter = Callable[[CardContext], Any]


def make_card(sources: Sequence[Mapping[str, Any]], *, profile_id: int, address: str,
              excluded_topics: Sequence[str], category: str, drafter: CardDrafter | None) -> dict[str, Any]:
    """Return the card fields plus `origin`, `flags`, `needs_review` and why a Gemini draft was not used."""
    check_args = {"profile_id": profile_id, "excluded_topics": excluded_topics, "address": address}
    draft_rejections: list[str]
    if drafter is None:
        draft_rejections = ["gemini_unavailable"]
    else:
        context = CardContext(address=address, category=category,
                              sources=[{"id": s["id"], "memory_text": s["memory_text"]} for s in sources])
        try:
            raw = drafter(context)
        except Exception:
            logger.warning("Gemini draft failed; using the template.", exc_info=True)
            draft_rejections = ["gemini_error"]
        else:
            draft = parse_draft(raw)
            if draft is None:
                draft_rejections = ["invalid_draft"]
            else:
                result = check_card(draft, sources, **check_args)
                if not result.rejections:
                    return _card(draft, "gemini", result.flags, [])
                draft_rejections = result.rejections

    draft = template_card(category, address, [source["id"] for source in sources])
    return _card(draft, "template", check_card(draft, sources, **check_args).flags, draft_rejections)


def _card(draft, origin: str, flags: list[str], draft_rejections: list[str]) -> dict[str, Any]:
    return {"opener": draft.opener, "question": draft.question, "choices": draft.choices,
            "source_ids": draft.source_ids, "origin": origin, "flags": flags, "needs_review": bool(flags),
            "draft_rejections": draft_rejections}
