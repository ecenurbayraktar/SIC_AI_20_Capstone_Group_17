"""Turkish text normalization shared by training and inference."""

from unicodedata import normalize

TURKISH_CASE_MAP = str.maketrans({"I": "ı", "İ": "i"})


def normalize_memory_text(text: str) -> str:
    """Apply Unicode NFC, Turkish lowercasing and whitespace collapsing."""
    nfc = normalize("NFC", text)
    return " ".join(nfc.translate(TURKISH_CASE_MAP).lower().split())
