import copy

import numpy as np
import pytest

from ml.data import DEFAULT_DATASET, SPECIFIC_LABELS, encode, load_records, validate_records, with_other

VALID = {
    "memory_id": "T001",
    "profile_id": "P001",
    "memory_text": "Annemle her pazar sabahı birlikte börek açar, komşulara dağıtırdık.",
    "labels": ["FAMILY", "FOOD"],
    "approval_status": "approved",
    "sensitive": False,
    "source_id": "test_001",
    "is_synthetic": True,
}


def record(**changes):
    item = copy.deepcopy(VALID)
    item.update(changes)
    return item


def blocking(issues):
    return [issue.problem for issue in issues if issue.blocking]


def test_valid_record_has_no_issues():
    assert validate_records([record()]) == []


@pytest.mark.parametrize("changes, expected", [
    ({"labels": ["OTHER", "FOOD"]}, "OTHER combined"),
    ({"labels": ["SPORT"]}, "unknown labels"),
    ({"labels": []}, "no labels"),
    ({"labels": ["FOOD", "FOOD"]}, "repeated label"),
    ({"sensitive": "no"}, "should be bool"),
])
def test_blocking_problems(changes, expected):
    problems = blocking(validate_records([record(**changes)]))
    assert any(expected in problem for problem in problems), problems


def test_missing_field_is_blocking():
    item = record()
    del item["source_id"]
    assert any("missing field 'source_id'" in p for p in blocking(validate_records([item])))


def test_duplicate_ids_are_blocking():
    second = record(source_id="test_002", memory_text="Babamla her yaz bağda üzüm toplar, pekmez kaynatırdık.")
    assert any("duplicate memory_id" in p for p in blocking(validate_records([record(), second])))


def test_length_outside_range_is_only_a_warning():
    issues = validate_records([record(memory_text="Kısa bir not.")])
    assert issues and not blocking(issues)


def test_encode_returns_specific_labels_only():
    texts, targets, groups = encode([record(), record(memory_id="T002", labels=["OTHER"])])
    assert targets.shape == (2, len(SPECIFIC_LABELS))
    assert targets[1].sum() == 0
    assert texts[0].startswith("annemle")
    assert list(groups) == ["P001", "P001"]


def test_with_other_marks_rows_without_labels():
    full = with_other(np.array([[1, 0, 0, 0, 1], [0, 0, 0, 0, 0]]))
    assert full[:, -1].tolist() == [0, 1]


def test_shipped_dataset_has_no_blocking_issue():
    assert blocking(validate_records(load_records(DEFAULT_DATASET))) == []
