from pathlib import Path

import pytest

from ml.data import SPECIFIC_LABELS
from ml.inference import (
    REVIEW_MARGIN,
    load_model,
    normalize_memory_text,
    predict_memory,
    predict_memory_details,
)

BASELINE = Path(__file__).resolve().parents[1] / "ml" / "artifacts" / "hatiranyeter_baseline.joblib"


@pytest.fixture(scope="module")
def model():
    return load_model()


def test_normalize_is_reexported():
    assert normalize_memory_text("  İZMİR ") == "izmir"


def test_rejects_non_text(model):
    with pytest.raises(TypeError):
        predict_memory(None, model)


def test_rejects_blank_text(model):
    with pytest.raises(ValueError):
        predict_memory(" \t\n", model)


def test_documented_example_contains_food(model):
    assert "FOOD" in predict_memory("Annemle her pazar birlikte börek yapardık.", model)


def test_never_returns_empty(model):
    for text in ["Askerliğimi Erzurum'da yaptım, çok soğuktu.", "...", "Yağmuru dinledim."]:
        assert predict_memory(text, model)


def test_details_have_scores_for_specific_labels(model):
    details = predict_memory_details("Babam otuz yıl demiryolunda makinist olarak çalıştı.", model)
    assert set(details["scores"]) == set(SPECIFIC_LABELS)
    assert all(0.0 <= score <= 1.0 for score in details["scores"].values())
    assert details["labels"] == predict_memory("Babam otuz yıl demiryolunda makinist olarak çalıştı.", model)


def test_other_always_needs_review(model):
    details = predict_memory_details("...", model)
    assert details["labels"] == ["OTHER"]
    assert details["needs_review"] is True


def test_scores_near_threshold_need_review(model):
    details = predict_memory_details("Gençken her hafta sonu bağlama çalardım.", model)
    near = any(abs(details["scores"][label] - model["thresholds"][label]) < REVIEW_MARGIN for label in SPECIFIC_LABELS)
    if near:
        assert details["needs_review"] is True


def test_baseline_bundle_still_loads():
    baseline = load_model(BASELINE)
    assert baseline["format_version"] == 1
    details = predict_memory_details("Annemle her pazar birlikte börek yapardık.", baseline)
    assert details["labels"] == ["FAMILY", "FOOD"]
    assert details["needs_review"] is False
    abstained = predict_memory_details("Askerliğimi Erzurum'da yaptım, çok soğuktu.", baseline)
    assert abstained["labels"] == [] and abstained["needs_review"] is True
