# HatıranYeter — AI-Assisted Memory Support

**Samsung Innovation Campus | AI Capstone Project — Group 17**

**Individual project by Ece Nur Bayraktar**

HatıranYeter is a Turkish-language web project for family caregivers supporting people living with mild to moderate dementia. It will organize photos and notes into a caregiver-approved life story and turn familiar experiences into short, source-linked conversation cards. The [revised Concept Note and Implementation Plan](Hat%C4%B1ranYeter_Concept%20Note%20and%20Implementation%20Submission.pdf) records the MVP scope and schedule.

## Development status

### Completed classification work

- Audited the synthetic dataset, including label coverage, similar texts, profile sizes, approval status, and sensitivity flags.
- Prepared Turkish text with Unicode NFC, Turkish lowercasing, and whitespace normalization. Encoded the six category targets with `MultiLabelBinarizer`.
- Compared word 1–2 gram and character 3–5 gram TF-IDF with One-vs-Rest Logistic Regression and Linear SVM.
- Evaluated the selected classifier on an independent, profile-disjoint test set. Exported the fitted pipeline and encoder with a raw-text inference function.

### Planned web MVP

1. A caregiver creates a profile, uploads photos and memory notes, and records preferences and excluded topics.
2. The planned FastAPI backend coordinates storage, source links, fact review, and retrieval. Gemini proposes structured facts from available notes and captions for the caregiver to approve or revise.
3. When the caregiver requests a card, the retrieval-augmented generation (RAG) workflow retrieves eligible facts for that profile. It checks approval, sensitivity, and excluded topics before sending excerpts to Gemini.
4. Gemini drafts a short Turkish question grounded in those excerpts. The caregiver reviews the card and can open its source photo or note. The evaluation will compare generated cards with fixed templates using the same approved material.

The [Expo welcome screen](mobile/) is an earlier mobile prototype. The target for the MVP is a Turkish web demo by **28 December 2026**.

## Dataset and labeling

The [combined synthetic dataset](data/synthetic/synthetic_memories_combined_200.json) contains fictional Turkish memory notes. The [dataset schema](data/hatiranyeter_dataset_schema.json) documents the fields and gives an example record. The [v1.1 labeling guide](docs/labeling_guidelines_v1_1.md) defines the six categories and their annotation rules.

A memory may have multiple labels. Assign `OTHER` on its own when none of the five specific categories applies. Dataset summaries are calculated from the loaded file in the notebook. Synthetic approval flags indicate eligibility for development. Future use of real memories requires appropriate authorization, and the project is intended for supportive conversation.

## Reproduce the classification experiment

Open the [ML baseline notebook](notebooks/HatiranYeter_Initial_ML_Baseline.ipynb) in Colab or local Jupyter. For standalone Colab, select the CPU runtime described in the notebook and upload the combined dataset when prompted. The export section also shows how to use the project's inference module in Colab.

The notebook fixes a 60/20/20 train, validation, and test split with seed 42. All records from a profile stay together. Memory text is the only model input. Profile and source identifiers support grouping and auditing. Each TF-IDF vectorizer fits on the training text. Models are compared on validation macro F1, with micro F1 as the tie-breaker. The independent test is then evaluated for the selected model.

### Recorded results

Character 3–5 gram TF-IDF with One-vs-Rest Logistic Regression led the validation comparison.

| Split | Macro F1 | Micro F1 | Hamming loss | Exact label-set accuracy |
| --- | ---: | ---: | ---: | ---: |
| Validation | 0.590 | 0.638 | 0.142 | 0.325 |
| Independent test | 0.373 | 0.482 | 0.179 | 0.150 |

The selected model returned no label for 22 of the 40 synthetic test memories. These scores describe an exploratory baseline on that snapshot. See the [evaluation results](ml/artifacts/evaluation_results.json) for the four validation configurations and test metrics by label. The notebook contains the confusion matrices and reviewed errors.

## Use the exported classifier

The [Joblib bundle](ml/artifacts/hatiranyeter_baseline.joblib) contains the fitted TF-IDF classifier pipeline and label encoder. From the repository root, use the Python and dependency versions in the [model configuration](ml/artifacts/model_config.json). The saved outputs and bundle came from local Python 3.11.9 with scikit-learn 1.9.0. The notebook also documents a pinned Colab environment with a different scikit-learn version.

```python
from ml.inference import load_model, predict_memory

model = load_model()
print(predict_memory("Annemle her pazar birlikte börek yapardık.", model))
# ['FAMILY', 'FOOD']
```

The inference function normalizes raw Turkish text before prediction. An empty list indicates abstention and can be routed to caregiver review. When the classifier predicts `OTHER` alongside specific labels, the function retains the specific labels. Load Joblib files only from trusted sources.

## Project timeline

| Period | Delivery |
| --- | --- |
| 6–9 December 2026 | Validate synthetic records, prepare the notebook, and evaluate classification baselines |
| 10–13 December 2026 | Build API endpoints for profiles, sources, fact approval, and retrieval |
| 14–17 December 2026 | Integrate Gemini for fact suggestions and source-linked cards, and implement fixed templates |
| 18–23 December 2026 | Build the Turkish web interface for uploads, fact review, and card previews |
| 24–28 December 2026 | Integrate the web demo and verify card generation from approved material |
| 29 December 2026–4 January 2027 | Run scenario and usability tests, address findings, and prepare the final presentation |
