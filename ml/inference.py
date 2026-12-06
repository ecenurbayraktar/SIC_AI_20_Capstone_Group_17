"""Load the trained memory classifier and predict from raw Turkish text."""

from pathlib import Path
from typing import TypedDict
from unicodedata import normalize

import joblib
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MultiLabelBinarizer


DEFAULT_MODEL_PATH = Path(__file__).resolve().parent / "artifacts" / "hatiranyeter_baseline.joblib"
TURKISH_CASE_MAP = str.maketrans({"I": "ı", "İ": "i"})


class MemoryModel(TypedDict):
    pipeline: Pipeline
    label_encoder: MultiLabelBinarizer


def normalize_memory_text(text: str) -> str:
    """Apply the training notebook's Turkish case and whitespace rules."""
    nfc = normalize("NFC", text)
    return " ".join(nfc.translate(TURKISH_CASE_MAP).lower().split())


def load_model(path: str | Path = DEFAULT_MODEL_PATH) -> MemoryModel:
    """Load the pipeline and encoder from a trusted local Joblib file."""
    artifact = joblib.load(path)
    if not isinstance(artifact, dict):
        raise ValueError("Expected a HatıranYeter model bundle.")

    pipeline = artifact.get("pipeline")
    encoder = artifact.get("label_encoder")
    if not isinstance(pipeline, Pipeline) or not isinstance(encoder, MultiLabelBinarizer):
        raise ValueError("The bundle must contain a scikit-learn pipeline and a label encoder.")
    if "OTHER" not in getattr(encoder, "classes_", ()):
        raise ValueError("The fitted label encoder must include OTHER.")

    return {"pipeline": pipeline, "label_encoder": encoder}


def predict_memory(text: str, model: MemoryModel) -> list[str]:
    """Return labels in encoder order. An empty list means the model abstained."""
    if not isinstance(text, str):
        raise TypeError("Memory text must be a string.")
    prepared_text = normalize_memory_text(text)
    if not prepared_text:
        raise ValueError("Memory text must contain at least one non-whitespace character.")

    prediction = model["pipeline"].predict([prepared_text])
    assigned = model["label_encoder"].inverse_transform(prediction)[0]
    specific_labels = [label for label in assigned if label != "OTHER"]
    return specific_labels or list(assigned)
