import numpy as np

from ml.audit import disagreements, render_markdown


def records():
    return [
        {"memory_id": "A", "memory_text": "Annemle börek yapardık.", "labels": ["FAMILY", "FOOD"]},
        {"memory_id": "B", "memory_text": "Fabrikada ustaydım.", "labels": ["CAREER"]},
        {"memory_id": "C", "memory_text": "Yağmuru dinledim.", "labels": ["OTHER"]},
    ]


THRESHOLDS = np.full(5, 0.5)


def test_agreeing_records_are_not_listed():
    probabilities = np.array([
        [0.8, 0.1, 0.1, 0.1, 0.9],
        [0.1, 0.9, 0.1, 0.1, 0.1],
        [0.2, 0.2, 0.2, 0.2, 0.2],
    ])
    assert disagreements(records(), probabilities, THRESHOLDS) == []


def test_confident_missing_and_doubtful_present_labels():
    probabilities = np.array([
        [0.8, 0.1, 0.1, 0.1, 0.15],   # FOOD present but far below threshold
        [0.1, 0.9, 0.85, 0.1, 0.1],   # HOBBY missing but far above threshold
        [0.2, 0.2, 0.2, 0.2, 0.55],   # FOOD slightly above: not confident enough
    ])
    rows = disagreements(records(), probabilities, THRESHOLDS, margin=0.25)
    assert [(r["memory_id"], r["suggest_add"], r["suggest_remove"]) for r in rows] == [
        ("A", [], ["FOOD"]),
        ("B", ["HOBBY"], []),
    ]


def test_rows_sorted_by_strength():
    probabilities = np.array([
        [0.8, 0.1, 0.1, 0.1, 0.20],
        [0.1, 0.9, 0.99, 0.1, 0.1],
        [0.2, 0.2, 0.2, 0.2, 0.2],
    ])
    rows = disagreements(records(), probabilities, THRESHOLDS, margin=0.25)
    assert [r["memory_id"] for r in rows] == ["B", "A"]


def test_markdown_lists_each_row():
    probabilities = np.array([
        [0.8, 0.1, 0.1, 0.1, 0.15],
        [0.1, 0.9, 0.85, 0.1, 0.1],
        [0.2, 0.2, 0.2, 0.2, 0.2],
    ])
    text = render_markdown(disagreements(records(), probabilities, THRESHOLDS, margin=0.25), total=3)
    assert "| A |" in text and "| B |" in text and "Yağmuru" not in text
