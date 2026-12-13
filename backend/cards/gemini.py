"""Draft cards with Gemini through the Google Gen AI SDK.

Settings come from environment variables:

- ``GEMINI_API_KEY``: API key; without it no drafter is built and templates are used
- ``GEMINI_MODEL``: model id (default ``DEFAULT_MODEL``)

Only the selected eligible memories (id and text) are sent: never sensitive, unapproved
or excluded memories, and no profile fields other than the form of address.
"""

from __future__ import annotations

import json
import os
from typing import Any

from backend.cards.checks import OPENER_MAX_WORDS, QUESTION_MAX_WORDS
from backend.cards.drafts import CardContext

DEFAULT_MODEL = "gemini-3.8-flash"
TIMEOUT_MS = 20_000

SYSTEM_INSTRUCTION = f"""\
You write one Turkish conversation card for a family caregiver of a person living with dementia.
The caregiver reads the card aloud to share a familiar memory. The card never tests memory.

Rules:
1. Share, don't quiz. Start from the memory as something the caregiver shares. Never ask the person
   to recall a fact. Never use "hatırlıyor musunuz", "hatırladınız mı", "bilin bakalım",
   "kim olduğumu biliyor musunuz" or similar forms.
2. Ask one easy question about a feeling, a preference or a sensory detail, or offer two concrete
   choices. One idea, short sentences, everyday words. There is no wrong answer.
3. Use only details from the source memories. Every person, place, object, year and activity must
   appear in a source you cite. Do not invent details, relationships or emotions.
4. Address the person with the given form of address, in a warm, adult tone. No childish wording,
   no exaggerated praise, no medical, diagnostic, therapeutic or treatment language.
5. Do not centre the card on loss, death, illness or conflict.

Fields:
- opener: one or two sentences the caregiver says, sharing the memory, at most {OPENER_MAX_WORDS} words.
- question: one question with exactly one question mark, at most {QUESTION_MAX_WORDS} words.
- choices: either an empty list or exactly two short options taken from the sources.
- source_ids: the ids of the source memories the card uses.
If the sources are too thin for a card, return an empty opener.
"""

RESPONSE_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "opener": {"type": "string"},
        "question": {"type": "string"},
        "choices": {"type": "array", "items": {"type": "string"}, "maxItems": 2},
        "source_ids": {"type": "array", "items": {"type": "integer"}},
    },
    "required": ["opener", "question", "choices", "source_ids"],
}


def build_prompt(context: CardContext) -> str:
    sources = "\n".join(json.dumps({"id": s["id"], "memory_text": s["memory_text"]}, ensure_ascii=False)
                        for s in context.sources)
    return (f"Form of address: {context.address}\n"
            f"Category: {context.category}\n"
            f"Source memories (JSON lines):\n{sources}\n")


class GeminiDrafter:
    """Callable drafter. The SDK client is created on first use, so tests can pass a fake one."""

    def __init__(self, *, api_key: str | None = None, model: str = DEFAULT_MODEL, client: Any = None) -> None:
        self.api_key, self.model, self._client = api_key, model, client

    def _get_client(self) -> Any:
        if self._client is None:
            from google import genai

            self._client = genai.Client(api_key=self.api_key, http_options={"timeout": TIMEOUT_MS})
        return self._client

    def __call__(self, context: CardContext) -> str | None:
        response = self._get_client().models.generate_content(
            model=self.model,
            contents=build_prompt(context),
            config={"system_instruction": SYSTEM_INSTRUCTION, "temperature": 0.4,
                    "response_mime_type": "application/json", "response_json_schema": RESPONSE_SCHEMA},
        )
        return response.text


def drafter_from_env() -> GeminiDrafter | None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    return GeminiDrafter(api_key=api_key, model=os.environ.get("GEMINI_MODEL", "").strip() or DEFAULT_MODEL)
