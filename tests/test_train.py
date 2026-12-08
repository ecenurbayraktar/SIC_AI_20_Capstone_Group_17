import json

import numpy as np

from ml import train
from ml.data import LABELS


def test_decide_derives_other():
    probabilities = np.array([[0.9, 0.1, 0.1, 0.1, 0.1], [0.2, 0.2, 0.2, 0.2, 0.2]])
    decided = train.decide(probabilities, np.full(5, 0.5))
    assert decided.shape == (2, len(LABELS))
    assert decided[0].tolist() == [1, 0, 0, 0, 0, 0]
    assert decided[1].tolist() == [0, 0, 0, 0, 0, 1]


def test_tune_thresholds_finds_separating_value():
    probabilities = np.array([[0.30], [0.35], [0.60], [0.65]])
    targets = np.array([[0], [0], [1], [1]])
    threshold = train.tune_thresholds(probabilities, targets)[0]
    assert 0.35 < threshold <= 0.60


def test_tune_thresholds_survives_label_without_positives():
    probabilities = np.array([[0.3, 0.4], [0.6, 0.2]])
    targets = np.array([[0, 0], [1, 0]])
    thresholds = train.tune_thresholds(probabilities, targets)
    assert thresholds[1] == train.THRESHOLD_GRID[0]


def write_dataset(path, memories):
    path.write_text(json.dumps({"memories": memories}, ensure_ascii=False), encoding="utf-8")


def small_dataset():
    themes = {
        "FAMILY": "annem babam kardeşim ailece bayramda toplanır sofrada sohbet ederdik",
        "CAREER": "fabrikada vardiya ustası olarak çalışır iş arkadaşlarımla mesaiye kalırdım",
        "HOBBY": "boş vakitlerimde bağlama çalar resim yapar bahçede çiçek yetiştirirdim",
        "TRAVEL": "yazın trenle Karadeniz'e gider yaylaları gezer yeni şehirler görürdük",
        "FOOD": "fırında börek pişirir hamur açar tarçınlı kurabiye yapardım her sabah",
    }
    memories = []
    for i in range(60):
        label = list(themes)[i % 5]
        memories.append({
            "memory_id": f"S{i:03d}", "profile_id": f"P{i:03d}",
            "memory_text": f"{themes[label]} ve bu anı {i}. kez aklıma geliyor bugün",
            "labels": [label], "approval_status": "approved", "sensitive": False,
            "source_id": f"small_{i:03d}", "is_synthetic": True,
        })
    return memories


def test_main_refuses_invalid_data(tmp_path):
    bad = small_dataset()
    bad[0]["labels"] = ["OTHER", "FOOD"]
    data = tmp_path / "bad.json"
    write_dataset(data, bad)
    out = tmp_path / "out"
    assert train.main(["--data", str(data), "--out-dir", str(out), "--repeats", "1", "--folds", "3"]) == 1
    assert not out.exists()


def test_main_writes_format_2_artifacts(tmp_path):
    data = tmp_path / "small.json"
    write_dataset(data, small_dataset())
    out = tmp_path / "out"
    assert train.main(["--data", str(data), "--out-dir", str(out), "--repeats", "1", "--folds", "3"]) == 0
    config = json.loads((out / "model_config.json").read_text(encoding="utf-8"))
    evaluation = json.loads((out / "evaluation_results.json").read_text(encoding="utf-8"))
    assert (out / train.MODEL_FILE).is_file()
    assert config["format_version"] == 2
    assert set(config["thresholds"]) == {"FAMILY", "CAREER", "HOBBY", "TRAVEL", "FOOD"}
    assert evaluation["macro_f1"]["mean"] > 0.8
    assert [row["label"] for row in evaluation["per_label"]] == list(LABELS)
