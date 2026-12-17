"""Photos attached to memories: upload, read back, list with memories, cards, delete and cascade."""

from __future__ import annotations

import base64

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.photos import MAX_PHOTO_BYTES, MAX_PHOTOS_PER_MEMORY, PhotoError, decode_photo, sniff_content_type
from tests.test_backend_api import add_memory, fake_classifier

JPEG = b"\xff\xd8\xff\xe0" + b"\x00\x10JFIF" + b"\x00" * 40 + b"\xff\xd9"
PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
WEBP = b"RIFF\x24\x00\x00\x00WEBPVP8 " + b"\x00" * 24


def b64(data: bytes) -> str:
    return base64.b64encode(data).decode()


@pytest.fixture
def client(tmp_path) -> TestClient:
    return TestClient(create_app(tmp_path / "test.db", classifier=fake_classifier))


@pytest.fixture
def memory(client) -> dict:
    profile = client.post("/profiles", json={"display_name": "Ayşe", "form_of_address": "Ayşe Hanım"}).json()
    return add_memory(client, profile["id"], "Annemle bayramda börek yapardık.", approval_status="approved")


def upload(client, memory_id: int, data: bytes = JPEG, **extra):
    return client.post(f"/memories/{memory_id}/photos", json={"image_base64": b64(data), **extra})


@pytest.mark.parametrize(("data", "content_type"), [(JPEG, "image/jpeg"), (PNG, "image/png"), (WEBP, "image/webp"),
                                                    (b"GIF89a....", None), (b"", None)])
def test_sniff_content_type(data, content_type):
    assert sniff_content_type(data) == content_type


def test_decode_accepts_data_url():
    assert decode_photo(f"data:image/jpeg;base64,{b64(JPEG)}") == (JPEG, "image/jpeg")


@pytest.mark.parametrize("text", ["not base64!", b64(b"plain text"), "", b64(b"\xff\xd8\xff" + b"\x00" * MAX_PHOTO_BYTES)])
def test_decode_rejects_bad_input(text):
    with pytest.raises(PhotoError):
        decode_photo(text)


def test_new_memory_has_no_photos(memory):
    assert memory["photos"] == []


def test_upload_and_read_back(client, memory):
    response = upload(client, memory["id"], caption="  Bayram sabahı, 1974  ")
    assert response.status_code == 201, response.text
    photo = response.json()
    assert photo["memory_id"] == memory["id"]
    assert photo["url"] == f"/photos/{photo['id']}"
    assert photo["content_type"] == "image/jpeg"
    assert photo["caption"] == "Bayram sabahı, 1974"

    image = client.get(photo["url"])
    assert image.status_code == 200
    assert image.content == JPEG
    assert image.headers["content-type"] == "image/jpeg"
    assert "immutable" in image.headers["cache-control"]


def test_photos_come_with_memories_in_order(client, memory):
    first = upload(client, memory["id"]).json()
    second = upload(client, memory["id"], PNG).json()
    profile_id = memory["profile_id"]
    expected = [first["id"], second["id"]]
    assert [p["id"] for p in client.get(f"/memories/{memory['id']}").json()["photos"]] == expected
    listed = client.get(f"/profiles/{profile_id}/memories").json()
    assert [p["id"] for p in listed[0]["photos"]] == expected
    eligible = client.get(f"/profiles/{profile_id}/eligible-memories").json()["memories"]
    assert [p["id"] for p in eligible[0]["photos"]] == expected


def test_card_sources_carry_photos(client, memory):
    photo = upload(client, memory["id"]).json()
    card = client.post(f"/profiles/{memory['profile_id']}/cards", json={"memory_ids": [memory["id"]]}).json()
    assert card["sources"][0]["photos"][0]["id"] == photo["id"]


def test_empty_caption_is_stored_as_none(client, memory):
    assert upload(client, memory["id"], caption="   ").json()["caption"] is None


@pytest.mark.parametrize("data", [b"plain text", b"GIF89a" + b"\x00" * 20])
def test_upload_rejects_non_images(client, memory, data):
    response = upload(client, memory["id"], data)
    assert response.status_code == 422
    assert client.get(f"/memories/{memory['id']}").json()["photos"] == []


@pytest.mark.parametrize("body", [{}, {"image_base64": ""}, {"image_base64": b64(JPEG), "extra": 1},
                                  {"image_base64": b64(JPEG), "caption": "x" * 201}])
def test_upload_validates_body(client, memory, body):
    assert client.post(f"/memories/{memory['id']}/photos", json=body).status_code == 422


def test_upload_to_missing_memory(client):
    assert upload(client, 999).status_code == 404


def test_photo_limit_per_memory(client, memory):
    for _ in range(MAX_PHOTOS_PER_MEMORY):
        assert upload(client, memory["id"]).status_code == 201
    assert upload(client, memory["id"]).status_code == 409


def test_missing_photo(client):
    assert client.get("/photos/999").status_code == 404
    assert client.delete("/photos/999").status_code == 404


def test_delete_photo(client, memory):
    photo = upload(client, memory["id"]).json()
    assert client.delete(photo["url"]).status_code == 204
    assert client.get(photo["url"]).status_code == 404
    assert client.get(f"/memories/{memory['id']}").json()["photos"] == []


@pytest.mark.parametrize("delete", ["memory", "profile"])
def test_photos_go_with_their_memory(client, memory, delete):
    photo = upload(client, memory["id"]).json()
    path = f"/memories/{memory['id']}" if delete == "memory" else f"/profiles/{memory['profile_id']}"
    assert client.delete(path).status_code == 204
    assert client.get(photo["url"]).status_code == 404
