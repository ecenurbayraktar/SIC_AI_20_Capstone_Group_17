# HatıranYeter synthetic dataset pilot

The pilot contains **100 new Turkish memories across 17 fictional profiles**. It is ready for project-owner review. All pilot profiles are assigned to the development training pool in the manifest. The independent test will use separately designed scenarios and fresh profiles.

| Pilot file | Purpose |
| --- | --- |
| [Profile briefs](../../data/synthetic/work/pilot_profiles.json) | Fictional settings, periods, relationships, and interests |
| [Authored drafts](../../data/synthetic/work/pilot_drafts.json) | Text, event IDs, and reviewed labels before ingestion |
| [Pilot dataset](../../data/synthetic/work/pilot_batch/memories.json) | Final schema-only records |
| [Pilot manifest](../../data/synthetic/work/pilot_batch/manifest.json) | Seed, input hashes, record IDs, assignments, and quality results |

## Quality checks

- The CLI validated all 100 records against the documented JSON shape, supported labels, unique IDs, Turkish word limits, and synthetic metadata. Every record is marked `is_synthetic: true`, `approval_status: "approved"`, and `sensitive: false` for the synthetic development corpus. Approval here is a dataset field for development, while owner review of the pilot is pending.
- The pilot contains 15 profiles with six memories and two with five. Every note matches a profile brief and has a distinct event ID. Profile IDs are disjoint from all original profiles, including the historical test profiles.
- The audit screened **24,950 pairs** within the pilot and against the [original 200 memories](../../data/synthetic/synthetic_memories_combined_200.json). It found zero repeated memory or source IDs, zero exact duplicates after normalization, and zero character 3–5 gram cosine candidates at either the 0.50 release cutoff or the 0.30 exploratory cutoff. The annotation review also checked the scenario inventory for repeated events. Lexical screening can miss reworded versions of the same event.
- The language pass reviewed all 100 notes for Turkish fluency, voice, narrative clarity, and consistency with the profile briefs. The batch contains 21 single-sentence notes and 79 notes with multiple punctuation-delimited sentences, including 11 with quoted speech and five short third-person summaries. All 100 first-three-word openings are distinct. Six notes carry intentional, understandable informal spellings or spacing variations.
- Controlled spelling examples are `v2_pilot_a_m0098`, `v2_pilot_a_m0099`, `v2_pilot_a_m0030`, `v2_pilot_a_m0002`, `v2_pilot_a_m0057`, `v2_pilot_a_m0058`. They cover a joined expression, an omitted place-name apostrophe, a common keyboard-like variant, and spacing changes.

## Labels and lengths

There are **72 single-label, 25 two-label, and 3 three-label** memories. The multi-label share is **28%**. The 15 `OTHER` memories use that label alone.

| Label | Occurrences |
| --- | ---: |
| FAMILY | 26 |
| CAREER | 22 |
| HOBBY | 24 |
| TRAVEL | 22 |
| FOOD | 22 |
| OTHER | 15 |

The most frequent co-occurrences are FAMILY–FOOD (7) and FAMILY–TRAVEL (6). HOBBY co-occurs with both FAMILY and TRAVEL in five memories each. The pilot includes two CAREER–TRAVEL memories and one HOBBY–FOOD memory, where the two concepts each contribute to the story.

| Word band | Memories |
| --- | ---: |
| 8-13 words | 21 |
| 14-24 words | 47 |
| 25-35 words | 24 |
| 36-45 words | 8 |

The shortest note has 8 words, the median is 19, and the longest has 38. Keep checking style and length coverage per label when expanding. The current batch uses one drafting process, so additional drafting passes and independently authored test scenarios will be important.

## Examples for owner review

| Memory ID | Labels | Turkish memory |
| --- | --- | --- |
| `v2_pilot_a_m0012` | FAMILY | Küçük kardeşim taşınırken ilk kez “Bu kutuyu ben taşırım” dedi. Hep ben yetişirdim ona, o gün durup uzaktan izledim. Akşam makası nereye koyduğunu sormak için aradı. Kutuları tek başına açtığını anlatırken sesindeki gururu tanıdım. |
| `v2_pilot_a_m0007` | CAREER | Tahıl alımında tartı fişlerini ben tutardım. Silik bir rakam yüzünden iki çiftçinin sırası karışınca “Önce hangisi tartıldı?” diye sordum. Çuvalları indirmeden kantardaki fişleri sırayla yeniden karşılaştırdım. |
| `v2_pilot_a_m0037` | HOBBY | Baskı yapmak için silgilerden oyduğum damgaları deftere sıralarım. Kıvrımlı bir yaprağı tek parçada kesmek sabrımı epey geliştirdi. |
| `v2_pilot_a_m0040` | FOOD | Tavayı fazla kızdırınca istavritin derisi birden kıvrıldı, tuzu da ağır geldi. |
| `v2_pilot_a_m0038` | TRAVEL | Gümüşhane’ye ilk gidişimde yolun son bölümünü minibüsle yaptım. Pencereden takip ettiğim dere kasabaya kadar bizimle geldi. İndiğimde köprüden geri yürüyüp dereden ayrıldığımız yeri görmeye çalıştım. |
| `v2_pilot_a_m0042` | OTHER | Hazırlık sınıfında bir gün bütün sıralar ters çevrilmişti. Kimin yaptığını öğrenemedik, kapıyı açan herkes aynı şaşkın yüzle içeri girdi. |
| `v2_pilot_a_m0009` | FAMILY, FOOD | Oğlum evden ayrılmadan önce birlikte domates sosu yapmayı istedi. Ben tencereyi karıştırırken o kavanozlara ikimizin de anlayacağı komik işaretler çizdi. Son kavanozu kendime ayırınca “Seninkine ben gelirim” dedi, bu yüzden onu ocağın yanına sakladım. |
| `v2_pilot_a_m0097` | FAMILY, HOBBY, TRAVEL | Kız kardeşimle amatör koromuzun buluşması için Uşak’a gittik. Öğleye dek çarşıyı dolaştıktan sonra prova için bir avluya geçtik. Prova sırasında sesi benimkine karışınca çocukken beraber söylediğimiz ezgiyi anımsadım, dönüş yolunda o da aynı şeyi düşündüğünü söyledi. |

## Annotation evidence for each memory

The review records the text evidence used to assign each label set. Read the complete notes in the [pilot dataset](../../data/synthetic/work/pilot_batch/memories.json). Incidental place names, school references, and job settings were assessed against the central event. For example, `v2_pilot_a_m0042` uses a classroom only as the setting for a prank, while `v2_pilot_a_m0065` describes both professional inventory duties and exploring a destination.

| Memory ID | Draft ID | Labels | Review evidence |
| --- | --- | --- | --- |
| `v2_pilot_a_m0071` | `p001_e01` | FAMILY | A small gesture repairs a sibling relationship. |
| `v2_pilot_a_m0007` | `p001_e02` | CAREER | The narrator solves a concrete cooperative duty. |
| `v2_pilot_a_m0053` | `p001_e03` | FAMILY, HOBBY | Weekly mandolin practice and mutual support both drive the story. |
| `v2_pilot_a_m0098` | `p001_e04` | FOOD | Soaking bulgur and judging flavor are central. |
| `v2_pilot_a_m0086` | `p001_e05` | OTHER | An accidental broadcast is the central event. |
| `v2_pilot_a_m0062` | `p001_e06` | TRAVEL | A visit unfolds through the route and exploration of the site. |
| `v2_pilot_a_m0063` | `p002_e01` | CAREER | Restoring stage sound is a technical work responsibility. |
| `v2_pilot_a_m0049` | `p002_e02` | HOBBY | Building a sound archive is a sustained leisure interest. |
| `v2_pilot_a_m0031` | `p002_e03` | CAREER, HOBBY | A leisure audio technique solves a paid technical task. |
| `v2_pilot_a_m0004` | `p002_e04` | TRAVEL | The journey and self-directed exploration drive the memory. |
| `v2_pilot_a_m0012` | `p002_e05` | FAMILY | A sibling milestone changes the relationship. |
| `v2_pilot_a_m0089` | `p002_e06` | OTHER | A miswired doorbell is a one-off neighborhood incident. |
| `v2_pilot_a_m0040` | `p003_e01` | FOOD | Fish cooking heat, texture, and salt drive the memory. |
| `v2_pilot_a_m0092` | `p003_e02` | CAREER, FOOD | A shop owner's product decision turns on preparation and flavor. |
| `v2_pilot_a_m0099` | `p003_e03` | TRAVEL | Waiting, crossing, and exploring the island establish travel. |
| `v2_pilot_a_m0009` | `p003_e04` | FAMILY, FOOD | Joint cooking is also a farewell ritual between parent and child. |
| `v2_pilot_a_m0055` | `p003_e05` | HOBBY | Comparing old street maps is a recurring collecting hobby. |
| `v2_pilot_a_m0093` | `p003_e06` | OTHER | A misplaced sprinkler produces an ordinary surprise. |
| `v2_pilot_a_m0045` | `p004_e01` | TRAVEL | A cross-border journey and discovering the city are central. |
| `v2_pilot_a_m0066` | `p004_e02` | HOBBY | Regular pencil sketching is a leisure activity. |
| `v2_pilot_a_m0070` | `p004_e03` | CAREER, TRAVEL | The professional measurement and exploration of the destination both matter. |
| `v2_pilot_a_m0022` | `p004_e04` | FAMILY | The sister's reassurance, rather than the school milestone, carries the note. |
| `v2_pilot_a_m0059` | `p004_e05` | HOBBY, TRAVEL | Visiting Kula and pursuing a sketching hobby are both substantial. |
| `v2_pilot_a_m0042` | `p004_e06` | OTHER | School is the setting for an anonymous prank. |
| `v2_pilot_a_m0061` | `p005_e01` | CAREER | Keeping passengers informed is part of the driving responsibility. |
| `v2_pilot_a_m0077` | `p005_e02` | FAMILY, TRAVEL | The trip and the couple's shared reflection both drive the story. |
| `v2_pilot_a_m0028` | `p005_e03` | HOBBY | Growing ornamental plants is a recurring leisure pursuit. |
| `v2_pilot_a_m0083` | `p005_e04` | FAMILY | The theme is a parent giving a child independence. |
| `v2_pilot_a_m0094` | `p005_e05` | OTHER | The light and a mistaken perception are the focus. |
| `v2_pilot_a_m0082` | `p005_e06` | FOOD | Cooking texture and flavor motivate the memory. |
| `v2_pilot_a_m0021` | `p006_e01` | CAREER | A dye-shop task and the consequence of an error support career. |
| `v2_pilot_a_m0095` | `p006_e02` | FOOD | Drying and texture are central to making the food. |
| `v2_pilot_a_m0023` | `p006_e03` | FAMILY, FOOD | The preparation method and the sisters' shared ritual both matter. |
| `v2_pilot_a_m0030` | `p006_e04` | FAMILY | A sibling offers reassurance at home. |
| `v2_pilot_a_m0050` | `p006_e05` | TRAVEL | Exploring a destination's route is the main theme. |
| `v2_pilot_a_m0096` | `p006_e06` | OTHER | The workshop is just a landmark for a chance discovery. |
| `v2_pilot_a_m0041` | `p007_e01` | CAREER | Coordinating a municipal service incident is a job duty. |
| `v2_pilot_a_m0020` | `p007_e02` | HOBBY | Paper model building is a regular voluntary craft. |
| `v2_pilot_a_m0056` | `p007_e03` | OTHER | A small machine malfunction drives the anecdote. |
| `v2_pilot_a_m0043` | `p007_e04` | FAMILY, HOBBY, TRAVEL | Family reunion, destination outing, and intentional bird observation all matter. |
| `v2_pilot_a_m0044` | `p007_e05` | TRAVEL | The ferry journey and exploring the other shore motivate the outing. |
| `v2_pilot_a_m0002` | `p007_e06` | FAMILY, HOBBY | A recurring craft and a sibling gift are both meaningful. |
| `v2_pilot_a_m0001` | `p008_e01` | CAREER, FOOD | Kitchen team supervision and making soup are jointly central. |
| `v2_pilot_a_m0068` | `p008_e02` | FAMILY | A farewell gesture marks the parent-child relationship. |
| `v2_pilot_a_m0036` | `p008_e03` | FAMILY, FOOD | Preparing helva and the aunt's support matter equally. |
| `v2_pilot_a_m0016` | `p008_e04` | OTHER | Shifting light is an ordinary sensory memory. |
| `v2_pilot_a_m0052` | `p008_e05` | FOOD | The remembered detail is the flavor of undiluted blackberry syrup. |
| `v2_pilot_a_m0032` | `p008_e06` | TRAVEL | The destination visit and walking route drive the note. |
| `v2_pilot_a_m0017` | `p009_e01` | CAREER | Reconstructing a delivery schedule is a cooperative responsibility. |
| `v2_pilot_a_m0026` | `p009_e02` | CAREER, FOOD | Vendor responsibilities and adjustment of a food product are substantive. |
| `v2_pilot_a_m0006` | `p009_e03` | FOOD | Preparing a stuffed dish and handling its texture are central. |
| `v2_pilot_a_m0054` | `p009_e04` | OTHER | A brief visual experience in fog is the focus. |
| `v2_pilot_a_m0038` | `p009_e05` | TRAVEL | The road journey is the event being recalled. |
| `v2_pilot_a_m0075` | `p009_e06` | FAMILY, TRAVEL | Exploring a path together reopens an important family memory. |
| `v2_pilot_a_m0087` | `p010_e01` | CAREER, HOBBY | Personal cycling practice informs a professional repair. |
| `v2_pilot_a_m0013` | `p010_e02` | HOBBY | Playing harmonica is a sustained personal interest. |
| `v2_pilot_a_m0014` | `p010_e03` | CAREER | Fixing an issue before returning a customer's bike is clearly work. |
| `v2_pilot_a_m0073` | `p010_e04` | FAMILY | The brother's request and response express a family relationship. |
| `v2_pilot_a_m0057` | `p010_e05` | OTHER | The unexpected clock change is a public incident. |
| `v2_pilot_a_m0033` | `p010_e06` | HOBBY, TRAVEL | The trip to a destination and a cycling pursuit both anchor the note. |
| `v2_pilot_a_m0048` | `p011_e01` | CAREER | Inspecting a sample and catching a production problem are work duties. |
| `v2_pilot_a_m0047` | `p011_e02` | FAMILY, FOOD | A shared recipe also anchors the couple's long-running ritual. |
| `v2_pilot_a_m0060` | `p011_e03` | FAMILY, HOBBY | A recurring board-game hobby and a parent-child exchange matter. |
| `v2_pilot_a_m0034` | `p011_e04` | FOOD | Baking technique and texture are the central details. |
| `v2_pilot_a_m0081` | `p011_e05` | TRAVEL | A winter visit and finding a way around the destination are central. |
| `v2_pilot_a_m0005` | `p011_e06` | OTHER | The workplace is background to an unexpected sight. |
| `v2_pilot_a_m0046` | `p012_e01` | FAMILY | A shared recollection expresses the sisters' relationship. |
| `v2_pilot_a_m0064` | `p012_e02` | HOBBY | Drama rehearsals are amateur leisure after retirement. |
| `v2_pilot_a_m0058` | `p012_e03` | TRAVEL | Exploring a town is the central experience. |
| `v2_pilot_a_m0090` | `p012_e04` | FAMILY, FOOD | Making noodles and a meaningful shared memory are both substantial. |
| `v2_pilot_a_m0008` | `p012_e05` | OTHER | An unusual reflection is the central event. |
| `v2_pilot_a_m0078` | `p012_e06` | CAREER, HOBBY | A sustained puppet hobby helps solve a paid scenery problem. |
| `v2_pilot_a_m0015` | `p013_e01` | CAREER | A customer repair and checkout are professional tasks. |
| `v2_pilot_a_m0011` | `p013_e02` | HOBBY | Knot craft is pursued regularly for leisure. |
| `v2_pilot_a_m0035` | `p013_e03` | OTHER | A mistaken impression caused by an ordinary event. |
| `v2_pilot_a_m0088` | `p013_e04` | HOBBY, TRAVEL | Exploring a coastal town and actively practicing a recurring craft both matter. |
| `v2_pilot_a_m0019` | `p013_e05` | FAMILY | A change in the parent-child relationship is central. |
| `v2_pilot_a_m0080` | `p013_e06` | CAREER, FOOD | Managing a paid canteen and adjusting a dish are both central. |
| `v2_pilot_a_m0010` | `p014_e01` | CAREER | Cataloguing donated books and resolving their IDs are work tasks. |
| `v2_pilot_a_m0067` | `p014_e02` | HOBBY | Printmaking is a recurring leisure activity. |
| `v2_pilot_a_m0025` | `p014_e03` | OTHER | The surprise of a canopy flipping drives the memory. |
| `v2_pilot_a_m0100` | `p014_e04` | FAMILY, FOOD | Food preparation and the uncle's recurring gesture both matter. |
| `v2_pilot_a_m0065` | `p014_e05` | CAREER, TRAVEL | Delivering an inventory and exploring the city are substantial themes. |
| `v2_pilot_a_m0027` | `p014_e06` | FOOD | Roasting time and food texture dominate the note. |
| `v2_pilot_a_m0079` | `p015_e01` | TRAVEL | The outing and the return route are central. |
| `v2_pilot_a_m0039` | `p015_e02` | HOBBY | A sustained photography project is the main activity. |
| `v2_pilot_a_m0091` | `p015_e03` | FAMILY | The picture is the occasion for a parent-child exchange. |
| `v2_pilot_a_m0029` | `p015_e04` | FAMILY, TRAVEL, FOOD | The journey, cooking, and the daughter's shared family memory are distinct. |
| `v2_pilot_a_m0084` | `p015_e05` | HOBBY, FOOD | Testing a recipe and exercising a photography hobby both drive the note. |
| `v2_pilot_a_m0076` | `p015_e06` | CAREER | Correcting a shuttle roster is a professional responsibility. |
| `v2_pilot_a_m0069` | `p016_e01` | HOBBY | A recurring chess activity is the focus. |
| `v2_pilot_a_m0003` | `p016_e02` | FOOD | Tray position affects how the hazelnut in the cookie cooks. |
| `v2_pilot_a_m0018` | `p016_e03` | CAREER | Reconciling inventory and shipments is occupational work. |
| `v2_pilot_a_m0074` | `p016_e04` | OTHER | The weather and moment of surprise are central, with transit only as the setting. |
| `v2_pilot_a_m0097` | `p016_e05` | FAMILY, HOBBY, TRAVEL | Exploring the destination, participating in a choir, and the sibling bond all matter. |
| `v2_pilot_a_m0072` | `p017_e01` | FOOD | Cooking fresh beans and adjusting the amount of liquid are central. |
| `v2_pilot_a_m0024` | `p017_e02` | FAMILY | A recurring farewell gesture expresses a sibling relationship. |
| `v2_pilot_a_m0085` | `p017_e03` | FAMILY, TRAVEL | The route discovery and reflection on the sibling relationship both matter. |
| `v2_pilot_a_m0037` | `p017_e04` | HOBBY | Making and arranging stamps is a recurring creative hobby. |
| `v2_pilot_a_m0051` | `p017_e05` | CAREER | Coordinating the technical layout of a solar installation is a work task. |

## Reproduce the accepted batch

Seed `42` controls the draft ordering and ID assignment. The authoring inputs and their checksums are in the manifest. Dataset SHA-256 is `cd79cf421ce2b2766a8f1a85a968b39988a58ba033807370d247712b2bb5b9ad`. Use the [dataset workflow](../../docs/dataset_pipeline.md) to ingest the same inputs into a new directory and compare hashes.
