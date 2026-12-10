"""Wrap the project's classifier (ml.inference) so the API can load it once or swap in a fake."""

from __future__ import annotations

from pathlib import Path
from threading import Lock
from typing import Protocol

from ml.inference import DEFAULT_MODEL_PATH, MemoryModel, MemoryPrediction, load_model, predict_memory_details


class Classifier(Protocol):
    def __call__(self, text: str) -> MemoryPrediction: ...


class MemoryClassifier:
    """Load the Joblib bundle on first use and reuse it for every request."""

    def __init__(self, model_path: str | Path = DEFAULT_MODEL_PATH) -> None:
        self.model_path = Path(model_path)
        self._model: MemoryModel | None = None
        self._lock = Lock()

    def _get_model(self) -> MemoryModel:
        if self._model is None:
            with self._lock:
                if self._model is None:
                    self._model = load_model(self.model_path)
        return self._model

    def __call__(self, text: str) -> MemoryPrediction:
        return predict_memory_details(text, self._get_model())
