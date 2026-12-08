from unicodedata import normalize

from ml.text import normalize_memory_text


def test_turkish_dotted_and_dotless_i():
    assert normalize_memory_text("İZMİR") == "izmir"
    assert normalize_memory_text("ISPARTA") == "ısparta"


def test_composes_decomposed_characters():
    decomposed = normalize("NFD", "Gülüşü")
    assert normalize_memory_text(decomposed) == "gülüşü"


def test_collapses_whitespace():
    assert normalize_memory_text("  Annemle \t her\npazar  ") == "annemle her pazar"


def test_empty_stays_empty():
    assert normalize_memory_text("   ") == ""
