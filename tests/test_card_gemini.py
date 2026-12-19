"""Gemini drafter with a fake client: no network and no API key in tests."""

from __future__ import annotations

import json
from types import SimpleNamespace

from backend.cards.drafts import CardContext
import pytest

from backend.cards.gemini import DEFAULT_MODELS, RESPONSE_SCHEMA, GeminiDrafter, build_prompt, drafter_from_env

CONTEXT = CardContext(address="Ayşe Hanım", category="FOOD",
                      sources=[{"id": 3, "memory_text": "Her pazar kızımla börek yapardık."}])


class FakeModels:
    def __init__(self, text, failing=()):
        self.text, self.failing, self.calls = text, set(failing), []

    def generate_content(self, **kwargs):
        self.calls.append(kwargs)
        if kwargs["model"] in self.failing:
            raise RuntimeError("503 UNAVAILABLE")
        return SimpleNamespace(text=self.text)


def fake_client(text, failing=()):
    return SimpleNamespace(models=FakeModels(text, failing))


def test_prompt_lists_address_category_and_sources():
    prompt = build_prompt(CONTEXT)
    assert "Ayşe Hanım" in prompt and "FOOD" in prompt
    assert '"id": 3' in prompt and "Her pazar kızımla börek yapardık." in prompt


def test_drafter_sends_prompt_and_schema_and_returns_text():
    output = json.dumps({"opener": "a", "question": "b?", "choices": [], "source_ids": [3]})
    client = fake_client(output)
    drafter = GeminiDrafter(client=client, models=("gemini-test",))
    assert drafter(CONTEXT) == output
    (call,) = client.models.calls
    assert call["model"] == "gemini-test"
    assert call["contents"] == build_prompt(CONTEXT)
    config = call["config"]
    assert config["response_mime_type"] == "application/json"
    assert config["response_json_schema"] == RESPONSE_SCHEMA
    assert "hatırlıyor musunuz" in config["system_instruction"]
    assert "atölyeniz" in config["system_instruction"] and "sana" in config["system_instruction"]


def test_failed_model_falls_back_to_the_next():
    output = json.dumps({"opener": "a", "question": "b?", "choices": [], "source_ids": [3]})
    client = fake_client(output, failing={"gemini-busy"})
    assert GeminiDrafter(client=client, models=("gemini-busy", "gemini-lite"))(CONTEXT) == output
    assert [call["model"] for call in client.models.calls] == ["gemini-busy", "gemini-lite"]


def test_error_is_raised_when_every_model_fails():
    client = fake_client("{}", failing={"a", "b"})
    with pytest.raises(RuntimeError):
        GeminiDrafter(client=client, models=("a", "b"))(CONTEXT)
    assert len(client.models.calls) == 2


def test_schema_requires_every_card_field():
    assert set(RESPONSE_SCHEMA["required"]) == {"opener", "question", "choices", "source_ids"}


def test_no_api_key_means_no_drafter(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert drafter_from_env() is None


def test_drafter_from_env_reads_key_and_model(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    drafter = drafter_from_env()
    assert drafter.models == DEFAULT_MODELS and drafter.api_key == "test-key"
    monkeypatch.setenv("GEMINI_MODEL", "gemini-other")
    assert drafter_from_env().models == ("gemini-other",)
    monkeypatch.setenv("GEMINI_MODEL", " gemini-a, gemini-b ,")
    assert drafter_from_env().models == ("gemini-a", "gemini-b")
