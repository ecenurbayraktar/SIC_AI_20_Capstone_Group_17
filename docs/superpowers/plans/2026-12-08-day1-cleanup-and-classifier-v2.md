# Day 1: Repository Cleanup and Classifier v2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Reorganize the repository and replace the notebook baseline with a script-trained classifier that has per-label thresholds, a derived OTHER label and a review flag.

**Architecture:** `ml/text.py` holds Turkish normalization. `ml/data.py` loads, validates and encodes records. `ml/train.py` cross-validates, tunes thresholds and exports a format-2 bundle. `ml/inference.py` loads format-1 (baseline) and format-2 bundles and returns labels, scores and `needs_review`.

**Tech Stack:** Python 3.11+, scikit-learn, NumPy, joblib, pytest, GitHub Actions.

**Spec:** Roadmap doc "HatıranYeter: Tutarsızlıklar ve 28 Aralık Yol Haritası" (sections Kapsam kararı, Model deneyleri, Kararlar) and decisions S1–S7 agreed in chat on 8 December 2026.

## Global Constraints

- Labels, in order: FAMILY, CAREER, HOBBY, TRAVEL, FOOD, OTHER.
- The model learns only the five specific labels; OTHER is returned when no specific label reaches its threshold (S1).
- Reported performance is 5 × 5 profile-grouped cross-validation, thresholds tuned on inner out-of-fold predictions only (S2).
- `needs_review` is true when the result is OTHER by rule, or any specific score is within 0.05 of its threshold (S3).
- Python 3.11+; pinned versions in `requirements.txt`; CI on Python 3.12 (S4).
- Repository documents in English; card examples in Turkish (S5).
- One small commit per approved item on `main` (S6).
- Python code is written test-first; Expo screens are covered by type checking and Playwright later (S7).
- The baseline v1 bundle stays at `ml/artifacts/` and the v1.1 guide keeps its file name, because the dataset expansion pipeline (`scripts/dataset/`) reads both paths. The baseline bundle and the v1.1 dataset stay reproducible and loadable.

## Review Focus

- Text that is only whitespace or punctuation: inference raises `ValueError` for empty-after-normalization text; punctuation-only text returns OTHER with `needs_review: true`.
- Turkish dotted/dotless I in input (`İZMİR`, `ISPARTA`): normalized to `izmir`, `ısparta`.
- A dataset with a label that never occurs in a training fold: training must not crash; thresholds fall back to the grid value with the best F1 (0 F1 everywhere picks the lowest threshold).
- Loading the old baseline bundle through the new `load_model`: still returns labels; `needs_review` true when the baseline abstains.
- A dataset record that violates the schema: `python -m ml.train` exits with code 1 and prints the record id, without writing artifacts.

---

### Task 1: Tooling

**Files:** Create `requirements.txt`, `requirements-dev.txt`, `pytest.ini`, `.github/workflows/tests.yml`; modify `.gitignore`.

- [ ] Pin scikit-learn, NumPy, SciPy, joblib, threadpoolctl to the versions used to train; pytest in dev requirements.
- [ ] CI installs both files on Python 3.12 and runs `pytest -q`.
- [ ] Commit: `chore: add pinned requirements, pytest config and CI`.

### Task 2: Text normalization

**Files:** Create `ml/text.py`; Test `tests/test_text.py`.

**Produces:** `normalize_memory_text(text: str) -> str`.

- [ ] Write failing tests for dotted/dotless I, NFC composition and whitespace collapsing; run, see import failure.
- [ ] Implement with `unicodedata.normalize("NFC")`, a translate map for I/İ, `str.lower`, `split`/`join`.
- [ ] Run tests, see pass.

### Task 3: Data loading and validation

**Files:** Create `ml/data.py`; Test `tests/test_data.py`.

**Consumes:** `normalize_memory_text`. **Produces:** `LABELS`, `SPECIFIC_LABELS`, `DEFAULT_DATASET`, `load_records(path) -> list[dict]`, `validate_records(records) -> list[Issue]` (`Issue.memory_id`, `.problem`, `.blocking`), `encode(records) -> (texts, targets, groups)`, `with_other(targets) -> ndarray`.

- [ ] Failing tests: valid record passes; OTHER combined with another label, unknown label, duplicate id and missing field are blocking; out-of-range length is a warning; `encode` returns a 5-column matrix; `with_other` adds 1 for rows with no label; the shipped dataset has no blocking issue.
- [ ] Implement; run tests, see pass.

### Task 4: Training

**Files:** Create `ml/train.py`; Test `tests/test_train.py`.

**Consumes:** Task 3. **Produces:** `make_pipeline()`, `tune_thresholds(probabilities, targets) -> ndarray`, `decide(probabilities, thresholds) -> ndarray` over LABELS, `cross_validate(texts, targets, groups, repeats, folds, seed) -> dict`, `main(argv) -> int`; artifacts `ml/artifacts/v2/hatiranyeter_classifier.joblib`, `model_config.json`, `evaluation_results.json`.

- [ ] Failing tests: `decide` derives OTHER; `tune_thresholds` picks the separating threshold on toy data and survives an all-zero label; `main` on a schema-violating file returns 1 and writes nothing; `main` on a small valid file writes the three artifacts with format_version 2.
- [ ] Implement; run tests, see pass; run `python -m ml.train` on the dataset and record the CV result.
- [ ] Commit: `feat(ml): script-based training with per-label thresholds`.

### Task 5: Inference

**Files:** Modify `ml/inference.py`; Test `tests/test_inference.py`.

**Produces:** `load_model(path=DEFAULT_MODEL_PATH) -> MemoryModel`, `predict_memory(text, model) -> list[str]`, `predict_memory_details(text, model) -> {"labels", "scores", "needs_review"}`; `normalize_memory_text` re-exported.

- [ ] Failing tests: type and empty-text errors; v2 never returns an empty list; scores cover the five labels in [0, 1]; OTHER implies `needs_review`; the documented börek example contains FOOD; the baseline v1 bundle still loads and predicts.
- [ ] Implement; run tests, see pass.
- [ ] Commit: `feat(ml): inference returns scores and a review flag`.

### Task 6: Card guidelines

**Files:** Create `docs/card_guidelines.md`. Commit: `docs: conversation card guidelines`.

### Task 7: Label audit

**Files:** Create `ml/audit.py`, `docs/reviews/2026-12-08-label-audit.md`; Test `tests/test_audit.py`. Labels change only after the user approves each row. Commit: `feat(ml): label audit report`.

### Task 8: App housekeeping and README

**Files:** Modify `app/AGENTS.md`, `README.md`; create `backend/README.md`. Expo package changes (safe-area context, Expo Router) are listed as commands for the user's machine, because packages cannot be installed here. Commit per item.

### Task 9: Verification

- [ ] `pytest -q` passes; `python -m ml.train` reproduces the recorded numbers; every relative link in Markdown files resolves.

---

## Execution ledger (8 December 2026)

All tasks done; `pytest` 34 passed; `python -m ml.train` reproduces macro F1 0.694 ± 0.044; no broken relative links in Markdown.

- Ruling: the baseline bundle stays in `ml/artifacts/` and v2 goes to `ml/artifacts/v2/` — the uncommitted dataset pipeline (`scripts/dataset/`) verifies hashes against `ml/artifacts/model_config.json` — cost if wrong: one path change later.
- Ruling: `docs/labeling_guidelines_v1_1.md` keeps its name; only v1.0 moved to `docs/archive/` — the pipeline docs link the v1.1 name.
- Ruling: the label audit uses margin 0.10, not 0.25 — with ~160 training notes, scores stay within about 0.3–0.7 and 0.25 lists nothing — cost: more rows to review on larger data.
- Ruling: `backend/` is not created yet — an empty placeholder adds nothing before 12 December.
- Ruling: the Expo Router migration lives on branch `expo-router` — packages must be installed with `npx expo install` on a machine with network access; merging before that would break `main`.
- Open: the pinned versions in `requirements.txt` were verified on Python 3.13 here; CI on 3.12 confirms wheel availability on first push.
