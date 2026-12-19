"""FastAPI application.

Run locally from the repository root:

    uvicorn backend.main:app --reload

Settings come from environment variables:

- ``HATIRANYETER_DB``: SQLite file (default ``backend/data/hatiranyeter.db``)
- ``HATIRANYETER_CORS_ORIGINS``: comma-separated origins allowed to call the API
  (default ``http://localhost:8081``, the Expo web dev server)
- ``HATIRANYETER_WEB_DIR``: exported Expo web app to serve at ``/`` (default ``app/dist``,
  built with ``npm run build:web`` in ``app/``); without it the server is API-only
- ``GEMINI_API_KEY`` and ``GEMINI_MODEL``: card drafts (see ``backend.cards.gemini``);
  without a key, cards come from the fixed templates
"""

from __future__ import annotations

import json
import os
import random
import sqlite3
from collections.abc import Iterable, Iterator
from pathlib import Path
from typing import Annotated, Any

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware

from backend import db
from backend.cards.gemini import drafter_from_env
from backend.cards.service import CardDrafter, make_card
from backend.classifier import Classifier, MemoryClassifier
from backend.eligibility import ineligibility_reasons
from backend.labels import Label, canonical_labels
from backend.photos import MAX_PHOTOS_PER_MEMORY, PhotoError, decode_photo
from backend.schemas import (
    ApprovalStatus, Card, CardRequest, ClassifyRequest, EligibleMemories, Memory, MemoryCreate, MemoryEligibility,
    MemoryUpdate, Photo, PhotoCreate, Prediction, Profile, ProfileCreate, ProfileUpdate,
)
from backend.web import DEFAULT_WEB_DIR, mount_web_app

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "hatiranyeter.db"
DEFAULT_CORS_ORIGINS = "http://localhost:8081"


def create_app(db_path: str | Path | None = None, classifier: Classifier | None = None,
               cors_origins: list[str] | None = None, card_drafter: CardDrafter | None = None,
               web_dir: str | Path | None = None) -> FastAPI:
    """Build the API. Without `card_drafter`, a Gemini drafter is built from the environment if a key is set."""
    db_path = db_path or os.environ.get("HATIRANYETER_DB") or DEFAULT_DB_PATH
    if cors_origins is None:
        raw = os.environ.get("HATIRANYETER_CORS_ORIGINS", DEFAULT_CORS_ORIGINS)
        cors_origins = [origin.strip() for origin in raw.split(",") if origin.strip()]

    db.init_db(db_path)
    app = FastAPI(title="HatıranYeter API", version="0.1.0",
                  description="Profiles, memories and their photos, category suggestions, card eligibility and conversation cards.")
    app.state.db_path = db_path
    app.state.classifier = classifier or MemoryClassifier()
    app.state.card_drafter = card_drafter or drafter_from_env()
    app.add_middleware(CORSMiddleware, allow_origins=cors_origins,
                       allow_methods=["GET", "POST", "PATCH", "DELETE"], allow_headers=["Content-Type"])
    _register_routes(app)
    # Last, so every API route wins over the web app's catch-all.
    app.state.web_app = mount_web_app(app, web_dir or os.environ.get("HATIRANYETER_WEB_DIR") or DEFAULT_WEB_DIR)
    return app


def get_conn(request: Request) -> Iterator[sqlite3.Connection]:
    with db.connect(request.app.state.db_path) as conn:
        yield conn


def get_classifier(request: Request) -> Classifier:
    return request.app.state.classifier


Conn = Annotated[sqlite3.Connection, Depends(get_conn)]
Clf = Annotated[Classifier, Depends(get_classifier)]


# --- row conversion -------------------------------------------------------------------------

def _profile(row: sqlite3.Row) -> Profile:
    return Profile(id=row["id"], display_name=row["display_name"], form_of_address=row["form_of_address"],
                   interests=json.loads(row["interests"]), excluded_topics=json.loads(row["excluded_topics"]),
                   memory_count=row["memory_count"], created_at=row["created_at"], updated_at=row["updated_at"])


def _memory_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"], "profile_id": row["profile_id"], "memory_text": row["memory_text"],
        "labels": json.loads(row["labels"]), "label_source": row["label_source"],
        "suggestion": {"labels": json.loads(row["suggested_labels"]), "scores": json.loads(row["scores"]),
                       "needs_review": bool(row["needs_review"])},
        "approval_status": row["approval_status"], "sensitive": bool(row["sensitive"]),
        "source_id": row["source_id"], "is_synthetic": bool(row["is_synthetic"]),
        "photos": [], "created_at": row["created_at"], "updated_at": row["updated_at"],
    }


PHOTO_COLUMNS = "id, memory_id, content_type, caption, created_at"


def _photo(row: sqlite3.Row) -> dict[str, Any]:
    return {"id": row["id"], "memory_id": row["memory_id"], "url": f"/photos/{row['id']}",
            "content_type": row["content_type"], "caption": row["caption"], "created_at": row["created_at"]}


def _memories(conn: sqlite3.Connection, rows: Iterable[sqlite3.Row]) -> list[dict[str, Any]]:
    """Convert memory rows and attach their photos (metadata only) with one query."""
    memories = [_memory_dict(row) for row in rows]
    if memories:
        by_id = {m["id"]: m for m in memories}
        marks = ", ".join("?" * len(by_id))
        for row in conn.execute(f"SELECT {PHOTO_COLUMNS} FROM photos WHERE memory_id IN ({marks}) ORDER BY id",
                                list(by_id)):
            by_id[row["memory_id"]]["photos"].append(_photo(row))
    return memories


def _memory(conn: sqlite3.Connection, memory_id: int) -> dict[str, Any]:
    return _memories(conn, [_fetch_memory(conn, memory_id)])[0]


PROFILE_SELECT = """
SELECT p.*, (SELECT COUNT(*) FROM memories m WHERE m.profile_id = p.id) AS memory_count
FROM profiles p
"""


def _fetch_profile(conn: sqlite3.Connection, profile_id: int) -> sqlite3.Row:
    row = conn.execute(PROFILE_SELECT + " WHERE p.id = ?", (profile_id,)).fetchone()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Profile not found.")
    return row


def _fetch_memory(conn: sqlite3.Connection, memory_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM memories WHERE id = ?", (memory_id,)).fetchone()
    if row is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Memory not found.")
    return row


def insert_memory(conn: sqlite3.Connection, classifier: Classifier, profile_id: int, memory_text: str, *,
                  labels: list[str] | None = None, approval_status: str = "pending", sensitive: bool = False,
                  source_id: str | None = None, is_synthetic: bool = False) -> int:
    """Classify a memory and store it with the suggestion; caregiver labels override the suggestion."""
    prediction = classifier(memory_text)
    suggested = canonical_labels(prediction["labels"])
    cursor = conn.execute(
        """INSERT INTO memories (profile_id, memory_text, labels, label_source, suggested_labels, scores,
                                 needs_review, approval_status, sensitive, source_id, is_synthetic)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (profile_id, memory_text, json.dumps(labels or suggested), "caregiver" if labels else "model",
         json.dumps(suggested), json.dumps(prediction["scores"]), int(prediction["needs_review"]),
         approval_status, int(sensitive), source_id, int(is_synthetic)),
    )
    return int(cursor.lastrowid)


# --- routes ---------------------------------------------------------------------------------

def _register_routes(app: FastAPI) -> None:
    @app.get("/health", tags=["meta"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/classify", response_model=Prediction, tags=["classification"])
    def classify(body: ClassifyRequest, classifier: Clf) -> dict[str, Any]:
        """Suggest categories for a text without storing it."""
        return classifier(body.memory_text)

    # Profiles

    @app.post("/profiles", response_model=Profile, status_code=status.HTTP_201_CREATED, tags=["profiles"])
    def create_profile(body: ProfileCreate, conn: Conn) -> Profile:
        cursor = conn.execute(
            "INSERT INTO profiles (display_name, form_of_address, interests, excluded_topics) VALUES (?, ?, ?, ?)",
            (body.display_name, body.form_of_address, json.dumps(body.interests, ensure_ascii=False),
             json.dumps(body.excluded_topics, ensure_ascii=False)),
        )
        return _profile(_fetch_profile(conn, int(cursor.lastrowid)))

    @app.get("/profiles", response_model=list[Profile], tags=["profiles"])
    def list_profiles(conn: Conn) -> list[Profile]:
        return [_profile(row) for row in conn.execute(PROFILE_SELECT + " ORDER BY p.id")]

    @app.get("/profiles/{profile_id}", response_model=Profile, tags=["profiles"])
    def get_profile(profile_id: int, conn: Conn) -> Profile:
        return _profile(_fetch_profile(conn, profile_id))

    @app.patch("/profiles/{profile_id}", response_model=Profile, tags=["profiles"])
    def update_profile(profile_id: int, body: ProfileUpdate, conn: Conn) -> Profile:
        _fetch_profile(conn, profile_id)
        changes = body.model_dump(exclude_unset=True)
        if any(value is None for value in changes.values()):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Fields cannot be set to null.")
        for key in ("interests", "excluded_topics"):
            if key in changes:
                changes[key] = json.dumps(changes[key], ensure_ascii=False)
        if changes:
            assignments = ", ".join(f"{key} = ?" for key in changes)
            conn.execute(f"UPDATE profiles SET {assignments}, updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') "
                         "WHERE id = ?", (*changes.values(), profile_id))
        return _profile(_fetch_profile(conn, profile_id))

    @app.delete("/profiles/{profile_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["profiles"])
    def delete_profile(profile_id: int, conn: Conn) -> Response:
        """Delete a profile and all of its memories."""
        _fetch_profile(conn, profile_id)
        conn.execute("DELETE FROM profiles WHERE id = ?", (profile_id,))
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    # Memories

    @app.post("/profiles/{profile_id}/memories", response_model=Memory, status_code=status.HTTP_201_CREATED,
              tags=["memories"])
    def create_memory(profile_id: int, body: MemoryCreate, conn: Conn, classifier: Clf) -> dict[str, Any]:
        """Store a memory with the classifier's suggestion. Without `labels`, the suggestion is used."""
        _fetch_profile(conn, profile_id)
        memory_id = insert_memory(conn, classifier, profile_id, body.memory_text, labels=body.labels,
                                  approval_status=body.approval_status, sensitive=body.sensitive)
        return _memory(conn, memory_id)

    @app.get("/profiles/{profile_id}/memories", response_model=list[Memory], tags=["memories"])
    def list_memories(profile_id: int, conn: Conn, category: Label | None = None,
                      approval_status: ApprovalStatus | None = None,
                      needs_review: bool | None = Query(default=None, description="Filter by the suggestion's flag.")
                      ) -> list[dict[str, Any]]:
        _fetch_profile(conn, profile_id)
        sql, params = "SELECT * FROM memories WHERE profile_id = ?", [profile_id]
        if approval_status is not None:
            sql += " AND approval_status = ?"
            params.append(approval_status)
        if needs_review is not None:
            sql += " AND needs_review = ?"
            params.append(int(needs_review))
        memories = _memories(conn, conn.execute(sql + " ORDER BY id", params))
        return [m for m in memories if category is None or category in m["labels"]]

    @app.get("/memories/{memory_id}", response_model=Memory, tags=["memories"])
    def get_memory(memory_id: int, conn: Conn) -> dict[str, Any]:
        return _memory(conn, memory_id)

    @app.patch("/memories/{memory_id}", response_model=Memory, tags=["memories"])
    def update_memory(memory_id: int, body: MemoryUpdate, conn: Conn, classifier: Clf) -> dict[str, Any]:
        """Confirm or correct labels, approve, mark sensitive or edit the text.

        Editing the text classifies it again. Unless `labels` is sent in the same request,
        the labels go back to the new suggestion and approval returns to `pending`.
        """
        current = _fetch_memory(conn, memory_id)
        changes = body.model_dump(exclude_unset=True)
        if any(value is None for value in changes.values()):
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, "Fields cannot be set to null.")

        columns: dict[str, Any] = {}
        if "memory_text" in changes and changes["memory_text"] != current["memory_text"]:
            prediction = classifier(changes["memory_text"])
            suggested = canonical_labels(prediction["labels"])
            columns.update(memory_text=changes["memory_text"], suggested_labels=json.dumps(suggested),
                           scores=json.dumps(prediction["scores"]), needs_review=int(prediction["needs_review"]),
                           labels=json.dumps(suggested), label_source="model", approval_status="pending")
        if "labels" in changes:
            columns.update(labels=json.dumps(changes["labels"]), label_source="caregiver")
        if "approval_status" in changes:
            columns["approval_status"] = changes["approval_status"]
        if "sensitive" in changes:
            columns["sensitive"] = int(changes["sensitive"])

        if columns:
            assignments = ", ".join(f"{key} = ?" for key in columns)
            conn.execute(f"UPDATE memories SET {assignments}, updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') "
                         "WHERE id = ?", (*columns.values(), memory_id))
        return _memory(conn, memory_id)

    @app.delete("/memories/{memory_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["memories"])
    def delete_memory(memory_id: int, conn: Conn) -> Response:
        _fetch_memory(conn, memory_id)
        conn.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    # Photos

    @app.post("/memories/{memory_id}/photos", response_model=Photo, status_code=status.HTTP_201_CREATED,
              tags=["photos"])
    def add_photo(memory_id: int, body: PhotoCreate, conn: Conn) -> dict[str, Any]:
        """Attach an old photo to a memory. The "Birlikte" view shows it next to the card."""
        _fetch_memory(conn, memory_id)
        count = conn.execute("SELECT COUNT(*) FROM photos WHERE memory_id = ?", (memory_id,)).fetchone()[0]
        if count >= MAX_PHOTOS_PER_MEMORY:
            raise HTTPException(status.HTTP_409_CONFLICT, f"A memory can have at most {MAX_PHOTOS_PER_MEMORY} photos.")
        try:
            data, content_type = decode_photo(body.image_base64)
        except PhotoError as exc:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(exc)) from exc
        cursor = conn.execute("INSERT INTO photos (memory_id, content_type, data, caption) VALUES (?, ?, ?, ?)",
                              (memory_id, content_type, data, body.caption or None))
        conn.execute("UPDATE memories SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE id = ?",
                     (memory_id,))
        row = conn.execute(f"SELECT {PHOTO_COLUMNS} FROM photos WHERE id = ?", (cursor.lastrowid,)).fetchone()
        return _photo(row)

    @app.get("/photos/{photo_id}", tags=["photos"], response_class=Response,
             responses={200: {"content": {"image/jpeg": {}, "image/png": {}, "image/webp": {}}}})
    def get_photo(photo_id: int, conn: Conn) -> Response:
        """The image itself. A photo never changes once stored, so clients may cache it."""
        row = conn.execute("SELECT content_type, data FROM photos WHERE id = ?", (photo_id,)).fetchone()
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo not found.")
        return Response(content=bytes(row["data"]), media_type=row["content_type"],
                        headers={"Cache-Control": "private, max-age=31536000, immutable"})

    @app.delete("/photos/{photo_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["photos"])
    def delete_photo(photo_id: int, conn: Conn) -> Response:
        row = conn.execute("SELECT memory_id FROM photos WHERE id = ?", (photo_id,)).fetchone()
        if row is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Photo not found.")
        conn.execute("DELETE FROM photos WHERE id = ?", (photo_id,))
        conn.execute("UPDATE memories SET updated_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE id = ?",
                     (row["memory_id"],))
        return Response(status_code=status.HTTP_204_NO_CONTENT)

    # Eligibility

    @app.get("/profiles/{profile_id}/eligible-memories", response_model=EligibleMemories, tags=["eligibility"])
    def eligible_memories(profile_id: int, conn: Conn, category: Label | None = None) -> dict[str, Any]:
        """Memories a card may use: approved, not sensitive, outside excluded topics, in the category."""
        profile = _fetch_profile(conn, profile_id)
        excluded = json.loads(profile["excluded_topics"])
        rows = conn.execute("SELECT * FROM memories WHERE profile_id = ? ORDER BY id", (profile_id,))
        memories = [m for m in _memories(conn, rows) if not ineligibility_reasons(m, excluded, category)]
        return {"profile_id": profile_id, "category": category, "memories": memories}

    @app.get("/memories/{memory_id}/eligibility", response_model=MemoryEligibility, tags=["eligibility"])
    def memory_eligibility(memory_id: int, conn: Conn, category: Label | None = None) -> dict[str, Any]:
        """Explain whether one memory may be used for a card, and if not, why."""
        memory = _memory(conn, memory_id)
        excluded = json.loads(_fetch_profile(conn, memory["profile_id"])["excluded_topics"])
        reasons = ineligibility_reasons(memory, excluded, category)
        return {"memory_id": memory_id, "eligible": not reasons, "reasons": reasons}

    # Cards

    @app.post("/profiles/{profile_id}/cards", response_model=Card, tags=["cards"])
    def create_card(profile_id: int, body: CardRequest, request: Request, conn: Conn) -> dict[str, Any]:
        """Draft a conversation card from the profile's eligible memories.

        With `memory_ids`, those memories are the sources and each must be eligible.
        Otherwise one eligible memory (in `category`, if given) is picked at random.
        Gemini drafts the card; when the draft fails the automatic checks, or Gemini is
        unavailable, the fixed template for the category is returned with the same sources.
        """
        profile = _fetch_profile(conn, profile_id)
        excluded = json.loads(profile["excluded_topics"])
        if body.memory_ids:
            sources, problems = [], {}
            for memory_id in body.memory_ids:
                row = conn.execute("SELECT * FROM memories WHERE id = ?", (memory_id,)).fetchone()
                if row is None:
                    problems[str(memory_id)] = ["not_found"]
                elif row["profile_id"] != profile_id:
                    problems[str(memory_id)] = ["other_profile"]
                else:
                    memory = _memories(conn, [row])[0]
                    reasons = ineligibility_reasons(memory, excluded)
                    if reasons:
                        problems[str(memory_id)] = reasons
                    sources.append(memory)
            if problems:
                raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT,
                                    {"message": "Selected memories cannot be used for a card.", "ineligible": problems})
        else:
            rows = conn.execute("SELECT * FROM memories WHERE profile_id = ? ORDER BY id", (profile_id,))
            eligible = [m for m in _memories(conn, rows) if not ineligibility_reasons(m, excluded, body.category)]
            if not eligible:
                raise HTTPException(status.HTTP_404_NOT_FOUND, "No eligible memories for a card.")
            sources = [random.choice(eligible)]

        category = body.category or sources[0]["labels"][0]
        card = make_card(sources, profile_id=profile_id, address=profile["form_of_address"],
                         excluded_topics=excluded, category=category, drafter=request.app.state.card_drafter)
        cited = set(card["source_ids"])
        return {"profile_id": profile_id, "category": category, **card,
                "sources": [source for source in sources if source["id"] in cited]}


def _lazy_app() -> FastAPI:
    return create_app()


def __getattr__(name: str) -> Any:
    # `uvicorn backend.main:app` builds the app on first access, so importing this module
    # in tests does not create the default database file.
    if name == "app":
        globals()["app"] = application = _lazy_app()
        return application
    raise AttributeError(name)
