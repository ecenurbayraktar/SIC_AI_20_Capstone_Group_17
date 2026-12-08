"""Train and evaluate the HatıranYeter memory classifier.

Usage, from the repository root:

    python -m ml.train
    python -m ml.train --data path/to/memories.json --repeats 10

The model is character 3-5 gram TF-IDF with one-vs-rest Logistic Regression over
the five specific labels. Each label gets its own decision threshold, chosen on
out-of-fold predictions. OTHER is returned when no specific label passes.

Evaluation is repeated profile-grouped K-fold cross-validation. Inside every
outer fold, thresholds are tuned only on the training part, so a fold is never
scored by a threshold it helped choose. The exported model is fitted on all
records.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
import sys
from datetime import date
from importlib.metadata import version
from pathlib import Path

import joblib
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, precision_score, recall_score
from sklearn.model_selection import GroupKFold
from sklearn.multiclass import OneVsRestClassifier
from sklearn.pipeline import Pipeline

from ml.data import DEFAULT_DATASET, LABELS, SPECIFIC_LABELS, encode, load_records, validate_records, with_other

REPO_ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = REPO_ROOT / "ml" / "artifacts" / "v2"
MODEL_FILE = "hatiranyeter_classifier.joblib"
FORMAT_VERSION = 2
THRESHOLD_GRID = np.round(np.arange(0.20, 0.701, 0.02), 2)
TFIDF_OPTIONS = {"analyzer": "char_wb", "ngram_range": (3, 5), "lowercase": False, "strip_accents": None}
CLASSIFIER_OPTIONS = {"C": 1.0, "class_weight": "balanced", "solver": "lbfgs", "max_iter": 3000}


def make_pipeline() -> Pipeline:
    return Pipeline([
        ("tfidf", TfidfVectorizer(**TFIDF_OPTIONS)),
        ("classifier", OneVsRestClassifier(LogisticRegression(**CLASSIFIER_OPTIONS))),
    ])


def shuffled_groups(groups: np.ndarray, rng: np.random.Generator) -> np.ndarray:
    """Relabel profiles randomly so GroupKFold builds different folds each repeat."""
    unique = np.unique(groups)
    mapping = dict(zip(unique, rng.permutation(len(unique))))
    return np.array([mapping[g] for g in groups])


def out_of_fold_probabilities(texts, targets, groups, folds: int) -> np.ndarray:
    probabilities = np.zeros(targets.shape, dtype=float)
    for train_idx, test_idx in GroupKFold(n_splits=folds).split(texts, targets, groups):
        model = make_pipeline().fit(texts[train_idx], targets[train_idx])
        probabilities[test_idx] = model.predict_proba(texts[test_idx])
    return probabilities


def tune_thresholds(probabilities: np.ndarray, targets: np.ndarray) -> np.ndarray:
    """Per label, the lowest grid threshold with the best F1 on these predictions."""
    thresholds = np.empty(targets.shape[1])
    for j in range(targets.shape[1]):
        scores = [f1_score(targets[:, j], probabilities[:, j] >= t, zero_division=0) for t in THRESHOLD_GRID]
        thresholds[j] = THRESHOLD_GRID[int(np.argmax(scores))]
    return thresholds


def decide(probabilities: np.ndarray, thresholds: np.ndarray) -> np.ndarray:
    """Apply thresholds; return a 0/1 matrix over LABELS with OTHER derived."""
    return with_other((probabilities >= thresholds).astype(int))


def _mean_std(values) -> dict:
    return {"mean": round(float(np.mean(values)), 3), "std": round(float(np.std(values)), 3)}


def cross_validate(texts, targets, groups, repeats: int, folds: int, seed: int) -> dict:
    rng = np.random.default_rng(seed)
    truth_all = with_other(targets)
    macro, micro, other_rate = [], [], []
    precision, recall, f1 = [], [], []
    for _ in range(repeats):
        g = shuffled_groups(groups, rng)
        for train_idx, test_idx in GroupKFold(n_splits=folds).split(texts, targets, g):
            inner = out_of_fold_probabilities(texts[train_idx], targets[train_idx], g[train_idx], folds)
            thresholds = tune_thresholds(inner, targets[train_idx])
            model = make_pipeline().fit(texts[train_idx], targets[train_idx])
            predicted = decide(model.predict_proba(texts[test_idx]), thresholds)
            truth = truth_all[test_idx]
            macro.append(f1_score(truth, predicted, average="macro", zero_division=0))
            micro.append(f1_score(truth, predicted, average="micro", zero_division=0))
            other_rate.append(predicted[:, -1].mean())
            precision.append(precision_score(truth, predicted, average=None, zero_division=0))
            recall.append(recall_score(truth, predicted, average=None, zero_division=0))
            f1.append(f1_score(truth, predicted, average=None, zero_division=0))
    return {
        "method": f"{repeats} x {folds}-fold profile-grouped cross-validation; "
                  "thresholds tuned on inner out-of-fold predictions of each training part",
        "evaluations": repeats * folds,
        "macro_f1": _mean_std(macro),
        "micro_f1": _mean_std(micro),
        "predicted_other_rate": _mean_std(other_rate),
        "per_label": [
            {
                "label": label,
                "precision": round(float(np.mean(precision, axis=0)[j]), 3),
                "recall": round(float(np.mean(recall, axis=0)[j]), 3),
                "f1": round(float(np.mean(f1, axis=0)[j]), 3),
                "memories": int(truth_all[:, j].sum()),
            }
            for j, label in enumerate(LABELS)
        ],
    }


def _relative(path: Path) -> str:
    resolved = path.resolve()
    return resolved.relative_to(REPO_ROOT).as_posix() if resolved.is_relative_to(REPO_ROOT) else path.name


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Train the HatıranYeter memory classifier.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--out-dir", type=Path, default=ARTIFACT_DIR)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--folds", type=int, default=5)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)

    records = load_records(args.data)
    issues = validate_records(records)
    for issue in issues:
        print(issue)
    if any(issue.blocking for issue in issues):
        print("Fix the errors above before training. Nothing was written.", file=sys.stderr)
        return 1

    texts, targets, groups = encode(records)
    print(f"{len(records)} memories, {len(np.unique(groups))} profiles. Cross-validating...")
    evaluation = cross_validate(texts, targets, groups, args.repeats, args.folds, args.seed)
    print(f"Macro F1 {evaluation['macro_f1']['mean']} ± {evaluation['macro_f1']['std']}; "
          f"micro F1 {evaluation['micro_f1']['mean']} ± {evaluation['micro_f1']['std']}")

    oof = out_of_fold_probabilities(texts, targets, shuffled_groups(groups, np.random.default_rng(args.seed)), args.folds)
    thresholds = {label: float(t) for label, t in zip(SPECIFIC_LABELS, tune_thresholds(oof, targets))}
    pipeline = make_pipeline().fit(texts, targets)
    print("Thresholds:", thresholds)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump({"format_version": FORMAT_VERSION, "pipeline": pipeline,
                 "labels": list(SPECIFIC_LABELS), "thresholds": thresholds}, args.out_dir / MODEL_FILE)
    config = {
        "format_version": FORMAT_VERSION,
        "artifact": MODEL_FILE,
        "trained_on": date.today().isoformat(),
        "model": "One-vs-rest Logistic Regression over the five specific labels",
        "features": "Character 3-5 gram TF-IDF (char_wb)",
        "labels": list(SPECIFIC_LABELS),
        "other_rule": "OTHER is returned when no specific label reaches its threshold",
        "thresholds": thresholds,
        "tfidf": {**TFIDF_OPTIONS, "ngram_range": list(TFIDF_OPTIONS["ngram_range"])},
        "classifier": CLASSIFIER_OPTIONS,
        "normalization": {"unicode": "NFC", "case": "Turkish lowercase", "whitespace": "collapse"},
        "training_data": {
            "file": _relative(args.data),
            "sha256": hashlib.sha256(args.data.read_bytes()).hexdigest(),
            "memories": len(records),
            "profiles": int(len(np.unique(groups))),
        },
        "runtime": {
            "python": platform.python_version(),
            "packages": {name: version(name) for name in ("scikit-learn", "numpy", "scipy", "joblib")},
        },
        "seed": args.seed,
    }
    (args.out_dir / "model_config.json").write_text(json.dumps(config, ensure_ascii=False, indent=2) + "\n", "utf-8")
    (args.out_dir / "evaluation_results.json").write_text(
        json.dumps({"format_version": FORMAT_VERSION, **evaluation}, ensure_ascii=False, indent=2) + "\n", "utf-8")
    print(f"Saved {_relative(args.out_dir / MODEL_FILE)}, model_config.json and evaluation_results.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
