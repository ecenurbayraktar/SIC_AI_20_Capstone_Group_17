# HatıranYeter — Conversation Card Guidelines

**Version:** 1.0  
**Date:** 2026-12-08  
**Applies to:** Gemini prompts, fixed templates, automatic card checks and the card evaluation rubric

A conversation card helps a caregiver open a warm, shared moment from a familiar memory. A card never tests memory. The person living with dementia should be able to answer from feeling or preference, or simply listen and join in. The project's name says it: *hatıran yeter* — your memory is enough.

## 1. Principles

1. **Share, don't quiz.** Do not ask the person to retrieve a fact. Avoid *hatırlıyor musunuz*, *hatırladınız mı*, *bilin bakalım*, *kim olduğumu biliyor musunuz* and similar forms. Start from the memory as a statement the caregiver shares, so the person can join in without having to recall it. Dementia communication guidance recommends sharing a short story or photo instead of asking "do you remember" questions [1, 2, 3].
2. **Make the question easy to answer.** One idea, short sentences, everyday words. Ask about a feeling, a preference or a sensory detail, or offer two concrete choices. Broad open questions can be hard to answer [1, 2].
3. **There is no wrong answer.** A card never implies a correct answer, never corrects the person and never asks them to confirm a date, a name or a sequence.
4. **Stay inside the approved source.** Every person, place, object, year and activity on the card must appear in the approved source memories it cites. Do not invent details, relationships or emotions. If the sources are too thin for a card, return no card.
5. **Respect the profile.** Use the caregiver's preferred form of address (for example *Anne* or *Ahmet Bey*) with the formal *siz* forms, as the templates do; never mix in *sen*, *sana* or *senin*. Never use excluded topics, unapproved memories or memories marked sensitive.
6. **Keep an adult, warm tone.** No childish wording, no exaggerated praise, no medical or therapeutic language.
7. **Avoid painful framing.** Do not centre a card on loss, death, illness or conflict, even when a source mentions them, unless the caregiver has selected that memory for a card.
8. **Speak to the person, about their memory.** Memories are written in the person's own voice (*atölyemde*, *annemin*, *yapardık*). The caregiver did not live them, so the card turns them into the second person: *atölyenizde*, *annenizin*, *yapardınız*.

## 2. Card structure

| Field | Content | Limit |
| --- | --- | --- |
| `opener` | One or two sentences the caregiver says, sharing the memory | Up to 25 words |
| `question` | One easy question about a feeling, preference or sensory detail | One question mark, up to 15 words |
| `choices` | Optional two concrete options drawn from the source | Two items |
| `source_ids` | The approved memories the card uses | At least one |

## 3. Examples

Source memory: *“Her pazar kızımla birlikte börek yapardık; bazen peynirli, çoğu zaman da en sevdiğimiz patatesli.”*

| Card | Verdict | Why |
| --- | --- | --- |
| “Pazar günleri kızınızla börek yapardınız. Patatesli börek mi daha güzel olurdu, peynirli mi?” | Good | Shares the memory; a choice question with no wrong answer, and both fillings are in the source |
| “Pazar günleri kızınızla börek yapardınız. Hamuru açarken neler konuşurdunuz?” | Acceptable | Shares the memory, but the open question asks for recall; prefer a feeling or a choice |
| “Kızınızla her pazar ne yapardınız, hatırlıyor musunuz?” | Not allowed | Tests recall and implies a correct answer |
| “1985'te kızınızla Bursa'da börek yaparken en çok neyi severdiniz?” | Not allowed | Year and city are not in the source |
| “Aferin size, ne güzel börek yapardınız!” | Not allowed | Childish praise, no question |

## 4. Automatic checks

The backend rejects or flags a drafted card before the caregiver sees it.

| Check | Rule | Result |
| --- | --- | --- |
| Recall phrases | Normalized text contains *hatırlı*, *hatırla*, *unuttu*, *bilin bakalım* or *kim olduğumu* | Reject |
| Unsupported details | A capitalized word, number or year in the card does not occur in the cited sources | Reject |
| Source eligibility | A cited source is unapproved, sensitive, from another profile or matches an excluded topic | Reject |
| Excluded topics | The card text matches one of the profile's excluded topics | Reject |
| First person | The card uses *ben* or *biz* pronouns, a first-person past verb (*yapardım*, *gittik*), a first-person plural possessive (*gençliğimizde*), or a first-person possessive word copied from a cited source (*atölyemde*, *annemin*) | Reject |
| Informal address | The card uses *sen*, *sana*, *seni*, *senin*, *sence* or similar | Reject |
| Medical language | The card uses diagnostic, therapeutic or treatment wording (*tedavi*, *terapi*, *ilaç*, *demans* and similar) that its sources do not use | Reject |
| Shape | No question mark, more than one question, or limits in section 2 exceeded | Flag for review |

When Gemini's draft is rejected, or Gemini is unavailable, the fixed template for the memory's category is used with the same sources. Templates add no details of their own: the opener invites the caregiver to share the source memory and the question asks about a feeling. `backend/cards/checks.py` implements these checks and `backend/cards/templates.py` holds the templates.

## 5. Evaluation rubric

Reviewers score each Gemini card and each template card for the same sources from 1 (fails) to 3 (fully meets).

| Criterion | 3 means |
| --- | --- |
| Source fidelity | Every detail is in the cited sources |
| No memory test | The person can answer without recalling a fact |
| Ease of answering | One short, concrete question or a two-option choice |
| Warmth and address | Uses the profile's form of address in an adult, warm tone |
| Turkish clarity | Natural, correct Turkish that is easy to say aloud |

Report the mean per criterion, the share of cards rejected by the automatic checks and the share needing caregiver edits.

## Sources

1. American Speech-Language-Hearing Association. [Caring for Your Loved One With Dementia: Everyday Tips for Communication, Cognition, and Behavior](https://www.asha.org/about/press-room/articles/caring-for-your-loved-one-with-dementia-everyday-tips-for-communication-cognition-and-behavior/).
2. Alzheimer's Society. [What not to say to somebody with dementia](https://alzheimers.org.uk/blog/language-dementia-what-not-to-say).
3. Alzheimer Society of B.C. [Questions to stimulate conversation](https://alzheimer.ca/bc/sites/bc/files/documents/Conversation-starters_Handout_Dec2020_0.pdf).
