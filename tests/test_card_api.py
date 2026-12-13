"""POST /profiles/{id}/cards with a fake classifier and fake Gemini drafters."""

from __future__ import annotations

import json

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app

KEYWORDS = {"kız": "FAMILY", "börek": "FOOD", "gezi": "TRAVEL"}


def fake_classifier(text: str) -> dict:
    labels = [label for word, label in KEYWORDS.items() if word in text.lower()]
    return {"labels": labels or ["OTHER"], "scores": {}, "needs_review": False}


class FakeDrafter:
    """Returns a fixed answer (or raises it) and records what it was shown."""

    def __init__(self, answer=None):
        self.answer, self.contexts = answer, []

    def __call__(self, context):
        self.contexts.append(context)
        if isinstance(self.answer, Exception):
            raise self.answer
        if callable(self.answer):
            return self.answer(context)
        return self.answer


def good_draft(context):
    return json.dumps({"opener": "Pazar günleri kızınızla börek yapardınız.",
                       "question": "Patatesli mi daha güzeldi, peynirli mi?", "choices": ["patatesli", "peynirli"],
                       "source_ids": [context.sources[0]["id"]]}, ensure_ascii=False)


BOREK = "Her pazar kızımla börek yapardık; bazen peynirli, çoğu zaman patatesli."


@pytest.fixture
def drafter():
    return FakeDrafter(good_draft)


@pytest.fixture
def client(tmp_path, drafter) -> TestClient:
    return TestClient(create_app(tmp_path / "test.db", classifier=fake_classifier, card_drafter=drafter))


def make_profile(client, **extra) -> int:
    body = {"display_name": "Ayşe", "form_of_address": "Ayşe Hanım", "excluded_topics": ["hastane"], **extra}
    response = client.post("/profiles", json=body)
    assert response.status_code == 201
    return response.json()["id"]


def add_memory(client, profile_id, text, approval_status="approved", **extra) -> int:
    response = client.post(f"/profiles/{profile_id}/memories",
                           json={"memory_text": text, "approval_status": approval_status, **extra})
    assert response.status_code == 201, response.text
    return response.json()["id"]


@pytest.fixture
def profile_id(client) -> int:
    return make_profile(client)


def post_card(client, profile_id, **body):
    return client.post(f"/profiles/{profile_id}/cards", json=body)


def test_gemini_card_passes_checks(client, drafter, profile_id):
    memory_id = add_memory(client, profile_id, BOREK)
    response = post_card(client, profile_id)
    assert response.status_code == 200, response.text
    card = response.json()
    assert card["origin"] == "gemini" and card["draft_rejections"] == []
    assert card["needs_review"] is False and card["flags"] == []
    assert card["question"] == "Patatesli mi daha güzeldi, peynirli mi?"
    assert card["choices"] == ["patatesli", "peynirli"]
    assert card["source_ids"] == [memory_id]
    assert [source["id"] for source in card["sources"]] == [memory_id]
    assert card["category"] == "FAMILY"
    (context,) = drafter.contexts
    assert context.address == "Ayşe Hanım"
    assert context.sources == [{"id": memory_id, "memory_text": BOREK}]


def test_only_eligible_memories_reach_gemini(client, drafter, profile_id):
    eligible = add_memory(client, profile_id, BOREK)
    add_memory(client, profile_id, "Kızım börek getirdi.", approval_status="pending")
    add_memory(client, profile_id, "Kızımla börek yaptık.", sensitive=True)
    add_memory(client, profile_id, "Kızım hastanede börek getirdi.")
    for _ in range(5):
        assert post_card(client, profile_id).status_code == 200
    assert {context.sources[0]["id"] for context in drafter.contexts} == {eligible}


def test_category_filters_sources(client, drafter, profile_id):
    add_memory(client, profile_id, "Kızımla parka giderdik.")
    food = add_memory(client, profile_id, "Ispanaklı börek severdim.")
    card = post_card(client, profile_id, category="FOOD").json()
    assert card["category"] == "FOOD"
    assert drafter.contexts[0].sources[0]["id"] == food
    assert drafter.contexts[0].category == "FOOD"


@pytest.mark.parametrize(("answer", "reason"), [
    (json.dumps({"opener": "Kızınızla börek yapardınız.", "question": "Hatırlıyor musunuz?", "choices": [],
                 "source_ids": [1]}), "recall_phrase"),
    (json.dumps({"opener": "1990'da İzmir'de börek yapardınız.", "question": "Güzel miydi?", "choices": [],
                 "source_ids": [1]}), "unsupported_detail"),
    (json.dumps({"opener": "Börek yapardınız.", "question": "Güzel miydi?", "choices": [], "source_ids": [42]}),
     "unknown_source"),
    ("not json", "invalid_draft"),
    (None, "invalid_draft"),
    (RuntimeError("quota"), "gemini_error"),
])
def test_rejected_draft_falls_back_to_template(client, drafter, profile_id, answer, reason):
    drafter.answer = answer
    memory_id = add_memory(client, profile_id, BOREK)
    assert memory_id == 1
    card = post_card(client, profile_id).json()
    assert card["origin"] == "template"
    assert reason in card["draft_rejections"]
    assert card["opener"].startswith("Ayşe Hanım, ailenizle")
    assert card["source_ids"] == [memory_id] and card["needs_review"] is False


def test_flagged_draft_is_kept_for_review(client, drafter, profile_id):
    drafter.answer = lambda context: json.dumps({"opener": "Kızınızla börek yapardınız.", "question": "Ne güzel.",
                                                 "choices": [], "source_ids": [context.sources[0]["id"]]})
    add_memory(client, profile_id, BOREK)
    card = post_card(client, profile_id).json()
    assert card["origin"] == "gemini" and card["needs_review"] is True
    assert card["flags"] == ["no_question"]


def test_without_api_key_templates_are_used(tmp_path, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    client = TestClient(create_app(tmp_path / "test.db", classifier=fake_classifier))
    profile_id = make_profile(client)
    add_memory(client, profile_id, "Gezi için Trabzon'a gittik.")
    card = post_card(client, profile_id).json()
    assert card["origin"] == "template" and card["draft_rejections"] == ["gemini_unavailable"]
    assert card["category"] == "TRAVEL" and card["opener"].startswith("Ayşe Hanım, bir yolculuğunuzla")


def test_selected_memories_are_used(client, drafter, profile_id):
    add_memory(client, profile_id, "Kızımla parka giderdik.")
    chosen = add_memory(client, profile_id, BOREK)
    card = post_card(client, profile_id, memory_ids=[chosen]).json()
    assert card["source_ids"] == [chosen]
    assert [source["id"] for source in drafter.contexts[0].sources] == [chosen]


def test_selected_memories_must_be_eligible(client, profile_id):
    pending = add_memory(client, profile_id, BOREK, approval_status="pending")
    other_profile = make_profile(client, display_name="Hasan")
    foreign = add_memory(client, other_profile, BOREK)
    response = post_card(client, profile_id, memory_ids=[pending, foreign, 999])
    assert response.status_code == 422
    assert response.json()["detail"]["ineligible"] == {
        str(pending): ["not_approved"], str(foreign): ["other_profile"], "999": ["not_found"]}


@pytest.mark.parametrize("body", [{"memory_ids": []}, {"memory_ids": [1, 2, 3, 4]}, {"category": "SPORT"},
                                  {"tone": "warm"}])
def test_bad_card_requests(client, profile_id, body):
    assert post_card(client, profile_id, **body).status_code == 422


def test_no_eligible_memories(client, profile_id):
    add_memory(client, profile_id, BOREK, approval_status="pending")
    assert post_card(client, profile_id).status_code == 404
    assert post_card(client, 999).status_code == 404
