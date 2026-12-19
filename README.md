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
| `backend/` | FastAPI + SQLite API: profiles, memories, category suggestions, card eligibility, Gemini conversation cards |
| `ml/` | Text normalization, dataset validation, training, inference and label audit |
| `ml/artifacts/v2/` | Current classifier, its configuration and cross-validation results |
| `ml/artifacts/` | Baseline v1 classifier from the notebook |
| `data/` | Dataset schema and the synthetic Turkish memory dataset |
| `docs/` | Labeling guide, card guidelines, plans, reviews and submissions |
| `notebooks/` | Baseline v1 experiment |
| `tests/` | pytest suite (run in CI on Python 3.12) |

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

## Backend API

The API stores profiles and memories in SQLite and uses the classifier above for category suggestions. Start it from the repository root:

```bash
uvicorn backend.main:app --reload
```

Interactive documentation is served at `http://localhost:8000/docs`. `HATIRANYETER_DB` sets the database file (default `backend/data/hatiranyeter.db`, ignored by git) and `HATIRANYETER_CORS_ORIGINS` the comma-separated origins allowed to call the API (default `http://localhost:8081`, the Expo web server).

| Method and path | Purpose |
| --- | --- |
| `POST /classify` | Suggest categories for a text without storing it |
| `POST`, `GET /profiles`; `GET`, `PATCH`, `DELETE /profiles/{id}` | Profiles with form of address, interests and excluded topics; deleting a profile deletes its memories |
| `POST`, `GET /profiles/{id}/memories` | Add a memory (classified on save) or list memories, filtered by `category`, `approval_status` or `needs_review` |
| `GET`, `PATCH`, `DELETE /memories/{id}` | Confirm or correct labels, approve or reject, mark sensitive, edit text |
| `POST /memories/{id}/photos` | Attach an old photo to a memory: JSON `{"image_base64", "caption"}`, JPEG, PNG or WebP up to 6 MB, at most 6 per memory |
| `GET`, `DELETE /photos/{id}` | The image itself (cacheable, it never changes) or remove it |
| `GET /profiles/{id}/eligible-memories?category=` | Memories a card may use |
| `GET /memories/{id}/eligibility?category=` | Whether one memory may be used, and the reasons if not |
| `POST /profiles/{id}/cards` | Draft a conversation card from one eligible memory (optionally in a `category`) or from up to three caregiver-selected `memory_ids` |

Each memory keeps the classifier's `suggestion` (labels, scores, `needs_review`) next to its current `labels`. Labels the caregiver sends replace the suggestion and set `label_source` to `caregiver`; labels follow the labeling guide, so `OTHER` stands alone. Editing the text classifies it again and, unless labels are sent in the same request, returns the memory to the suggestion and to `pending` approval.

Every memory carries a `photos` list (id, `url`, caption), and so do the source memories of a card. Photos are stored in the SQLite file as blobs, so deleting a memory or profile removes its photos too. The type is read from the file's first bytes, not from the client.

A memory is eligible for a card when it is approved, not sensitive, matches none of the profile's excluded topics and, if a category is requested, carries that label. A topic matches when it starts a word in the memory after Turkish normalization, so `hastane` also excludes *hastanede*. Eligibility is computed on each request, so a change to excluded topics applies at once.

### Conversation cards

`POST /profiles/{id}/cards` sends the selected memory texts and the form of address to Gemini and asks for a card in the shape of the [card guidelines](docs/card_guidelines.md). The draft must pass the automatic checks in `backend/cards/checks.py`: recall phrases, names or numbers missing from the cited sources, first-person words copied from the memory's own voice, informal *sen* address, medical or therapeutic wording, excluded topics and ineligible sources reject it, and shape problems (no question, two questions, word limits, a single choice) keep it but set `needs_review`. A rejected draft, a Gemini error or a missing key returns the category's fixed template with the same sources, and `draft_rejections` says why. The response carries `origin` (`gemini` or `template`) and the cited source memories, so the caregiver sees the card next to them. Cards are not stored.

Set `GEMINI_API_KEY` to enable Gemini (from [Google AI Studio](https://aistudio.google.com/apikey)); without it every card comes from the templates. `GEMINI_MODEL` overrides the model; a comma-separated list is tried in order, moving to the next model when a call fails (default `gemini-3.5-flash-lite,gemini-3.1-flash-lite`). Flash-Lite is the default because the larger Flash models often return 503/504 under load on the free tier, and each failed call sends the card to the template. Tests use fake drafters and never call Gemini.

To load a synthetic dataset profile for a demo, run `python -m backend.seed P002 --name "Demo" --address "Hasan Bey"`. It keeps the dataset's labels, approval and sensitivity flags and marks the memories as synthetic.

## App

The Expo app in `app/` is the caregiver interface, in Turkish, for the web and iOS (Expo Go). Start the backend first, then from `app/`:

```bash
npm install
npx expo start --web            # opens http://localhost:8081
```

The app calls the API at `http://localhost:8000`. To use another address, for example the computer's network address when testing on an iPhone, create `app/.env.local` (ignored by git) with `EXPO_PUBLIC_API_URL=http://192.168.1.20:8000` and add the web origin to `HATIRANYETER_CORS_ORIGINS` if needed.

| Tab or screen | Purpose |
| --- | --- |
| Bugün | Date and greeting, the memory of the day as an album photo (memories with photos first) with one button to look at it together, counts and four large shortcuts |
| Albüm | The memories as a photo album grid: search, filter by category or approval; a new memory gets starter prompts, optional old photos and a suggested category |
| Anı | The memory as a framed photo with its text; add or remove photos, correct categories, approve, mark sensitive, edit or delete; shows why a memory cannot be used for a card |
| Sohbet | A card laid out as a short plan for the caregiver: share, ask, listen; with the source photo and memories |
| Birlikte | Full-screen view to use with the person on a calm evening background: the memory's photo large in a frame (tap for the next one), one large question, large choices with no wrong answer, read-aloud (`expo-speech`, Turkish) and a larger text size |
| Aile | Profiles with form of address, interests and excluded topics |

### On a desktop computer

In a window at least 1000 px wide (a desktop browser, or an iPad in landscape) the app switches to a desktop layout: a sidebar with the person, the four sections and the two main actions (write a memory, open Birlikte) replaces the bottom tabs; the album shows four photos per row; Bugün and a memory's page use two columns; filter chips wrap instead of scrolling sideways. Phones keep the layout above.

To use it as a web page without the Expo dev server, build it once and let the backend serve it:

```bash
cd app && npm run build:web     # writes app/dist
cd .. && uvicorn backend.main:app
```

Then open http://localhost:8000. The page and the API share that address, so no CORS or `EXPO_PUBLIC_API_URL` setting is needed. Chrome and Edge offer to install it as a desktop app (address bar → install icon) because it has a web manifest (`app/public/manifest.json`). Run `npm run build:web` again after changing the app; `HATIRANYETER_WEB_DIR` points the backend at another build folder. Without a build, the backend is API-only as before.

The look (`app/src/theme.ts`) is a family photo album: warm paper (#F6F1E8), memories as framed photos with a strip of tape, serif titles and memory text. The deep green (#356D65, text #243B37) stays the main colour; apricot (#C8673D) marks the main action on each screen and honey marks what is waiting. A memory without a photo gets a painted stand-in in its category colours. Body text is at least 18 px, touch targets at least 52 px and text keeps at least 4.5:1 contrast. Photos come from the library through `expo-image-picker` (included in Expo Go) and are compressed before upload.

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
