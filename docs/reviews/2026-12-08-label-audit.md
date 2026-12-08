# Label audit: original 200 memories

**Date:** 2026-12-08  
**Command:** `python -m ml.audit` (5-fold profile-grouped out-of-fold scores, margin 0.10)  
**Outcome:** No label changes recommended. Awaiting project-owner confirmation.

The classifier disputes 6 of 200 memories. In every case it doubts a label that the text clearly supports, and five of the six doubts are about HOBBY or CAREER, the two weakest labels in cross-validation. The audit therefore points to model weakness on these themes rather than to annotation errors. Borderline records noted in the baseline notebook (M105, `hy_8f2c9a71_m018`) are not disputed by the model.

6 of 200 memories are listed.

| Memory | Text | Current labels | Model suggests | Scores |
| --- | --- | --- | --- | --- |
| hy_8f2c9a71_m019 | Kızımla Trabzon'da uçurtma yaptığımız gün rüzgâr yoktu. Akşama kadar sırayla koştuk. Eve dönerken kızım uçurtmanın yorulduğunu söyleyip onu kucağında taşımıştı. | FAMILY, HOBBY | −HOBBY | FAMILY 0.50, CAREER 0.45, HOBBY 0.34, TRAVEL 0.40, FOOD 0.46 |
| M114 | Kayseri'deki manifatura dükkanımızda babamla birlikte sabah ezanından sonra kepenk açar, kumaş toplarını özenle dizerdik. | CAREER, FAMILY | −CAREER | FAMILY 0.57, CAREER 0.36, HOBBY 0.46, TRAVEL 0.41, FOOD 0.46 |
| M108 | Dedem bana çocukken Bursa'da dut ağaçlarının altında ney üflemeyi öğretmişti; o ince sesi çıkarabildiğim ilk akşamı hiç unutmam. | FAMILY, HOBBY | −HOBBY | FAMILY 0.45, CAREER 0.44, HOBBY 0.36, TRAVEL 0.38, FOOD 0.40 |
| M092 | Kardeşimle Karadeniz turuna çıktığımızda yol kenarındaki yaylalarda durup manzara resimleri çizmiştik. | TRAVEL, FAMILY, HOBBY | −HOBBY | FAMILY 0.58, CAREER 0.36, HOBBY 0.36, TRAVEL 0.63, FOOD 0.42 |
| M136 | Malatya'daki kayısı bahçelerimizde hasat zamanı bütün akrabalar toplanır, güneşin altında sergilerde kayısı kuruturduk. | FAMILY, CAREER, FOOD | −CAREER | FAMILY 0.54, CAREER 0.38, HOBBY 0.35, TRAVEL 0.40, FOOD 0.47 |
| M046 | Edirne çarşısındaki saatçi dükkanımda antika cep saatlerini tamir etmek hem mesleğim hem de en büyük merakımdı. | CAREER, HOBBY | −HOBBY | FAMILY 0.38, CAREER 0.54, HOBBY 0.38, TRAVEL 0.35, FOOD 0.35 |


## Reviewer assessment

| Memory | Assessment | Recommendation |
| --- | --- | --- |
| hy_8f2c9a71_m019 | Making and flying a kite with a daughter is a leisure craft; it is a single day, so HOBBY is borderline under the "recurring" wording of v1.1 | Keep; clarify in the guide whether a one-off craft activity counts as HOBBY |
| M114 | Opening the family drapery shop every morning describes daily work | Keep CAREER |
| M108 | Learning the ney from a grandfather is a music interest | Keep HOBBY |
| M092 | Drawing landscapes during the trip is a leisure activity | Keep HOBBY |
| M136 | Harvesting and drying apricots in the family orchard is agricultural work; the expansion plan lists agriculture under CAREER | Keep CAREER |
| M046 | The note states the craft is both profession and passion | Keep CAREER and HOBBY |

Follow-up for the labeling guide: state whether a one-off leisure activity (a single kite day, one concert) supports HOBBY, since the v2 batches will meet this case often.
