# HatıranYeter — AI-Assisted Memory Support

**Samsung Innovation Campus | AI Capstone Project — Group 17**

**Individual project by Ece Nur Bayraktar**

HatıranYeter is a Turkish-language web and iOS application for family caregivers supporting people living with mild to moderate dementia. Caregivers add memories and photos; the application suggests a category for each memory and turns approved memories into short, source-linked conversation cards. Cards share a familiar memory instead of testing it (see the [card guidelines](docs/card_guidelines.md)). The project makes no diagnostic or treatment claim. The [Concept Note and Implementation Plan](docs/submissions/concept_note_and_implementation_plan.pdf) records the original scope and schedule.

## How it works

1. A caregiver creates a profile with interests, a preferred form of address and topics to avoid, then adds memory notes and photos.
2. The project's own Turkish classifier suggests categories (FAMILY, CAREER, HOBBY, TRAVEL, FOOD, OTHER). The caregiver confirms or corrects them; uncertain suggestions are flagged for review.
3. When the caregiver asks for a card, the backend retrieves eligible memories from that profile only: approved, not sensitive and outside excluded topics, filtered by the requested category.
4. Gemini drafts a card from those memories. Automatic checks reject recall questions and details missing from the sources; a fixed template is used when a draft is rejected or Gemini is unavailable. The caregiver sees the card next to its source memories.

## Repository layout

| Path | Contents |
| --- | --- |
| `app/` | Expo (React Native) application, one codebase for web and iOS |
| `ml/` | Text normalization, dataset validation, training, inference and label audit |
| `ml/artifacts/v2/` | Current classifier, its configuration and cross-validation results |
| `ml/artifacts/` | Baseline v1 classifier from the notebook |
| `data/` | Dataset schema and the synthetic Turkish memory dataset |
| `docs/` | Labeling guide, card guidelines, plans, reviews and submissions |
| `notebooks/` | Baseline v1 experiment |
| `tests/` | pytest suite (run in CI on Python 3.12) |

The FastAPI backend (`backend/`) is planned for 12–14 December 2026.

## Set up

Use Python 3.11 or newer from the repository root.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; on macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Dataset and labeling

The [combined synthetic dataset](data/synthetic/synthetic_memories_combined_200.json) contains 200 fictional Turkish memory notes from 117 profiles. The [dataset schema](data/hatiranyeter_dataset_schema.json) documents the fields. The [v1.1 labeling guide](docs/labeling_guidelines_v1_1.md) defines the six categories: a memory may have several labels, and `OTHER` stands alone when none of the five specific categories applies. Approval flags in synthetic data mark eligibility for development only; real memories would require authorization.

The [label audit](docs/reviews/2026-12-08-label-audit.md) found no annotation errors to correct. Run it again with `python -m ml.audit`.

## Classifier

`python -m ml.train` validates the dataset, evaluates the model and writes the bundle to `ml/artifacts/v2/`.

- **Model:** character 3–5 gram TF-IDF with one-vs-rest Logistic Regression over the five specific labels.
- **Decision rule:** each label has its own threshold, tuned on out-of-fold predictions; `OTHER` is returned when no label passes, so a prediction is never empty.
- **Evaluation:** 5 × 5 profile-grouped cross-validation. Inside each fold, thresholds are tuned on the training part only.

| Label | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| FAMILY | 0.781 | 0.830 | 0.797 |
| CAREER | 0.783 | 0.758 | 0.753 |
| HOBBY | 0.628 | 0.613 | 0.591 |
| TRAVEL | 0.774 | 0.782 | 0.765 |
| FOOD | 0.732 | 0.747 | 0.725 |
| OTHER | 0.472 | 0.683 | 0.536 |

Macro F1 is **0.694 ± 0.044** and micro F1 **0.713 ± 0.029** across 25 evaluations ([full results](ml/artifacts/v2/evaluation_results.json)). The baseline v1 notebook used one fixed 60/20/20 split at the default threshold; its 40-memory test scored macro F1 0.373 and left 22 memories without a label ([baseline results](ml/artifacts/evaluation_results.json)). Results describe synthetic data and do not establish performance on real caregiver notes.

```python
from ml.inference import load_model, predict_memory_details

model = load_model()
print(predict_memory_details("Annemle her pazar birlikte börek yapardık.", model))
# {'labels': ['FAMILY', 'FOOD'],
#  'scores': {'FAMILY': 0.7322, 'CAREER': 0.255, 'HOBBY': 0.417, 'TRAVEL': 0.2959, 'FOOD': 0.6353},
#  'needs_review': False}
```

`needs_review` is true when no specific label passes or a score is within 0.05 of its threshold; the app asks the caregiver to check such suggestions. `predict_memory` returns only the labels. `load_model` also loads the baseline bundle. Load Joblib files only from trusted sources.

## Project timeline

| Period | Delivery |
| --- | --- |
| 9 December 2026 | Repository cleanup, classifier v2, card guidelines, label audit |
| 10–11 December 2026 | Dataset expansion toward 2,000+ memories, demo profiles and evaluation scenarios |
| 12–14 December 2026 | FastAPI backend: profiles, sources, classification, eligibility filters |
| 15–18 December 2026 | Gemini cards, automatic checks, fixed templates, retraining on the expanded dataset |
| 19–24 December 2026 | Expo interface for web and iOS |
| 25–28 December 2026 | Integration, end-to-end demo and buffer |
| 29 December 2026–4 January 2027 | Scenario and usability tests, final presentation |
