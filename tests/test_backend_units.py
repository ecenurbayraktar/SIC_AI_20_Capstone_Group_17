"""Unit tests for label rules, topic matching and the demo seed command."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.eligibility import ineligibility_reasons, matches_topic
from backend.labels import canonical_labels
from backend.main import create_app
from backend.seed import DEFAULT_DATASET, seed_profile


def test_canonical_labels_orders_and_deduplicates():
    assert canonical_labels(["FOOD", "FAMILY", "FOOD"]) == ["FAMILY", "FOOD"]
    assert canonical_labels(["OTHER"]) == ["OTHER"]


@pytest.mark.parametrize("labels", [[], ["OTHER", "FOOD"], ["family"]])
def test_canonical_labels_rejects(labels):
    with pytest.raises(ValueError):
        canonical_labels(labels)


@pytest.mark.parametrize(("text", "topic", "expected"), [
    ("Babam hastanede yattı.", "hastane", True),
    ("Babam HASTANEDE yattı.", "Hastane", True),
    ("İzmir'e giderdik.", "izmir", True),
    ("Islak çimlerde oynardık.", "ıslak", True),
    ("Kardeniz kıyısı.", "deniz", False),
    ("Bir gün", "  ", False),
])
def test_matches_topic(text, topic, expected):
    assert matches_topic(text, topic) is expected


def test_ineligibility_reasons_order():
    memory = {"approval_status": "pending", "sensitive": True, "memory_text": "Savaş yılları", "labels": ["OTHER"]}
    assert ineligibility_reasons(memory, ["savaş"], "FOOD") == [
        "not_approved", "sensitive", "excluded_topic", "category_mismatch"]
    ok = {"approval_status": "approved", "sensitive": False, "memory_text": "Börek", "labels": ["FOOD"]}
    assert ineligibility_reasons(ok, [], "FOOD") == []


def fake_classifier(text: str) -> dict:
    return {"labels": ["OTHER"], "scores": {}, "needs_review": True}


def test_seed_profile_imports_dataset_memories(tmp_path):
    path = tmp_path / "seed.db"
    profile_id = seed_profile(path, "P002", "Demo", "Hasan Bey", classifier=fake_classifier)
    client = TestClient(create_app(path, classifier=fake_classifier))
    memories = client.get(f"/profiles/{profile_id}/memories").json()
    assert memories and all(m["is_synthetic"] and m["label_source"] == "caregiver" for m in memories)
    assert memories[0]["source_id"].startswith("synthetic_")
    assert DEFAULT_DATASET.exists()


def test_seed_profile_unknown_id(tmp_path):
    with pytest.raises(ValueError):
        seed_profile(tmp_path / "s.db", "NOPE", "Demo", "Anne", classifier=fake_classifier)


def test_connection_can_finish_in_another_thread(tmp_path):
    # FastAPI runs a sync dependency's setup and teardown, and the endpoint, on threadpool
    # threads that may differ, so a request's connection must not be tied to one thread.
    import threading

    from backend import db

    path = tmp_path / "t.db"
    db.init_db(path)
    ctx = db.connect(path)
    conn = ctx.__enter__()
    errors: list[BaseException] = []

    def finish() -> None:
        try:
            conn.execute("SELECT 1").fetchone()
            ctx.__exit__(None, None, None)
        except BaseException as exc:  # noqa: BLE001 - reported below
            errors.append(exc)

    worker = threading.Thread(target=finish)
    worker.start()
    worker.join()
    assert errors == []
