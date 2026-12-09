# HatıranYeter v2 production batch 01

The first production batch contains **120 new Turkish memories across 20 fictional profiles**, with six memories per profile. The profiles are assigned to the development training pool. The [approved pilot](pilot_01_review.md) remains a separate batch.

| Batch artifact | Purpose |
| --- | --- |
| [Profile briefs](../../data/synthetic/work/b01_profiles.json) | Fictional roles, periods and household relationships |
| [Authored drafts](../../data/synthetic/work/b01_drafts.json) | Original Turkish drafts with reviewed category labels |
| [Batch dataset](../../data/synthetic/work/batch_01/memories.json) | Schema-only synthetic memory records |
| [Batch manifest](../../data/synthetic/work/batch_01/manifest.json) | Source hashes, drafting method, seed, provenance and validation results |

## Coverage

The notes span school and family life, craft and service work, accessibility testing and logistics, short outings, cooking, and everyday incidents. Professional responsibilities, travel, and recurring leisure activities appear as both direct and implicit themes. The batch includes quoted speech, a small number of intentional informal spellings, and short and extended notes.

| Label | Occurrences |
| --- | ---: |
| FAMILY | 30 |
| CAREER | 27 |
| HOBBY | 29 |
| TRAVEL | 28 |
| FOOD | 25 |
| OTHER | 19 |

There are **85 single-label**, **32 two-label**, and **3 three-label** memories. The multi-label share is **29.2%**. FAMILY + CAREER appears in two records and CAREER + TRAVEL in four. Every OTHER record has that label alone.

| Words per memory | Memories |
| --- | ---: |
| 8-13 | 23 |
| 14-24 | 59 |
| 25-35 | 26 |
| 36-45 | 12 |

Notes range from 10 to 39 words. The median is 19.5 words. 35 notes have one punctuation-delimited sentence and 85 have multiple sentences. 7 contain quoted speech.

| Memory ID | Labels | Turkish example |
| --- | --- | --- |
| `v2_b01_m0002` | CAREER | Ekran okuyucu yeni formda düğmenin adını hiç söylemedi. Hata kaydına duyduğum sırayı yazıp düzeltmeden sonra aynı ekranı kalabalık bir toplantıda yeniden açtım. |
| `v2_b01_m0067` | FAMILY, CAREER | Atölyenin son dersinde kızımın grubuna ayrılan alet çantasını bulamadım. İki gruba aynı setin yazıldığını görünce ikinci seti depodan tamamladım. Akşam kızım, yıllardır anlattığım tezgâhı mezun olmadan önce birlikte görmek istediğini söyledi. |
| `v2_b01_m0026` | HOBBY, FOOD | Seramik kulübünde yaptığım ilk tabağı evde deneyecektim. Üstüne koymak için fırında armut pişirip acı kalan baharatı süzdüm. Sonra pişmiş armudu ortaya alarak kendi yaptığım iki kabın yemekle nasıl göründüğünü karşılaştırdım. |
| `v2_b01_m0028` | OTHER | Sınıfın boş tahtasında sabah silinmemiş bir çizgi vardı. Güneş vurunca çizgiyi duvarın kenarı sandım. Sıramın yerini değiştirince o da oynuyormuş gibi göründü. Teneffüste bir kez daha baktım, ışık çekildiğinde tahtada yalnızca kalın ve dümdüz bir tebeşir izi kalmıştı. |
| `v2_b01_m0010` | FAMILY, HOBBY, TRAVEL | Yıllar sonra kız kardeşimi görmeye Rize’ye gittim. Birlikte çocukken oturduğumuz mahalleyi dolaştık. Evimizin taş merdivenlerini görünce aklıma eski bir ezgi geldi. Kemanım için defterime yeni bir bitiş yazdım, kardeşim ritmi tutarken çocukken kaldığımız odayı tarif etti. |

## Validation and revisions

- The initial lexical audit flagged two pairs within the draft batch. During length edits, a family anecdote and a combined work and hobby anecdote had been inadvertently copied into two TRAVEL drafts. Both travel memories were rewritten as separate journeys. A sibling and music scene that followed a pilot scenario too closely was also replaced. The paired work and travel draft was given a distinct professional event and itinerary.
- The final audit checked **43,140 pairs** within the batch or against the original 200 and the pilot 100. It found no schema or label-rule errors, repeated IDs, exact text duplicates, or lexical similarity candidates at the 0.30 exploratory cutoff. The ingest cutoff was 0.50. Lexical checks can miss paraphrases, so scenario review remains part of batch acceptance.
- The profile and event assignments match the authored drafts. All accepted records are explicitly synthetic and carry the development metadata `approved` and `sensitive: false`. Original test profiles and pilot profiles are disjoint from this batch.
- An independent ingestion with seed `431` produced the same bytes for both the dataset and manifest. The dataset SHA-256 is `a1ba0fbe8bf77e0c92ff373ddd7072b7e5ae2ea62bd4ed5f0630502e576d57a5`. The original dataset, pilot and model hashes were verified.

## Release progress

The pilot and batch 01 contribute **220 new records**. Up to 160 original training and validation records are eligible for later reuse, subject to annotation review. The 40 original test records remain in the original dataset. If all eligible originals are retained, approximately **1,620 new records** are still needed to reach 2,000. The v2 release will be merged after the remaining production batches are validated.
