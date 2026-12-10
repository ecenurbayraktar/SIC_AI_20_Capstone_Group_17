"""API tests with a deterministic fake classifier; one test uses the real model."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.classifier import MemoryClassifier
from backend.main import create_app

KEYWORDS = {"anne": "FAMILY", "börek": "FOOD", "fabrika": "CAREER", "gezi": "TRAVEL", "resim": "HOBBY"}


def fake_classifier(text: str) -> dict:
    lowered = text.lower()
    labels = [label for word, label in KEYWORDS.items() if word in lowered]
    scores = {label: (0.9 if label in labels else 0.1) for label in ("FAMILY", "CAREER", "HOBBY", "TRAVEL", "FOOD")}
    return {"labels": labels or ["OTHER"], "scores": scores, "needs_review": not labels}


@pytest.fixture
def client(tmp_path) -> TestClient:
    return TestClient(create_app(tmp_path / "test.db", classifier=fake_classifier))


@pytest.fixture
def profile(client) -> dict:
    response = client.post("/profiles", json={"display_name": "Ayşe Teyze", "form_of_address": "Ayşe Hanım",
                                              "interests": ["yemek", "bahçe"], "excluded_topics": ["hastane"]})
    assert response.status_code == 201
    return response.json()


def add_memory(client, profile_id: int, text: str, **extra) -> dict:
    response = client.post(f"/profiles/{profile_id}/memories", json={"memory_text": text, **extra})
    assert response.status_code == 201, response.text
    return response.json()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_memory_database_is_rejected():
    with pytest.raises(ValueError):
        create_app(":memory:", classifier=fake_classifier)


def test_classify_does_not_store(client, profile):
    response = client.post("/classify", json={"memory_text": "Annemle börek yapardık."})
    assert response.status_code == 200
    assert response.json()["labels"] == ["FAMILY", "FOOD"]
    assert client.get(f"/profiles/{profile['id']}").json()["memory_count"] == 0


@pytest.mark.parametrize("body", [{"memory_text": "   "}, {"memory_text": "x" * 2001}, {}, {"text": "a"}])
def test_classify_rejects_bad_input(client, body):
    assert client.post("/classify", json=body).status_code == 422


def test_profile_crud(client, profile):
    assert profile["interests"] == ["yemek", "bahçe"]
    assert profile["memory_count"] == 0
    assert [p["id"] for p in client.get("/profiles").json()] == [profile["id"]]

    updated = client.patch(f"/profiles/{profile['id']}", json={"excluded_topics": ["deprem", "deprem"]}).json()
    assert updated["excluded_topics"] == ["deprem"]
    assert updated["display_name"] == "Ayşe Teyze"

    assert client.patch(f"/profiles/{profile['id']}", json={"display_name": None}).status_code == 422
    assert client.delete(f"/profiles/{profile['id']}").status_code == 204
    assert client.get(f"/profiles/{profile['id']}").status_code == 404


def test_profile_validation(client):
    assert client.post("/profiles", json={"display_name": "", "form_of_address": "Anne"}).status_code == 422
    assert client.post("/profiles", json={"display_name": "A"}).status_code == 422


def test_missing_resources_return_404(client):
    assert client.get("/profiles/99").status_code == 404
    assert client.post("/profiles/99/memories", json={"memory_text": "Annem"}).status_code == 404
    assert client.get("/memories/99").status_code == 404
    assert client.patch("/memories/99", json={"sensitive": True}).status_code == 404
    assert client.delete("/memories/99").status_code == 404


def test_create_memory_stores_suggestion(client, profile):
    memory = add_memory(client, profile["id"], "  Annemle her pazar börek yapardık.  ")
    assert memory["memory_text"] == "Annemle her pazar börek yapardık."
    assert memory["labels"] == ["FAMILY", "FOOD"]
    assert memory["label_source"] == "model"
    assert memory["suggestion"]["labels"] == ["FAMILY", "FOOD"]
    assert memory["suggestion"]["needs_review"] is False
    assert memory["approval_status"] == "pending"
    assert memory["sensitive"] is False
    assert client.get(f"/profiles/{profile['id']}").json()["memory_count"] == 1


def test_create_memory_with_caregiver_labels(client, profile):
    memory = add_memory(client, profile["id"], "Bir gün çarşıya gittik.", labels=["TRAVEL", "FAMILY", "TRAVEL"])
    assert memory["labels"] == ["FAMILY", "TRAVEL"]
    assert memory["label_source"] == "caregiver"
    assert memory["suggestion"] == {"labels": ["OTHER"], "scores": memory["suggestion"]["scores"],
                                    "needs_review": True}


@pytest.mark.parametrize("labels", [[], ["OTHER", "FOOD"], ["SPORTS"]])
def test_invalid_labels_are_rejected(client, profile, labels):
    response = client.post(f"/profiles/{profile['id']}/memories", json={"memory_text": "Annem", "labels": labels})
    assert response.status_code == 422


def test_confirm_correct_and_approve(client, profile):
    memory = add_memory(client, profile["id"], "Fabrikadaki ilk günüm.")
    updated = client.patch(f"/memories/{memory['id']}",
                           json={"labels": ["CAREER", "FAMILY"], "approval_status": "approved"}).json()
    assert updated["labels"] == ["FAMILY", "CAREER"]
    assert updated["label_source"] == "caregiver"
    assert updated["suggestion"]["labels"] == ["CAREER"]
    assert updated["approval_status"] == "approved"


def test_editing_text_reclassifies_and_resets_review(client, profile):
    memory = add_memory(client, profile["id"], "Annemle konuşurduk.", labels=["FAMILY"], approval_status="approved")
    updated = client.patch(f"/memories/{memory['id']}", json={"memory_text": "Börek yapardık."}).json()
    assert updated["suggestion"]["labels"] == ["FOOD"]
    assert updated["labels"] == ["FOOD"]
    assert updated["label_source"] == "model"
    assert updated["approval_status"] == "pending"


def test_editing_text_with_labels_keeps_caregiver_labels(client, profile):
    memory = add_memory(client, profile["id"], "Annemle konuşurduk.")
    updated = client.patch(f"/memories/{memory['id']}",
                           json={"memory_text": "Börek yapardık.", "labels": ["FOOD", "FAMILY"]}).json()
    assert updated["labels"] == ["FAMILY", "FOOD"]
    assert updated["label_source"] == "caregiver"


def test_list_memories_filters(client, profile):
    a = add_memory(client, profile["id"], "Annemle börek yapardık.", approval_status="approved")
    b = add_memory(client, profile["id"], "Resim yapmayı severdim.")
    c = add_memory(client, profile["id"], "Bir gün yağmur yağdı.")
    url = f"/profiles/{profile['id']}/memories"
    ids = lambda params: [m["id"] for m in client.get(url, params=params).json()]  # noqa: E731
    assert ids({}) == [a["id"], b["id"], c["id"]]
    assert ids({"category": "FOOD"}) == [a["id"]]
    assert ids({"approval_status": "pending"}) == [b["id"], c["id"]]
    assert ids({"needs_review": "true"}) == [c["id"]]
    assert client.get(url, params={"category": "SPORTS"}).status_code == 422


def test_memories_belong_to_their_profile(client, profile):
    other = client.post("/profiles", json={"display_name": "Mehmet", "form_of_address": "Baba"}).json()
    add_memory(client, other["id"], "Babamla gezi.", approval_status="approved")
    assert client.get(f"/profiles/{profile['id']}/memories").json() == []
    assert client.get(f"/profiles/{profile['id']}/eligible-memories").json()["memories"] == []


def test_delete_memory_and_cascade(client, profile):
    a = add_memory(client, profile["id"], "Annem")
    b = add_memory(client, profile["id"], "Börek")
    assert client.delete(f"/memories/{a['id']}").status_code == 204
    assert client.get(f"/memories/{a['id']}").status_code == 404
    client.delete(f"/profiles/{profile['id']}")
    assert client.get(f"/memories/{b['id']}").status_code == 404


def test_eligible_memories_apply_every_rule(client, profile):
    pid = profile["id"]
    ok = add_memory(client, pid, "Annemle börek yapardık.", approval_status="approved")
    add_memory(client, pid, "Annemle börek yapardık, pending.")
    add_memory(client, pid, "Annemle börek yapardık, rejected.", approval_status="rejected")
    add_memory(client, pid, "Annemle börek, sensitive.", approval_status="approved", sensitive=True)
    add_memory(client, pid, "Annemle Hastanede börek yedik.", approval_status="approved")
    hobby = add_memory(client, pid, "Resim yapardım.", approval_status="approved")

    body = client.get(f"/profiles/{pid}/eligible-memories").json()
    assert [m["id"] for m in body["memories"]] == [ok["id"], hobby["id"]]
    assert body["category"] is None

    food = client.get(f"/profiles/{pid}/eligible-memories", params={"category": "FOOD"}).json()
    assert [m["id"] for m in food["memories"]] == [ok["id"]]


def test_eligibility_uses_caregiver_labels(client, profile):
    memory = add_memory(client, profile["id"], "Annemle börek yapardık.", approval_status="approved")
    url = f"/profiles/{profile['id']}/eligible-memories"
    client.patch(f"/memories/{memory['id']}", json={"labels": ["FAMILY"]})
    assert client.get(url, params={"category": "FOOD"}).json()["memories"] == []


def test_excluded_topic_change_applies_immediately(client, profile):
    memory = add_memory(client, profile["id"], "Annemle denize girerdik.", approval_status="approved")
    url = f"/profiles/{profile['id']}/eligible-memories"
    assert len(client.get(url).json()["memories"]) == 1
    client.patch(f"/profiles/{profile['id']}", json={"excluded_topics": ["Deniz"]})
    assert client.get(url).json()["memories"] == []
    explained = client.get(f"/memories/{memory['id']}/eligibility", params={"category": "TRAVEL"}).json()
    assert explained == {"memory_id": memory["id"], "eligible": False,
                         "reasons": ["excluded_topic", "category_mismatch"]}


def test_memory_eligibility_reasons(client, profile):
    memory = add_memory(client, profile["id"], "Annem", sensitive=True)
    body = client.get(f"/memories/{memory['id']}/eligibility").json()
    assert body["eligible"] is False
    assert body["reasons"] == ["not_approved", "sensitive"]
    client.patch(f"/memories/{memory['id']}", json={"sensitive": False, "approval_status": "approved"})
    assert client.get(f"/memories/{memory['id']}/eligibility").json()["eligible"] is True


def test_data_persists_across_app_instances(tmp_path):
    path = tmp_path / "persist.db"
    first = TestClient(create_app(path, classifier=fake_classifier))
    pid = first.post("/profiles", json={"display_name": "A", "form_of_address": "Anne"}).json()["id"]
    add_memory(first, pid, "Annemle börek.")
    second = TestClient(create_app(path, classifier=fake_classifier))
    assert second.get(f"/profiles/{pid}").json()["memory_count"] == 1


def test_cors_allows_configured_origin(tmp_path):
    client = TestClient(create_app(tmp_path / "c.db", classifier=fake_classifier,
                                   cors_origins=["http://localhost:8081"]))
    response = client.options("/profiles", headers={"Origin": "http://localhost:8081",
                                                    "Access-Control-Request-Method": "POST"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:8081"
    denied = client.options("/profiles", headers={"Origin": "http://evil.example",
                                                  "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in denied.headers


def test_real_classifier_end_to_end(tmp_path):
    client = TestClient(create_app(tmp_path / "real.db", classifier=MemoryClassifier()))
    pid = client.post("/profiles", json={"display_name": "A", "form_of_address": "Anne"}).json()["id"]
    memory = add_memory(client, pid, "Annemle her pazar birlikte börek yapardık.")
    assert memory["labels"] == ["FAMILY", "FOOD"]
    assert set(memory["suggestion"]["scores"]) == {"FAMILY", "CAREER", "HOBBY", "TRAVEL", "FOOD"}
