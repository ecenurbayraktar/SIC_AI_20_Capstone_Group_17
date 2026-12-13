"""Fixed templates used when Gemini's draft is rejected or Gemini is unavailable."""

from __future__ import annotations

import pytest

from backend.cards.checks import check_card
from backend.cards.templates import TEMPLATES, template_card
from backend.labels import LABELS

SOURCE = {"id": 5, "profile_id": 1, "approval_status": "approved", "sensitive": False, "labels": ["FAMILY"],
          "memory_text": "Annemle bahçede domates yetiştirirdik."}


def test_every_category_has_a_template():
    assert set(TEMPLATES) == set(LABELS)


@pytest.mark.parametrize("category", LABELS)
@pytest.mark.parametrize("address", ["Ayşe Hanım", "Anne", "Hasan Bey"])
def test_templates_pass_the_checks(category, address):
    draft = template_card(category, address, [5])
    assert address in draft.opener
    assert draft.source_ids == [5] and draft.choices == []
    result = check_card(draft, [SOURCE], profile_id=1, excluded_topics=[], address=address)
    assert result.rejections == [] and result.flags == []
