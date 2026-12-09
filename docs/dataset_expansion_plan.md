# HatıranYeter synthetic dataset expansion plan

## Scope and targets

Build a second dataset for Turkish multi-label memory classification. Use fictional profiles and events throughout. Keep the original [200-memory dataset](../data/synthetic/synthetic_memories_combined_200.json), baseline notebook, and model artifacts available for comparison.

Use the existing [schema](../data/hatiranyeter_dataset_schema.json) and [v1.1 labeling guide](labeling_guidelines_v1_1.md). Reuse original records after reviewing borderline annotations. Record any exclusions and approved corrections in the new dataset's manifest. Keep the original records as the historical reference.

| Planned partition | Total memories | Total profiles | Eligible original memories | New memories | New profiles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Training | 1,400 | ~280 | 120 | ~1,280 | ~209 |
| Validation | 300 | ~70 | 40 | ~260 | ~47 |
| Independent test | 300 | ~50 | 0 | ~300 | ~50 |
| **Total** | **~2,000** | **~400** | **up to 160** | **~1,840** | **~306** |

The original test has 40 memories from 23 profiles. Keep it in the historical dataset and keep those profiles and any related records out of the new partitions. The [baseline configuration](../ml/artifacts/model_config.json) records the historical split fingerprint. The new independent test will use fresh profiles. Recalculate the new-memory targets if review excludes any of the 160 original training or validation records. Adjust partition sizes to keep complete profiles together.

### Label coverage

| Label | Approximate occurrences in the expanded set |
| --- | ---: |
| FAMILY | 500 |
| CAREER | 450 |
| HOBBY | 450 |
| FOOD | 450 |
| TRAVEL | 450 |
| OTHER | 300 |

An illustrative mix is 1,450 single-label, 500 two-label, and 50 three-label memories. That is 550 multi-label memories (27.5%) and 2,600 label assignments. Aim for roughly 25–35% multi-label overall. Assign every theme supported by the memory, and use `OTHER` alone when none of the five specific themes applies. Send uncertain records for review. Use coverage gaps to guide the choice of new scenarios while keeping labels grounded in the text.

## Profile and scenario design

Give each profile a fictional life-stage timeline, a broad setting, and a small set of relationships, occupations, and interests. Create several distinct events across the person's life. Check that dates, relationships, and occupation changes fit the timeline. Vary the number of memories per profile and keep the person's notes together. Use broad places and family roles. Avoid full names, addresses, contact details, and biographical details copied from real people.

| Scenario area | Coverage to include |
| --- | --- |
| Childhood and school | Playground and neighborhood memories, school trips, classroom mishaps, student projects, and teachers' work. Make the narrator's role clear when it affects `CAREER`. |
| Family traditions | Household rituals, visits, family milestones, shared chores, and changing relationships across generations. Vary who participates and which details carry the story. |
| Work and retirement | Trades, agriculture, teaching, healthcare, transport, service, office work, self-employment, and modern or digital work. Include apprenticeships, routine shifts, career changes, and activities after retirement. |
| Hobbies and interests | Music, crafts, sports, reading, repair, games, gardening, photography, and recurring voluntary activities. Vary formal and informal participation. |
| Cooking and food | Preparation, tasting, recipes, seasonal foods, and meals. Include everyday snacks and cooking mishaps alongside regional dishes and celebrations. |
| Holidays and travel | Short local outings, long trips, school excursions, visits, journeys and their delays, and the experience of a destination. |
| Everyday and cultural events | Neighborhood incidents, seasonal changes, household surprises, community performances, festivals, and local events. Include varied `OTHER` situations such as sensory memories, minor mishaps, or an unexpected interaction. |
| Rural and urban life across generations | Apply both settings across categories. Vary transportation, housing, work, technology, forms of address, and eras without assigning a profession or style based solely on a person's setting or generation. |

Use scenario briefs with a goal, people or setting, and a memorable turn of events. Draft each note in natural Turkish with its own wording. Vary action, perspective, and chronology across events, including within one profile. Shuffle records independently of their labels before assigning IDs so neither ID suffixes nor row positions follow a category cycle.

## Turkish language and style

- Use short notes, polished single sentences, two-to-four-sentence anecdotes, and brief quoted dialogue. Include both first-person recollections and concise caregiver-written summaries when their meaning is clear.
- As a starting mix within the guide's 8–45-word range, aim for about 25% at 8–13 words, 40% at 14–24, 25% at 25–35, and 10% at 36–45. Spread each length band and style across labels and batches. Check the distributions by label and source after every batch.
- Vary openings and sentence rhythm. Use everyday Turkish expressions, occasional local vocabulary, and both direct and implicit references to a theme. Avoid repeated location-first openings and identical narrative beats.
- Use a small share of controlled informal spellings, initially 5–8%, with one mild variation per note where possible. Examples include an omitted apostrophe, a spacing error, or a plausible keyboard typo. Keep Turkish characters throughout the corpus. Write a different event when testing a spelling variation across partitions.

### Hard negatives and similar scenarios

| Shared cue | Scenarios to contrast |
| --- | --- |
| A city or a station name | A journey or visit central to the memory supports `TRAVEL`. A neighbor's small act at a station can be `OTHER` when the station is background. |
| The word *iş* or a familiar craft | A work responsibility supports `CAREER`, including when implied by a customer or shift handover. Doing the same craft for pleasure supports `HOBBY`. The idiom *bir iş başarmak* can occur in an everyday `OTHER` memory. |
| A relative and a dish | A relative mentioned in passing in a recipe note can leave `FOOD` as the sole label. A shared activity that highlights the relationship and the food can support `FAMILY` and `FOOD`. |
| A school or a trip for work | Teaching duties can support `CAREER` while a student's excursion can support `TRAVEL`. Use both `CAREER` and `TRAVEL` when the professional event and the journey or destination are both substantial. |
| Cinema or food in a hobby story | Active interest or a recurring leisure activity can support `HOBBY`. A one-off visit as an audience member, such as a single cinema night, is `OTHER` unless an interest is stated, while a one-off activity the person actively does is `HOBBY` (see the [labeling guide](labeling_guidelines_v1_1.md#4-mixed-theme-rules-and-examples)). Include `FOOD` only when preparation, a dish, or a meal is a substantial theme. |

Use different events for contrast pairs. Cover rare combinations such as `CAREER` + `TRAVEL` and `HOBBY` + `FOOD` where both themes arise naturally. Place closely related scenario variants in the same partition or rewrite them as distinct events.

## Annotation, review and leakage control

1. Assign scenario families and whole profiles to planned partitions before drafting. Reserve a separate set of scenarios and writing patterns for the independent test. Share the label guide across partitions and avoid shared story skeletons or near-duplicate paraphrases.
2. Draft from scenarios and profile facts. Record generation provenance, including the scenario family, batch, method, seed where applicable, and source relationship, in a separate manifest. Use `is_synthetic: true` for every new record. For the classification corpus, use synthetic records cleared for development with `approval_status: "approved"` and `sensitive: false`.
3. Label in a separate pass using the meaning of the finished note. Review uncertain labels against v1.1, with special attention to incidental references and `OTHER`. Record disagreements and their resolution. Check `M079` and `M105` during legacy review where relevant to reuse.
4. Check field types and IDs, label sets, profile consistency, natural Turkish, and topic coverage. Screen for exact matches after normalization and review near-duplicate candidates using character n-gram similarity and the underlying event summaries. Review paraphrases even when lexical overlap is low. Log rejections before accepting a batch.
5. Check the accepted batch for label, style, length, scenario and source patterns, then compare it with earlier batches. Keep the released test set fixed with recorded dataset hashes and split assignments for later evaluation.

## Pilot design

Plan the 100-record pilot across roughly 17 new profiles, with varied topics and a mix close to 72 single-label, 25 two-label, and 3 three-label memories. Include every label and several hard contrasts. Review all 100 records for scope, Turkish fluency, labels, feature coverage, profile consistency, and similarity. Present representative notes from every category and seek approval before full generation. Reserve the new independent test for a separate production pass after the process is established.
