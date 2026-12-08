"""Load a trained memory classifier and predict from raw Turkish text.

Two bundle formats are supported:

- Format 2 (``ml/artifacts/v2/``, written by ``python -m ml.train``): five specific
  labels with per-label thresholds. OTHER is returned when no label passes, so a
  prediction is never empty.
- Format 1 (``ml/artifacts/hatiranyeter_baseline.joblib``, written by the baseline
  notebook): six labels at the default threshold. An empty list means the model
  abstained.

Load Joblib files only from trusted sources.
"""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict

import joblib
from sklearn.pipeline import Pipeline

from ml.text import normalize_memory_text

__all__ = ["DEFAULT_MODEL_PATH", "REVIEW_MARGIN", "MemoryModel", "load_model", "normalize_memory_text",
           "predict_memory", "predict_memory_details"]

ARTIFACTS = Path(__file__).resolve().parent / "artifacts"
DEFAULT_MODEL_PATH = ARTIFACTS / "v2" / "hatiranyeter_classifier.joblib"
REVIEW_MARGIN = 0.05


class MemoryModel(TypedDict):
    format_version: int
    pipeline: Pipeline
    labels: list[str]
    thresholds: dict[str, float]


class MemoryPrediction(TypedDict):
    labels: list[str]
    scores: dict[str, float]
    needs_review: bool


def load_model(path: str | Path = DEFAULT_MODEL_PATH) -> MemoryModel:
    """Load a format-1 or format-2 bundle from a trusted local Joblib file."""
    artifact = joblib.load(path)
    if not isinstance(artifact, dict) or not isinstance(artifact.get("pipeline"), Pipeline):
        raise ValueError("Expected a HatıranYeter model bundle with a scikit-learn pipeline.")

    if artifact.get("format_version") == 2:
        labels, thresholds = list(artifact["labels"]), dict(artifact["thresholds"])
        if set(thresholds) != set(labels) or "OTHER" in labels:
            raise ValueError("A format-2 bundle needs one threshold per specific label and no OTHER column.")
        return {"format_version": 2, "pipeline": artifact["pipeline"], "labels": labels, "thresholds": thresholds}

    encoder = artifact.get("label_encoder")
    labels = [str(label) for label in getattr(encoder, "classes_", ())]
    if "OTHER" not in labels:
        raise ValueError("A format-1 bundle needs a fitted label encoder that includes OTHER.")
    return {"format_version": 1, "pipeline": artifact["pipeline"], "labels": labels,
            "thresholds": {label: 0.5 for label in labels}}


def _prepare(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("Memory text must be a string.")
    prepared = normalize_memory_text(text)
    if not prepared:
        raise ValueError("Memory text must contain at least one non-whitespace character.")
    return prepared


def predict_memory_details(text: str, model: MemoryModel) -> MemoryPrediction:
    """Return labels, per-label probabilities and whether a caregiver should check them.

    ``needs_review`` is true when no specific label passes (OTHER for format 2, an
    empty list for format 1) or when any specific label's score lies within
    ``REVIEW_MARGIN`` of its threshold.
    """
    probabilities = model["pipeline"].predict_proba([_prepare(text)])[0]
    scores = {label: round(float(p), 4) for label, p in zip(model["labels"], probabilities)}
    specific = [label for label in model["labels"] if label != "OTHER"]
    passed = [label for label in specific if scores[label] >= model["thresholds"][label]]

    if model["format_version"] == 2:
        labels = passed or ["OTHER"]
    else:
        other_passed = scores["OTHER"] >= 0.5
        labels = passed or (["OTHER"] if other_passed else [])
        scores = {label: scores[label] for label in specific}

    borderline = any(abs(scores[label] - model["thresholds"][label]) < REVIEW_MARGIN for label in specific)
    return {"labels": labels, "scores": scores, "needs_review": not passed or borderline}


def predict_memory(text: str, model: MemoryModel) -> list[str]:
    """Return the predicted labels in label order."""
    return predict_memory_details(text, model)["labels"]
