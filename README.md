# AgroCare AI

**Confidence-aware crop-disease screening with practical, bilingual guidance.**

AgroCare AI is a final-year engineering project that lets a farmer or grower upload a
leaf photo, screens it against 38 crop-health classes, shows the model's confidence,
abstains when the image is uncertain or unsupported, and pairs the result with
symptoms, treatment and prevention guidance in **English and Hindi**.

> **Screening support only.** AgroCare AI is not a laboratory diagnosis and must not be
> used as the sole basis for pesticide or crop-destruction decisions. Confirm uncertain
> or high-impact results with a qualified agricultural expert.

---

## Why this project is different

Most plant-disease demos stop at a label and a confidence bar. AgroCare adds the parts
that matter when a model meets a real field:

- **An explicit “unsupported” class** (trained on background images) so the app can say
  “this does not look like a supported leaf” instead of forcing a diagnosis.
- **Three uncertainty gates** — low confidence, a close call between the top two classes,
  and poor image quality. Every gate is shown to the user, not hidden.
- **Calibrated probabilities** (temperature scaling) instead of raw softmax scores.
- **Grad-CAM explanations** showing where the model looked.
- **A curated, bilingual knowledge base** with symptoms, treatment, prevention and
  when-to-seek-help guidance for every supported class.
- **A real field-image evaluation** on PlantDoc, reported honestly next to the
  in-distribution score.
- **Privacy by default** — no accounts, anonymous session history, no third-party
  inference service.

---

## Results at a glance

| Evaluation | Images | Top-1 | Top-3 | Notes |
|---|---:|---:|---:|---|
| PlantVillage held-out test (38 supported classes) | 2,225 | **94.25%** | 99.26% | Macro F1 94.11%, ECE 0.0078 |
| PlantVillage held-out test (39 classes incl. rejection) | 2,285 | **94.40%** | 99.26% | Unsupported recall 60/60 |
| PlantDoc real-world field test (27 mapped classes) | 230 | **17.0%** | 39.6% | 61.7% flagged uncertain; see below |

The field result is deliberately included. It shows the **domain gap** between
PlantVillage's controlled, single-leaf photographs and real field images with clutter,
shadows, multiple leaves and different cameras. The app's uncertainty gates flag 61.7%
of these field images, but confident field predictions are still unreliable. The honest
conclusion is that this model is a useful **screening and teaching prototype**, not a
field-ready diagnostic. Domain adaptation is the main item of future work.

Full methodology, per-class results and the confusion analysis are in
[`docs/EVALUATION.md`](docs/EVALUATION.md).

---

## Features

### Screening
- Drag-and-drop or camera upload (JPG / PNG / WebP, up to 8 MB).
- EXIF orientation handling, centre-crop and resize to 160 × 160.
- Image-quality scoring (brightness, sharpness, green coverage) with actionable warnings.
- Top-5 predictions with calibrated confidence.
- Rejection path for non-leaf / unsupported images.
- Grad-CAM overlay saved alongside the scan.
- Demo sample gallery with held-out images.

### Knowledge and guidance
- 38 bilingual entries across 14 crops.
- Symptoms, treatment, prevention and escalation guidance.
- Severity, pathogen and category metadata.
- Searchable and filterable disease library.
- Related-disease links per crop.

### Product and engineering
- Mobile-first responsive UI with accessible tabs, focus states, reduced-motion support.
- English/Hindi language switch persisted in the session.
- Anonymous scan history: view, delete one, clear all.
- Optional “was this helpful?” feedback.
- JSON API for programmatic screening.
- SQLite storage (WAL mode), CSRF protection, rate limiting, security headers.
- Pytest suite (42 tests) covering pages, API, knowledge base, image validation,
  model inference and security.

---

## Tech stack

| Layer | Choice |
|---|---|
| Model | TensorFlow 2.15 / Keras, MobileNetV2 (ImageNet, frozen) + MLP head |
| Training | Cached backbone features, class weighting, early stopping, temperature scaling |
| Web | Flask 3, Jinja2, vanilla JavaScript, custom CSS |
| Data | SQLite (scan history), JSON (knowledge base, model metadata) |
| Deployment | Gunicorn, Docker, reverse proxy ready |

No Node.js build step and no frontend framework are required.

---

## Quick start

### Prerequisites
- Python **3.10** (the model was trained and tested with 3.10)
- ~1 GB free disk space for the environment; the exported model is ~19 MB
- No GPU required

### Run the app

```bash
git clone <your-repository-url> agrocare-ai
cd agrocare-ai

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env          # edit SECRET_KEY before sharing the app
python run.py
```

Open <http://127.0.0.1:5000>. The trained model, class list, knowledge base and demo
samples are included, so no training step is needed to try the app.

For development and tests:

```bash
pip install -r requirements-dev.txt
make test
```

### Configuration

Configuration is read from environment variables (and `.env` if present). See
[`.env.example`](.env.example). Important values:

| Variable | Default | Purpose |
|---|---|---|
| `SECRET_KEY` | dev placeholder | Session signing — **change in any deployment** |
| `MAX_UPLOAD_MB` | `8` | Upload limit |
| `DATABASE_PATH` | `instance/agrocare.sqlite3` | SQLite history |
| `CONFIDENCE_THRESHOLD` | `0.60` | Below this, flag low confidence |
| `MARGIN_THRESHOLD` | `0.15` | Top-1 minus top-2 margin |
| `RATE_LIMIT_PER_HOUR` | `40` | Per-IP screening budget |
| `SESSION_COOKIE_SECURE` | `0` | Set to `1` behind HTTPS |

Metadata values in `model/metadata.json` take precedence over the threshold defaults,
so the deployed gates match the calibrated model.

---

## API

All endpoints are JSON. The API is CSRF-exempt because it is designed for
non-browser clients; rate limiting still applies.

```bash
curl -X POST http://127.0.0.1:5000/api/predict \
  -F "image=@leaf.jpg" \
  -F "lang=en"
```

```json
{
  "scan_id": "…",
  "result_url": "/result/…",
  "prediction": {
    "class_id": "tomato_late_blight",
    "label": "Tomato — Late blight",
    "crop": "Tomato",
    "disease": "Late blight",
    "healthy": false,
    "supported": true
  },
  "confidence": 0.884708,
  "uncertain": false,
  "uncertainty_reasons": [],
  "top_predictions": [ … ],
  "image_quality": { "status": "good", "score": 0.84, … },
  "guidance": { "symptoms": [ … ], "treatment": [ … ], "prevention": [ … ] },
  "disclaimer": "Screening support only …"
}
```

Other endpoints:

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/api/health` | Liveness and model availability |
| `GET` | `/api/model` | Model card, metrics, thresholds and field evaluation |
| `GET` | `/api/classes` | 38 supported classes |
| `GET` | `/api/diseases?q=&crop=&status=&lang=` | Search the knowledge base |
| `GET` | `/api/diseases/<id>?lang=` | One bilingual entry |
| `POST` | `/api/predict` | Screen an image |
| `GET` | `/api/history` | Anonymous session history |

Full contract and error codes: [`docs/API.md`](docs/API.md).

---

## Training and evaluation

The repository includes the exported model, so training is optional. To reproduce it:

### 1. Dataset

Download the **unaugmented PlantVillage** dataset, for example from
[Kaggle: `vipoooool/new-plant-diseases-dataset`](https://www.kaggle.com/datasets/vipoooool/new-plant-diseases-dataset)
or the original Mendeley release. Place it at:

```text
data/raw/Plant_leave_diseases_dataset_without_augmentation/
├── Apple___Apple_scab/
├── …
├── Background_without_leaves/
└── Tomato___healthy/
```

`Background_without_leaves` becomes the 39th **unsupported** class.

### 2. Build a reproducible split

```bash
python training/prepare_data.py
```

This creates `data/dataset_manifest.csv` and `model/class_names.json`,
`model/classes.json`. Splits are seeded (`SEED = 42`) and class-aware:

- 55,448 images total
- 51,258 train / 1,905 validation / 2,285 test
- 39 classes (38 supported + unsupported)

### 3. Train

The committed model used a capped, CPU-friendly run:

```bash
python training/train.py \
  --max-train-per-class 260 \
  --max-val-per-class 50 \
  --max-test-per-class 60 \
  --epochs 60
```

Training extracts frozen MobileNetV2 features once, then fits a small MLP head. The
script performs early stopping, temperature calibration on the validation split,
test metrics, a confidence-gate table, a confusion matrix and a background-image
false-accept check. Outputs land in `model/`.

### 4. Rebuild guidance / evaluate in the field

```bash
python scripts/build_knowledge_base.py     # regenerate the bilingual KB
python scripts/fetch_plantdoc.py           # download PlantDoc test images
python scripts/evaluate_field.py           # zero-shot field evaluation
```

---

## Project structure

```text
agrocare-ai/
├── app/
│   ├── __init__.py              # app factory, error handlers, template context
│   ├── config.py                # env-driven configuration
│   ├── db.py                    # SQLite schema and scan repository
│   ├── i18n.py                  # English/Hindi UI strings
│   ├── security.py              # CSRF, rate limiting, security headers
│   ├── ml/predictor.py          # validation, quality, inference, Grad-CAM
│   ├── routes/main.py           # pages and upload flow
│   ├── routes/api.py            # JSON API
│   ├── services/knowledge.py    # bilingual knowledge base
│   ├── services/screening.py    # shared screening + persistence
│   ├── templates/               # Jinja pages
│   └── static/                  # CSS, JS, samples, charts, uploads
├── data/
│   ├── knowledge_base.json      # 38 bilingual entries
│   ├── dataset_manifest.csv     # reproducible split
│   └── external/plantdoc/       # downloaded field test images (git-ignored)
├── model/
│   ├── agrocare_model.keras     # exported 39-class model
│   ├── classes.json             # class metadata
│   ├── class_names.json         # logit order
│   ├── metadata.json            # metrics, calibration, gates
│   ├── field_eval_plantdoc.json # field evaluation summary
│   └── *.png / *.csv            # charts and predictions
├── training/                    # prepare_data.py, train.py, common.py
├── scripts/                     # KB builder, PlantDoc download, field eval
├── tests/                       # pytest suite
├── docs/                        # report, model card, evaluation, API, viva
├── Dockerfile
├── requirements*.txt
├── run.py                       # development server
└── wsgi.py                      # Gunicorn entrypoint
```

---

## Testing

```bash
make test
# or
TF_CPP_MIN_LOG_LEVEL=2 .venv/bin/python -m pytest -q
```

The suite covers:

- page rendering, search, language switching, history deletion and sample screening,
- API contracts, error codes and bilingual knowledge-base responses,
- image validation (empty, corrupt, tiny, wrong format), quality scoring and model inference,
- CSRF enforcement, API exemption, security headers and the upload size limit.

The tests use temporary databases and upload directories and do not modify your
development history.

---

## Deployment

### Docker

```bash
docker build -t agrocare-ai .
docker run --rm -p 8000:8000 \
  -e SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_hex(32))')" \
  -v agrocare-data:/app/instance \
  agrocare-ai
```

Open <http://127.0.0.1:8000>. The image runs one Gunicorn worker with four threads so
TensorFlow is loaded once.

### Manual / Gunicorn

```bash
gunicorn --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:8000 wsgi:app
```

Put Gunicorn behind Nginx or Caddy, terminate TLS there, set
`SESSION_COOKIE_SECURE=1`, and keep `instance/` and `app/static/uploads/` on persistent
storage. For a multi-instance deployment, move uploads and SQLite to shared storage or
replace SQLite with PostgreSQL; the current design targets a single small server.

---

## Privacy and ethics

- No account, name, email or location is collected.
- A random session id links scans to a browser; users can delete individual scans or
  clear all history.
- Photos are processed on the project server; no third-party AI API is called.
- The UI always shows the screening disclaimer and recommends expert confirmation for
  uncertain results.
- The knowledge base is educational. Pesticide choice, dose and timing must follow the
  local product label and a qualified adviser.
- The Hindi content should be reviewed by a native-speaking agronomist before a public
  deployment.

See [`app/templates/privacy.html`](app/templates/privacy.html) and
[`docs/MODEL_CARD.md`](docs/MODEL_CARD.md).

---

## Limitations and future work

1. **Domain gap.** PlantVillage is lab-style; field accuracy is low (17% zero-shot on
   PlantDoc). The next step is field-data collection and fine-tuning or domain
   adaptation, not a bigger classifier on the same data.
2. **Coverage.** Only 14 crops / 38 classes are supported. Unsupported crops and
   non-leaf problems are rejected rather than diagnosed.
3. **No severity quantification.** The app identifies a class; it does not measure
   lesion area or yield impact.
4. **Hindi review.** Translations are functional but need agronomist review.
5. **Single-server storage.** SQLite and local uploads are appropriate for a prototype;
   production needs shared storage and retention rules.
6. **Field OOD detector (studied, not deployed).** A feature-space k-NN score separated
   PlantVillage from PlantDoc with AUC 0.96, but flagging on it reduced coverage without
   improving selective accuracy enough to justify deployment. It is documented as an
   experiment for future work.

---

## Documentation

- [Project report](docs/PROJECT_REPORT.md) — problem, objectives, method, results, conclusion
- [Evaluation](docs/EVALUATION.md) — metrics, field study, per-class analysis, threats to validity
- [Model card](docs/MODEL_CARD.md) — intended use, data, performance, ethical considerations
- [API reference](docs/API.md) — endpoints, schemas, errors, examples
- [Viva preparation](docs/VIVA.md) — likely questions and concise answers
- [Demo script](docs/DEMO.md) — a 5-minute walkthrough for the presentation

---

## Credits

- **PlantVillage** dataset — Hughes & Salathé (2015), CC BY 3.0.
- **PlantDoc** field dataset — Singh et al., CODS-COMAD 2020, used here for external
  evaluation only.
- **MobileNetV2** — Sandler et al. (2018), ImageNet weights via Keras Applications.
- Icons and illustrations are original inline SVG; typography uses Fraunces and DM Sans
  from Google Fonts.

Built as a final-year project, October–December 2026.
