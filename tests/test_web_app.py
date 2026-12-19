"""The backend serves the exported web app at / when a build exists, without shadowing the API."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app


def fake_classifier(text: str) -> dict:
    return {"labels": ["OTHER"], "scores": {}, "needs_review": True}


@pytest.fixture
def web_dir(tmp_path):
    root = tmp_path / "dist"
    (root / "_expo" / "static" / "js").mkdir(parents=True)
    (root / "index.html").write_text("<!doctype html><title>HatıranYeter</title>", encoding="utf-8")
    (root / "_expo" / "static" / "js" / "entry-abc.js").write_text("console.log(1)", encoding="utf-8")
    (root / "manifest.json").write_text('{"name": "HatıranYeter"}', encoding="utf-8")
    (tmp_path / "secret.txt").write_text("outside", encoding="utf-8")
    return root


@pytest.fixture
def client(tmp_path, web_dir) -> TestClient:
    return TestClient(create_app(tmp_path / "test.db", classifier=fake_classifier, web_dir=web_dir))


def test_root_and_app_routes_get_index_html(client):
    for path in ("/", "/memories", "/memory/3", "/profile/edit", "/together"):
        response = client.get(path, headers={"Accept": "text/html"})
        assert response.status_code == 200, path
        assert "HatıranYeter" in response.text
        assert response.headers["cache-control"] == "no-cache"


def test_files_are_served_and_bundles_cached(client):
    bundle = client.get("/_expo/static/js/entry-abc.js")
    assert bundle.status_code == 200
    assert bundle.text == "console.log(1)"
    assert "immutable" in bundle.headers["cache-control"]
    assert client.get("/manifest.json").json() == {"name": "HatıranYeter"}


def test_api_routes_win_over_the_web_app(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/profiles").json() == []
    missing = client.get("/memories/999")
    assert missing.status_code == 404
    assert missing.headers["content-type"].startswith("application/json")


def test_missing_asset_is_404_and_paths_stay_inside_the_build(client):
    assert client.get("/_expo/static/js/missing.js").status_code == 404
    response = client.get("/../secret.txt")
    assert "outside" not in response.text
    response = client.get("/%2e%2e/secret.txt")
    assert "outside" not in response.text


def test_without_a_build_the_server_is_api_only(tmp_path):
    app = create_app(tmp_path / "test.db", classifier=fake_classifier, web_dir=tmp_path / "no-build")
    client = TestClient(app)
    assert app.state.web_app is False
    assert client.get("/", headers={"Accept": "text/html"}).status_code == 404
