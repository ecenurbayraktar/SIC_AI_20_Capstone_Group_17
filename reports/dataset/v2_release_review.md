# HatıranYeter v2 release: 2,000 memories and frozen splits

The v2 release combines the approved pilot, production batches b01–b10, validation batches v01–v02, independent test batches t01–t03 and the eligible legacy records into **2,000 Turkish memories from 403 profiles**. The splits are frozen at **1,400 train / 300 validation / 300 test**, and no profile appears in more than one split.

| Artifact | Purpose |
| --- | --- |
| [Release dataset](../../data/synthetic/v2/synthetic_memories_combined_2000.json) | All 2,000 approved records |
| [Release manifest](../../data/synthetic/v2/manifest.json) | Batch hashes, provenance, quality audit and distribution |
| [Train](../../data/synthetic/v2_splits/train.json) / [validation](../../data/synthetic/v2_splits/validation.json) / [test](../../data/synthetic/v2_splits/test.json) | Frozen, profile-disjoint splits |
| [Split manifest](../../data/synthetic/v2_splits/manifest.json) | Per-memory split assignment and per-split distribution |
| `data/synthetic/work/batch_*` | Per-batch records, manifests and authoring sources |

## How it was built

Each batch followed the pipeline in `scripts/dataset`: fictional profile briefs and Turkish drafts were written per batch, ingested with an exact-duplicate check and the TF-IDF (char_wb 3–5) similarity audit at 0.50, and validated against every other batch with `validate --against`. All 17 new batches passed with zero issues and zero unresolved candidates. During authoring every draft was also screened against all earlier batches at a stricter 0.40–0.45 threshold, and the flagged notes were rewritten before ingest.

No bulk manual labeling was done. Labels were assigned while each note was written and then reviewed separately against labeling guide v1.1, including the new HOBBY rule (a one-off activity the person actively does is HOBBY; a single visit as an audience member with no stated interest is OTHER). Batch manifests record the method as AI-authored fictional profile briefs and notes with a separate annotation and fluency review. No paid API was used.

| Batch group | Split | Memories | Profiles | Seeds |
| --- | --- | ---: | ---: | --- |
| Legacy (retained) | train / validation | 120 / 40 | — | — |
| Pilot + b01 | train | 220 | — | — |
| b02–b10 | train | 1,060 | 177 | 432–440 |
| v01–v02 | validation | 260 | 44 | 501–502 |
| t01–t03 | test | 300 | 51 | 601–603 |

The 23 legacy profiles reserved for the old test split are excluded, as required by the historical source rule. The new test set is built only from new profiles and new scenario families (`t01_*`, `t02_*`, `t03_*`), so it never shares a profile or family with train or validation.

## Distribution

| Label | Train | Validation | Test | Total | Plan |
| --- | ---: | ---: | ---: | ---: | ---: |
| FAMILY | 359 | 87 | 76 | 522 | 500 |
| CAREER | 317 | 70 | 71 | 458 | 450 |
| HOBBY | 304 | 72 | 67 | 443 | 450 |
| FOOD | 303 | 66 | 65 | 434 | 450 |
| TRAVEL | 290 | 62 | 75 | 427 | 450 |
| OTHER | 208 | 45 | 48 | 301 | 300 |

| Labels per memory | Train | Validation | Test | Total |
| --- | ---: | ---: | ---: | ---: |
| 1 | 1,033 | 202 | 199 | 1,434 |
| 2 | 353 | 94 | 100 | 547 |
| 3 | 14 | 4 | 1 | 19 |
| Multi-label share | 26.2% | 32.7% | 33.7% | 28.3% |

OTHER is always the only label. The most common pairs are FAMILY + FOOD (128), HOBBY + TRAVEL (110), FAMILY + TRAVEL (91) and CAREER + TRAVEL (77). CAREER + HOBBY is rare (11).

| Words per memory | Train | Validation | Test | Total | Share | Plan |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 8–13 | 391 | 46 | 64 | 501 | 25.1% | 25% |
| 14–24 | 530 | 140 | 121 | 791 | 39.6% | 40% |
| 25–35 | 350 | 85 | 97 | 532 | 26.6% | 25% |
| 36–45 | 129 | 29 | 18 | 176 | 8.8% | 10% |

Notes range from 8 to 45 words. These counts include revision r1 (below); before it, the release had 378 notes at 25–35 words (18.9%) and 946 at 14–24 (47.3%).

## Known limitations

- **Informal spelling in test is still low.** Revision r1 brought train and validation to about 6–7% informal spelling, but the frozen test split keeps its original few examples (in t01 only), so test scores say little about robustness to typos.
- **Single authoring voice.** The new batches share one author, so phrasing patterns may be more uniform than real user notes. The test set used different writing patterns (caregiver notes, recorded speech, diary style), but the gap between test and real data may still be larger than the scores suggest.
- **Labels are not human-verified.** A human spot check of a random sample per split, especially on the HOBBY / OTHER boundary and on implicit FAMILY mentions, is recommended before final evaluation.
- Two test drafts initially repeated train scenarios (a wedding veil blown away, a lamp failing during a shadow play). The similarity screen caught both and they were rewritten. Smaller motif overlaps below the threshold may remain.

## Revision r1: informal spelling and note length (10 Dec 2026)

The first release left two gaps against the expansion plan: informal spellings in about 1% of notes (plan 5–8%) and too few 25–35 word notes (18.9%, plan 25%). Revision r1 closes both by rewording existing train and validation notes. It adds no records and changes no labels, profiles, events, IDs or split assignments. **The test split is untouched: `test.json` is byte-identical to the frozen file and keeps its hash.**

| Change | Notes | Split | What changed |
| --- | ---: | --- | --- |
| Lengthen | 154 | train (14 per batch, pilot + b01–b10) | A 19–24 word note gets one or two closing sentences that continue the same event and stay within its labels, bringing it to 25–35 words. |
| Informal spelling | 95 | train 75, validation 20 | One mild variation per note: 41 keyboard typos (*kontrol edp*), 25 dropped apostrophes (*Ankaraya*), 13 spacing errors (*birşey*, *ikimizde*), 11 colloquial forms (*bi*, *izliyom*) and 5 dropped circumflexes or common misspellings (*hala*, *saklanbaç*). Turkish characters are kept. |

Together with about 20 earlier intentional variations, roughly 115 of the 1,700 train and validation notes (about 6.8%) and 6% of the full release now carry informal spelling. Train moves from 14% to 25% at 25–35 words; validation was already at 28% and only received spelling changes.

Every change is in [the revision log](../../data/synthetic/work/revisions/r1_spelling_and_length.json) with its original and new text. The `revise` command applied the log to the drafts files, and the 13 affected batches were ingested again with their original seeds and methods, then merged and split as before. The release and split audits at 0.50 found no duplicates or candidates. A stricter screen of the 249 changed notes at 0.42 found one same-batch pair (0.44, two different events with a mother-in-law and dumplings) and one train/validation motif overlap added during lengthening, which was rewritten before release. Label counts per split are unchanged.

Batch manifests now record draft and profile hashes for the committed bytes. The earlier hashes were computed on CRLF copies of some LF files.

## Reproduce

```powershell
python -X utf8 -m scripts.dataset merge --batch data/synthetic/work/pilot_batch --batch data/synthetic/work/batch_01 ... --batch data/synthetic/work/batch_t03 --include-legacy --out-dir data/synthetic/v2
python -X utf8 -m scripts.dataset split data/synthetic/v2 --out-dir data/synthetic/v2_splits
```
