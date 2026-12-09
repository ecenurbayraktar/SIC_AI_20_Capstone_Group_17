# HatıranYeter — Memory Category Labeling Guidelines

**Version:** 1.1  
**Date:** 2026-11-18 (one-off leisure rule added 2026-12-09)  
**Task:** Turkish memory notes for multi-label classification  
**Allowed labels:** `FAMILY`, `CAREER`, `HOBBY`, `TRAVEL`, `FOOD`, `OTHER`

## 1. Purpose

This guide defines annotation rules for synthetic Turkish memory notes. The [combined synthetic dataset](../data/synthetic/synthetic_memories_combined_200.json) uses **multi-label classification**. A note may receive more than one label when multiple themes are clearly and substantially present.

Labels indicate the themes explicitly supported by the memory text, not a person's diagnosis, identity, or emotional state.

## 2. Labels

| Label | Assign when the memory meaningfully describes... |
|---|---|
| `FAMILY` | Family members, relationships, shared family experiences or family gatherings |
| `CAREER` | Work, profession, coworkers, job accomplishments or work-related training |
| `HOBBY` | Leisure interests, arts, music, sports, crafts, reading, gardening or recurring voluntary activities, including a one-off leisure activity the person actively does (see §4) |
| `TRAVEL` | Journeys, vacations, exploring destinations or visiting places as an experience |
| `FOOD` | Cooking, recipes, tastes, preparing or sharing a particular food or meal |
| `OTHER` | No clear evidence for any of the above five topics |

## 3. Annotation steps

1. Read the whole memory; use only the information written in the note.
2. Select each applicable thematic label that represents a **substantial part** of the memory.
3. Do not label based only on place names, a passing reference to a relative, or a generic mention of eating.
4. Use `OTHER` **only as a standalone label**, when none of the five specific labels applies.
5. Every record must have at least one label, with no duplicate labels.
6. Record borderline cases in a separate review log rather than adding undeclared fields to training records.

## 4. Mixed-theme rules and examples

| Note | Labels | Reason |
|---|---|---|
| “Kızımla birlikte anneannemin tarifine göre çörek yapardık.” | `FAMILY`, `FOOD` | Family relationship and cooking are both substantial |
| “Eşimle Bursa'yı gezip tarihi çarşıyı dolaştık.” | `FAMILY`, `TRAVEL` | Shared family experience and a trip |
| “Mesai arkadaşlarımla iş çıkışı satranç oynardık.” | `CAREER`, `HOBBY` *only if work relationship is itself central*; otherwise `HOBBY` | Keywords alone do not determine labels |
| “Otelde kahvaltı ettikten sonra müzeyi gezdik.” | `TRAVEL` | Breakfast is incidental |
| “Her akşam kitap okurdum.” | `HOBBY` | Reading is the focus |
| “Yağmurun cama vuruşunu sessizce dinledim.” | `OTHER` | No supported specific category |
| “Bir pazar günü kızımla kağıttan uçurtma yapıp parkta uçurduk.” | `FAMILY`, `HOBBY` | A one-off leisure activity the person actively does counts as `HOBBY` |
| “Bir kez arkadaşımla açık hava konserine gittik.” | `OTHER` | A one-off visit as an audience member, with no stated interest |

**One-off leisure activities.** A leisure activity that happens only once still supports `HOBBY` when the person actively does or makes something, such as building a kite, painting, a craft project or playing a match. A single visit as an audience member, such as one concert, one cinema night or one match watched, supports `OTHER` unless the note states an interest in the activity or describes it as recurring. Other substantial themes in the note, such as `FAMILY` or `TRAVEL`, are labeled as usual.

A **multi-label note is not an error**. Keep its full set of justified labels for training and evaluation.

## 5. Dataset format

The [dataset schema](../data/hatiranyeter_dataset_schema.json) documents the fields used in each record.

```json
{
  "memories": [
    {
      "memory_id": "M051",
      "profile_id": "P001",
      "memory_text": "Okulun bahar şenliğinde öğrencilerimle hazırladığımız küçük tiyatro gösterisini izleyen aileler uzun süre alkışlamıştı.",
      "labels": ["CAREER", "HOBBY"],
      "approval_status": "approved",
      "sensitive": false,
      "source_id": "synthetic_051",
      "is_synthetic": true
    }
  ]
}
```

`approval_status: "approved"` here indicates **synthetic project data explicitly cleared for development**, not permission from real people. Real-world memories must be separately consented to and approved before appearing in caregiver or patient interfaces.

## 6. Quality assurance

- Unique `memory_id` and `source_id` across all batches
- Stable `profile_id` across related memories. Keep each profile within one training, validation, or test set.
- No exact duplicate notes or near-duplicates that leak between splits
- Valid JSON and only allowed label values
- `OTHER` never co-occurs with another label
- 8–45 words per note for the initial synthetic dataset
- Inspect rare labels, ambiguous examples, and model errors manually

## 7. Evaluation and modeling

Encode the multi-label targets with `MultiLabelBinarizer` in the schema's label order. The baseline notebook compares One-vs-Rest Logistic Regression and Linear SVM using TF-IDF fitted on training text. Choose the model using the profile-disjoint validation set and reserve the independent test set for final evaluation.

Report macro F1, micro F1, per-label precision and recall, and per-label confusion matrices. Calculate dataset and split counts from the files used in each experiment. The [baseline notebook](../notebooks/HatiranYeter_Initial_ML_Baseline.ipynb) documents the audit and the [evaluation report](../ml/artifacts/evaluation_results.json) records the synthetic snapshot's results.

## 8. Privacy and safety

This synthetic dataset contains fictional memories. For real-world use, exclude sensitive or unapproved details from generated conversation cards; trace displayed content to an approved source. The project is for supportive reminiscence and makes **no clinical diagnosis or treatment claim**.
