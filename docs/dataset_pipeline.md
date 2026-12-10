# Synthetic dataset workflow

Run the tools from the repository root with Python in the project's ML environment. The workflow uses local JSON drafts and scikit-learn for a lexical similarity audit. See the [expansion plan](dataset_expansion_plan.md) and [annotation rules](labeling_guidelines_v1_1.md).

## Prepare profiles and draft notes

```powershell
python -X utf8 -m scripts.dataset history
python -X utf8 -m scripts.dataset profiles --count 17 --namespace pilot_a --split train --scenario-family pilot_daily_events --scenario-family pilot_work_and_leisure --seed 42 --out data/synthetic/work/pilot_profiles.json
```

The history command verifies the original dataset and profile assignment hashes against the baseline configuration. Create distinct profile namespaces and scenario families for the planned partitions. Scenario families identify related writing briefs or story skeletons, such as particular sets of incidents. Broad themes such as travel and cooking can appear in every partition.

The profile file gives fictional writing prompts. The author reviews the profile timeline and writes each memory in Turkish. Use the same profile ID for all distinct memories about that person. Supply a stable draft ID and a unique event ID for each note before ingestion. The format below uses placeholders for the authored text and label.

```json
{
  "drafts": [
    {
      "draft_id": "draft_001",
      "profile_id": "v2_pilot_a_p0001",
      "scenario_id": "pilot_event_001",
      "memory_text": "<original Turkish memory, 8 to 45 words>",
      "labels": ["<supported label>"]
    }
  ]
}
```

Author and review the notes locally. Keep real person details and sensitive information out of the drafts. The automatic checks can flag common identifier patterns. Reviewers still need to check personal details, profile consistency, label meaning, and natural Turkish.

## Ingest and review a batch

```powershell
python -X utf8 -m scripts.dataset ingest data/synthetic/work/pilot_drafts.json --profiles data/synthetic/work/pilot_profiles.json --batch-id pilot_a --seed 42 --method "Authored and reviewed synthetic drafts" --out-dir data/synthetic/work/pilot_batch
python -X utf8 -m scripts.dataset validate data/synthetic/work/pilot_batch/memories.json
python -X utf8 -m scripts.dataset report data/synthetic/work/pilot_batch/memories.json
```

Ingestion shuffles a stable draft order using the seed, then assigns memory and source IDs. It compares the drafts against the original dataset and checks schema fields, IDs, word length, labels, and synthetic metadata. It writes schema-only memories and a manifest with the input hashes, profile assignments, event and scenario-family IDs, generation method, seed, and quality report.

Exact matches block acceptance. Character 3–5 gram TF-IDF and cosine similarity flag pairs for review at 0.50 by default. Review the underlying events and paraphrases as well as the lexical results. Use `--against` with `validate` or `report` to compare to additional datasets. Both commands emit JSON. `validate` returns an error status for invalid or empty data and outstanding similarity reviews. `report` can be used to examine the findings and distributions.

If a flagged pair describes distinct events, record the decision with `--reviews` and rerun with the same inputs and seed. Copy both memory IDs and normalized text hashes from the audit. A changed note goes back to review.

```json
{
  "distinct_events": [
    {
      "memory_ids": ["v2_pilot_a_m0001", "M082"],
      "text_sha256": {
        "v2_pilot_a_m0001": "<normalized text SHA-256 from the audit>",
        "M082": "<normalized text SHA-256 from the audit>"
      },
      "reason": "<concrete evidence that these notes describe different events>"
    }
  ]
}
```

Remove a confirmed duplicate from the candidate drafts and log the rejected draft ID and reason using `--rejections` with the shape `{"rejected_drafts": [{"draft_id": "draft_009", "reason": "Repeated event"}]}`. Store validation results from rejected attempts with the other batch records. Accepted batches keep the supplied rejection reasons and review decisions in their manifests.

## Revise accepted notes

A reviewed revision can change the wording of accepted notes without changing their labels, profiles, events or split. Record each change in a revision log, with the draft ID, the exact original text and the new text, then apply the log to each drafts file and ingest the batch again with its original seed and method:

```powershell
python -X utf8 -m scripts.dataset revise data/synthetic/work/b02_drafts.json --revisions data/synthetic/work/revisions/r1_spelling_and_length.json --out data/synthetic/work/r1/b02_drafts.json
python -X utf8 -m scripts.dataset ingest data/synthetic/work/r1/b02_drafts.json --profiles data/synthetic/work/b02_profiles.json --batch-id b02 --seed 432 --method "<method from the batch manifest>" --out-dir data/synthetic/work/r1/batch_02
```

The command stops if a logged original no longer matches the draft, and it keeps the source file's line endings. Because the draft order and seed are unchanged, the memory and source IDs stay the same. Merge and split the revised batches as below and confirm that the files of untouched splits keep their hashes. Do not revise the frozen test split without the project owner's approval.

## Merge and freeze a release

Run these commands after pilot approval and batch review. Supply each accepted batch directory with a separate `--batch`. The example assumes three accepted batches covering all partitions.

```powershell
python -X utf8 -m scripts.dataset merge --batch data/synthetic/work/train_batch --batch data/synthetic/work/validation_batch --batch data/synthetic/work/test_batch --include-legacy --out-dir data/synthetic/v2
python -X utf8 -m scripts.dataset split data/synthetic/v2 --out-dir data/synthetic/v2_splits
```

The release contains `synthetic_memories_combined_2000.json` and `manifest.json`. The filename denotes the target release size. Actual counts come from the manifest. `--include-legacy` keeps the historical training and validation assignments. Historical test profiles and their 40 memories stay in the original dataset, which also serves as a comparison reference. Use `--legacy-exclusions` with `{"excluded_records": [{"memory_id": "M105", "reason": "<review decision>"}]}` to document exclusions after review.

The split command checks the release hash, profile membership, event IDs, and scenario-family isolation. It requires a populated training, validation, and test set. It writes three schema-only files and a manifest with their hashes, profile assignments, and label distributions. Use independently drafted scenarios and fresh profiles for test, and freeze the files before model development.

Each command that creates a file or bundle uses a new output path. A release or split bundle is staged before publication. Keep the drafts, profile lists, review logs, and manifests with the release for reproducibility. To rerun an experiment, use a new output path and compare the recorded hashes.

## Verify the tools

Install the development dependencies from `requirements-dev.txt`, then run the suite the same way CI does:

```powershell
python -X utf8 -m pytest tests/test_dataset_pipeline.py -v
```

Run `python -m pytest` without a path to include the rest of the repository's tests.

The tests use temporary fixture datasets and the read-only original dataset to check reproducibility, schema and label errors, similarity reviews, historical exclusions, and split isolation.
