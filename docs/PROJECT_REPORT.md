# AgroCare AI — Final-Year Project Report

**Confidence-aware crop-disease screening with bilingual guidance**

| | |
|---|---|
| Student | _[Your name]_ |
| Roll number | _[Your roll number]_ |
| Programme | _[B.Tech / B.E. — branch]_ |
| Institution | _[College / university]_ |
| Guide | _[Guide name]_ |
| Academic period | October–December 2026 |
| Repository | _[GitHub URL]_ |
| Demo | _[Screenshot / video / deployment URL]_ |

---

## Abstract

Crop diseases reduce yield and income, especially for smallholders who lack immediate
access to an agronomist. Smartphone photography and deep learning make first-pass
screening possible, but a confident-looking wrong label can lead to unnecessary
pesticide use. This project presents **AgroCare AI**, a web application that screens a
leaf photo against **38 crop-health classes across 14 crops**, reports temperature-
calibrated confidence, and explicitly abstains when the image is unsupported, uncertain
or of poor quality. Every supported prediction is linked to a curated bilingual
(English/Hindi) knowledge base covering symptoms, treatment, prevention and when to seek
help. A 39th “unsupported” class, trained on background images, prevents the model from
forcing a diagnosis on non-leaf photos.

The classifier uses a frozen ImageNet-pretrained **MobileNetV2** backbone with a small
MLP head trained on cached features, which keeps training and inference CPU-friendly.
On a held-out PlantVillage test split, the model reaches **94.25% top-1 accuracy** on the
38 supported classes (macro F1 94.11%, top-3 99.26%) with an expected calibration error
of **0.0078** after temperature scaling. A separate zero-shot evaluation on **230
real-world PlantDoc field images** reaches only **16.96% top-1**, while the uncertainty
gates flag **61.74%** of them. The gap is reported openly as a domain-shift finding: the
system is a useful screening and teaching prototype, not a field-ready diagnostic. The
project contributes an end-to-end, privacy-preserving, bilingual application; an explicit
uncertainty pathway; Grad-CAM explanations; and an honest external evaluation.

**Keywords:** plant disease, transfer learning, MobileNetV2, calibration, uncertainty,
PlantVillage, PlantDoc, Flask, explainable AI, Hindi.

---

## Table of contents

1. [Introduction](#1-introduction)
2. [Problem statement and objectives](#2-problem-statement-and-objectives)
3. [Background and related work](#3-background-and-related-work)
4. [Methodology](#4-methodology)
5. [System design](#5-system-design)
6. [Implementation](#6-implementation)
7. [Evaluation](#7-evaluation)
8. [Discussion](#8-discussion)
9. [Limitations and future work](#9-limitations-and-future-work)
10. [Conclusion](#10-conclusion)
11. [References](#11-references)
12. [Appendix](#12-appendix)

---

## 1. Introduction

### 1.1 Context

Plant diseases are a major constraint on food production. The FAO estimates that pests
and diseases destroy a substantial share of global crop yield every year. Early
identification helps a grower choose cultural, biological or chemical control before the
infection spreads. In many regions, however, the first advisor is a phone call, a
neighbour or a search engine, and expert time is scarce.

PlantVillage demonstrated that a large, labelled leaf-image dataset can support automated
classification. Subsequent work applied CNNs, transfer learning and mobile deployment.
Yet three practical problems remain:

1. **Coverage and rejection.** A model trained on 38 classes will still be shown a
   tomato, a hand or a blurred photo. It should be able to say “I do not know”.
2. **Trust and calibration.** A softmax score is not a probability of correctness. Users
   need a reliable signal of when to stop and ask a human.
3. **Actionable guidance.** A label such as “Tomato — Late blight” is not a decision. The
   user needs symptoms to compare, treatment options and prevention practices in a
   language they read.

AgroCare AI addresses these three problems in one application.

### 1.2 Motivation

The project is motivated by a simple design question: **what should a crop-health app do
when it is not sure?** The answer adopted here is to make uncertainty a first-class part
of the interface — not a footnote — and to pair every result with a route to human help.
This is especially important for a student prototype, where the training distribution is
narrow and the cost of a wrong pesticide decision is high.

### 1.3 Scope

In scope:

- 14 crops / 38 PlantVillage classes + 1 rejection class;
- leaf, fruit or vegetable photos that clearly show a supported subject;
- English and Hindi interface and guidance;
- anonymous session history, deletion and optional feedback;
- a JSON API and a deployable Flask application.

Out of scope:

- autonomous treatment recommendations or pesticide dosing;
- field-level or whole-plant diagnosis;
- unsupported crops and non-leaf problems;
- user accounts, payments or social features;
- a guaranteed field-accurate model. The field gap is measured and discussed.

---

## 2. Problem statement and objectives

### 2.1 Problem statement

> Build a machine-learning web application that accepts a crop/leaf image, identifies the
> most likely supported disease or healthy class with a calibrated confidence, explicitly
> flags uncertain or unsupported inputs, and presents practical treatment and prevention
> guidance in a farmer-friendly, bilingual interface — while being honest about the
> limits of the model.

### 2.2 Objectives

1. Curate a reproducible dataset split for 38 crop-health classes and a rejection class.
2. Train a CPU-friendly transfer-learning classifier with strong held-out accuracy.
3. Calibrate probabilities and design an uncertainty/abstention policy.
4. Build a curated bilingual knowledge base for all supported classes.
5. Implement a responsive web app with upload, result, library, history and API.
6. Add Grad-CAM explanations and an unsupported-image pathway.
7. Evaluate on held-out data **and** on an independent real-world field dataset.
8. Document the system, its limitations and a deployment path.

### 2.3 Success criteria

| Criterion | Target | Achieved |
|---|---|---|
| Supported-class held-out accuracy | ≥ 90% | **94.25%** |
| Calibration | ECE < 0.05 | **0.0078** |
| Unsupported-image rejection | ≥ 80% recall | **100%** (60/60) |
| Guidance coverage | all 38 classes, EN + HI | **38/38** |
| Low-confidence pathway | visible and actionable | **Yes** |
| External field evaluation | measured and reported | **230 images, 17.0%** |
| Test suite | automated | **42 tests passing** |

The field-accuracy target was intentionally not set to a high number: the purpose of the
external evaluation was to **measure** transfer, not to claim it.

---

## 3. Background and related work

### 3.1 Plant disease classification

PlantVillage (Hughes & Salathé, 2015) is the most widely used public leaf-image dataset.
It contains healthy and diseased leaves photographed under controlled conditions. CNN
classifiers routinely exceed 95% on random PlantVillage splits. This number is often
misread as field performance.

### 3.2 Transfer learning

MobileNetV2 (Sandler et al., 2018) is a lightweight inverted-residual network designed
for mobile vision. Freezing its ImageNet features and training a small head is a strong
baseline when labelled data and compute are limited. It also keeps the exported model
small enough to run on a CPU server.

### 3.3 Calibration and selective prediction

Guo et al. (2017) showed that modern neural networks are often over-confident. Temperature
scaling fits a single scalar on a validation set to improve probability calibration.
Selective prediction (Geifman & El-Yaniv, 2017) studies the trade-off between coverage
(the fraction of inputs answered) and accuracy on the answered subset. AgroCare uses both
ideas and exposes the resulting gates to the user.

### 3.4 Explainability

Grad-CAM (Selvaraju et al., 2017) highlights the image regions that contribute most to a
class score. It is not a proof of correctness, but it helps a user judge whether the model
looked at a lesion or at an irrelevant background object. AgroCare computes Grad-CAM from
the last convolutional block of the frozen backbone.

### 3.5 Field datasets

PlantDoc (Singh et al., 2020) contains real field images with clutter and variable
lighting. It is smaller and noisier than PlantVillage, which makes it a useful external
stress test rather than a training replacement.

### 3.6 Gap addressed

Many student projects report only in-distribution accuracy. This project adds:

- a rejection class and a visible uncertainty pathway;
- calibrated probabilities;
- a bilingual knowledge base;
- an external field evaluation with a negative result reported honestly;
- a deployable, tested web application.

---

## 4. Methodology

### 4.1 Dataset preparation

The unaugmented PlantVillage release is read from
`data/raw/Plant_leave_diseases_dataset_without_augmentation/`. Each folder name is mapped
to a stable class id (e.g. `Tomato___Late_blight` → `tomato_late_blight`).
`Background_without_leaves` is mapped to `unsupported` and marked `"supported": false`.

`training/prepare_data.py`:

1. enumerates class folders;
2. shuffles each class with `SEED = 42`;
3. allocates train/validation/test sizes per class (more images for large classes, a
   minimum for rare ones);
4. writes `data/dataset_manifest.csv` (path, class_id, label, split);
5. writes `model/class_names.json` in logit order and `model/classes.json` with metadata.

Result: **55,448 images**, 39 classes, split **51,258 / 1,905 / 2,285**.

### 4.2 Model

The backbone is MobileNetV2 with ImageNet weights, input 160 × 160, frozen. Features are
extracted once for each split and cached in memory. The head is:

```text
Input (1280)
  → BatchNormalization
  → Dense(512, ReLU, L2)
  → Dropout(0.35)
  → Dense(256, ReLU, L2)
  → Dropout(0.20)
  → Dense(39, logits)
```

Training uses Adam (1.5e-3), sparse categorical cross-entropy, class weights to reduce
majority-class bias, batch size 64, early stopping (patience 10) and
`ReduceLROnPlateau`. The committed run used a 260-image-per-class cap for CPU
practicality (9,917 training images) and early-stopped after 21 epochs with best
validation accuracy 94.59% at epoch 11.

### 4.3 Calibration

Temperature scaling fits `T` on the validation logits by minimising negative log
likelihood. The deployed model uses **T = 1.70**. At inference:

```text
p_i = softmax(logit_i / T)
```

This gave an ECE of **0.0078** on the test set without changing the argmax.

### 4.4 Uncertainty and rejection

A result is marked uncertain if any of the following holds:

| Gate | Rule | User message |
|---|---|---|
| Unsupported | top class is `unsupported` | “This does not look like a supported leaf” |
| Low confidence | `p_top < 0.60` | “The model is not confident” |
| Close call | `p_top − p_second < 0.15` | “Two classes look similar” |
| Image quality | quality status `poor` | “Retake the photo” |

The thresholds are stored in `model/metadata.json` and in application config, so the
deployed behaviour matches the evaluated calibration.

Image quality is measured on a 256 × 256 version: mean brightness, contrast, Laplacian
variance (sharpness), green-pixel fraction and minimum dimension. The score combines
brightness (45%), sharpness (35%) and green coverage (20%).

### 4.5 Knowledge base

`scripts/build_knowledge_base.py` contains the authored entries and validates them. Each
entry has:

- stable `id`, crop, disease, category, severity, pathogen;
- English and Hindi crop/disease/category names;
- English and Hindi lists for symptoms, treatment and prevention;
- when-to-seek-help text in both languages;
- a `healthy` boolean.

The builder writes `data/knowledge_base.json`; the app loads it once at startup. A missing
or malformed entry fails fast rather than showing an empty guidance panel.

### 4.6 Grad-CAM

Keras treats the nested MobileNetV2 as one layer, which disconnects the inner
convolutional tensor from the outer input. The implementation rebuilds the inner graph
(`mobilenet_preprocess` → base → last ReLU), runs a differentiable forward pass, computes
the gradient of the predicted class logit with respect to the last convolutional feature
map, and produces a jet-coloured overlay. Grad-CAM is best-effort: if it fails, the scan
still succeeds without an explanation.

### 4.7 External field evaluation

`scripts/fetch_plantdoc.py` downloads only the PlantDoc **test** folders that map cleanly
to AgroCare classes. `scripts/evaluate_field.py` runs the same predictor and gates and
reports top-1, top-3, coverage, selective accuracy, unsupported rate, per-class results
and confusion pairs. This is a zero-shot evaluation: no PlantDoc image is used for
training or calibration.

---

## 5. System design

### 5.1 Architecture

```mermaid
flowchart LR
    U[Farmer / browser] -->|HTTPS| F[Flask app]
    F --> S[Security: CSRF, rate limit, headers]
    F --> P[Predictor]
    P --> Q[Image validation + quality]
    P --> M[MobileNetV2 + MLP head]
    P --> G[Grad-CAM]
    F --> K[Knowledge base JSON]
    F --> D[(SQLite history)]
    F --> I[Uploads + Grad-CAM images]
    F --> A[JSON API]
```

### 5.2 Request flow (web upload)

1. `POST /diagnose` with multipart image and CSRF token.
2. `open_image` checks size, format, pixel count, EXIF orientation and minimum dimensions.
3. `assess_quality` computes quality metrics and issues.
4. `Predictor.predict` preprocesses to 160 × 160, runs the model, applies temperature,
   builds top-5 predictions and gates.
5. Grad-CAM is generated for supported predictions.
6. `screen_image` saves the photo (and overlay), writes a scan row to SQLite and returns
   the scan id.
7. The browser is redirected to `/result/<id>`, which renders the diagnosis, confidence,
   uncertainty alerts, top alternatives, Grad-CAM, quality panel, guidance tabs and
   feedback form.
8. The anonymous session id scopes history and deletion.

### 5.3 Data model

```sql
CREATE TABLE scans (
    id TEXT PRIMARY KEY,
    visitor_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    original_name TEXT,
    image_path TEXT NOT NULL,
    gradcam_path TEXT,
    class_id TEXT NOT NULL,
    label TEXT NOT NULL,
    confidence REAL NOT NULL,
    uncertain INTEGER NOT NULL,
    reasons TEXT NOT NULL DEFAULT '[]',
    top_predictions TEXT NOT NULL DEFAULT '[]',
    quality TEXT NOT NULL DEFAULT '{}',
    lang TEXT NOT NULL DEFAULT 'en',
    feedback TEXT,
    feedback_note TEXT
);
```

SQLite runs in WAL mode. The repository layer scopes every read/delete by `visitor_id`, so
one session cannot read another session's scans.

### 5.4 Security and privacy

- CSRF token for browser form posts; API endpoints are exempt by design.
- Per-IP hourly rate limit for screening.
- `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`
  and a restrictive CSP.
- Upload format, size and pixel-count validation; images re-encoded to JPEG.
- Session cookie is HTTP-only and `SameSite=Lax`; `Secure` is enabled with HTTPS config.
- No accounts, no third-party inference, user-controlled history deletion.

### 5.5 Internationalisation

A small dictionary-based translator (`app/i18n.py`) provides 190+ UI strings in English
and Hindi. The knowledge base stores parallel English/Hindi fields. The selected language
is kept in the session and applied to pages, results and API guidance. Numbers and dates
are formatted per language.

---

## 6. Implementation

### 6.1 Technology choices

| Need | Choice | Reason |
|---|---|---|
| Model | TensorFlow/Keras | Mature transfer-learning APIs, easy export |
| Backbone | MobileNetV2 | Small, fast on CPU, strong ImageNet features |
| Web | Flask + Jinja | Minimal, readable, easy to deploy and explain |
| Frontend | Vanilla JS + CSS | No build step, works on low-end phones |
| Storage | SQLite | Zero-config for a single-server prototype |
| Knowledge | JSON | Human-editable, diffable, bilingual |
| Tests | pytest | Fixtures, parametrisation, Flask test client |

### 6.2 Modules

| Module | Responsibility |
|---|---|
| `app/__init__.py` | App factory, extension wiring, error pages, template context |
| `app/config.py` | Environment-driven paths, limits, thresholds |
| `app/db.py` | Schema, connection lifecycle, scan CRUD, feedback |
| `app/security.py` | CSRF, rate limiting, security headers |
| `app/i18n.py` | UI translation |
| `app/ml/predictor.py` | Validation, quality, model, calibration, Grad-CAM |
| `app/services/screening.py` | Shared screening + persistence for web and API |
| `app/services/knowledge.py` | KB loading, search, localisation, crop stats |
| `app/routes/main.py` | Pages, upload, result, library, history, feedback, language |
| `app/routes/api.py` | JSON endpoints |

### 6.3 User interface

The UI uses a warm field-notebook palette, a display serif for headings and a clean sans
for body text. Key screens:

- **Home:** value proposition, upload card, sample gallery, stats, how-it-works, trust
  cards, crop coverage, CTA.
- **Result:** photo, confidence ring, uncertainty alerts, top alternatives, Grad-CAM,
  quality panel, tabbed guidance (symptoms/treatment/prevention), escalation box,
  feedback.
- **Library:** search, crop filter, health filter, 38 cards.
- **Disease detail:** bilingual name, severity, pathogen, full guidance, related classes.
- **History:** thumbnails, label, confidence, uncertainty tag, delete/clear.
- **About:** metrics, charts, field evaluation, limitations, API, credits.
- **Privacy:** plain-language data statement.

The CSS is responsive at 1080 / 880 / 640 px, supports keyboard tabs, a skip link,
visible focus states and `prefers-reduced-motion`.

### 6.4 API

The API mirrors the web pipeline: `POST /api/predict` returns the prediction, confidence,
reasons, top-3, quality and localized guidance. `GET /api/health`, `/api/model`,
`/api/classes`, `/api/diseases`, `/api/diseases/<id>` and `/api/history` support
integration and demos. See `docs/API.md`.

### 6.5 Testing

42 pytest tests cover:

- all main pages, search, language switching, history deletion, sample screening;
- API success and error paths, unsupported images, bilingual responses;
- knowledge-base integrity, bilingual field symmetry, class coverage;
- image validation (empty/corrupt/tiny/wrong format), quality, model inference;
- CSRF enforcement, API exemption, security headers, upload limit.

Tests use temporary databases and upload folders.

---

## 7. Evaluation

### 7.1 In-distribution

| Metric | All 39 | 38 supported |
|---|---:|---:|
| Top-1 | 94.40% | **94.25%** |
| Macro F1 | 94.26% | 94.11% |
| Weighted F1 | 94.31% | — |
| Top-3 | 99.26% | — |
| ECE | 0.0078 | — |

The rejection class achieved 60/60 recall on background test images, and no supported
test image was rejected. The weakest classes were tomato early blight (F1 0.686), corn
northern leaf blight (0.807), tomato Septoria (0.814) and corn Cercospora (0.822). These
are visually similar disease pairs, consistent with the confusion matrix.

### 7.2 Selective prediction

At the deployed confidence threshold of 0.60, coverage is 95.9% and selective accuracy is
96.58%. Raising the threshold to 0.80 gives 90.3% coverage and 98.30% selective accuracy.
This is the desired behaviour for a screening tool: answer most clean images, abstain
when the evidence is weak.

### 7.3 External field evaluation

| Metric | Value |
|---|---:|
| Images | 230 |
| Classes | 27 |
| Top-1 | 16.96% |
| Top-3 | 39.57% |
| Flagged uncertain | 61.74% |
| Coverage | 38.26% |
| Selective accuracy | 21.59% |

The model does not transfer zero-shot. The result is reported prominently in the app and
in this report. It motivates the “screening support” framing and the recommendation for
field-data collection and domain adaptation. A feature-space OOD experiment reached AUC
0.964 in separating PlantVillage from PlantDoc, but flagging on it reduced coverage
without improving selective accuracy enough to deploy.

### 7.4 Qualitative observations

- Grad-CAM usually highlights lesions or leaf texture on clean PlantVillage images, but
  can lock onto background clutter on field images.
- The `unsupported` class works well on blank/background images but is not a general
  open-set detector for other crops.
- Close-call flags are common among tomato blights, which is exactly where a user should
  seek expert help.
- The bilingual guidance is complete for all 38 classes; Hindi review is still needed.

### 7.5 Comparison with a naive baseline

A majority-class or random baseline on 39 classes would be far below 94% (random ≈ 2.6%
top-1). A PlantVillage-only CNN is the relevant baseline, and this project matches that
class of result while adding calibration, rejection and guidance. The field result shows
that better in-distribution accuracy alone would not solve deployment.

---

## 8. Discussion

### 8.1 What worked

- Transfer learning with a frozen backbone is sufficient for strong PlantVillage accuracy
  and fast CPU iteration.
- Temperature scaling is cheap and effective; ECE fell to below 1%.
- The rejection class plus confidence/margin/quality gates produce a coherent,
  explainable uncertainty story.
- Separating screening, persistence and knowledge-base concerns kept the code testable.
- A bilingual JSON knowledge base is easy to audit and extend.

### 8.2 What did not

- Field accuracy. The domain gap is the central finding. A 94% lab model is not a 94%
  field model, and the report says so.
- The `unsupported` class is not a universal open-set detector; it recognises background
  images similar to its training data, not every unknown crop.
- A feature-space OOD score separated domains but did not rescue selective accuracy.
- Hindi content needs human review; machine-assisted translation is not enough for a
  public deployment.

### 8.3 Design implications

1. **Abstention must be visible.** A hidden confidence threshold does not help a farmer.
2. **Guidance must be actionable.** A label alone does not support a decision.
3. **Evaluation must include a field set.** Otherwise the headline number is misleading.
4. **The UI must not imply certainty.** “Screening support” is repeated at the point of
   result, not buried in a footer.
5. **Privacy is a feature.** Anonymous sessions and local inference lower adoption
   barriers.

---

## 9. Limitations and future work

### 9.1 Limitations

- 14 crops / 38 classes; unsupported crops are rejected, not diagnosed.
- Lab-style training data; 17% zero-shot field top-1 on PlantDoc.
- Single-label classification; mixed infections are not modelled.
- No severity quantification, lesion area or yield-impact estimate.
- Image-level split may allow near-duplicate leakage.
- Small field sample (230 images) and noisy labels; per-class field numbers are unstable.
- Hindi guidance not reviewed by a native agronomist.
- SQLite and local uploads target a single server.

### 9.2 Future work

1. **Collect local field data** with target crops, phones and lighting; label at least
   100–200 images per class.
2. **Fine-tune / domain-adapt** on a mix of PlantVillage and field images; evaluate on a
   plant-level split.
3. **Leaf segmentation** before classification to remove background clutter.
4. **Open-set recognition** beyond the background class (energy scores, Mahalanobis
   distance, k-NN with calibrated thresholds).
5. **Severity estimation** from lesion area and colour.
6. **Expert review workflow** for uncertain scans, with consent and feedback capture.
7. **Hindi agronomist review** and additional languages.
8. **PostgreSQL + object storage** for multi-instance deployment; retention policy and
   audit logging.
9. **Mobile app / PWA** with offline capture and queued upload.
10. **Longitudinal tracking** of the same plant across scans.

---

## 10. Conclusion

AgroCare AI demonstrates a complete, honest pipeline from dataset preparation to a
deployed, bilingual screening app. The model reaches 94.25% top-1 on the held-out
PlantVillage test set, is well calibrated (ECE 0.0078), rejects all 60 background test
images, and provides guidance for all 38 supported classes in English and Hindi. It also
makes uncertainty visible through confidence, margin and quality gates, and explains
predictions with Grad-CAM.

The external PlantDoc evaluation is the project's most important caution: zero-shot field
accuracy is only 16.96%, with 61.74% of images flagged uncertain and selective accuracy of
21.59%. That result does not invalidate the system as a screening and teaching prototype,
but it rules out autonomous field diagnosis. The correct next step is field-data
collection and domain adaptation, followed by a human-in-the-loop pilot. Reporting the gap
is itself a contribution: it shows why a lab accuracy number should never be presented as
field readiness.

---

## 11. References

1. Hughes, D. P., & Salathé, M. (2015). An open access repository of images on plant
   health to enable the development of mobile disease diagnostics. *arXiv:1511.08060*.
2. Singh, D., Jain, N., Jain, P., Kayal, P., Kumawat, S., & Batra, N. (2020). PlantDoc: A
   dataset for visual plant disease detection. *Proceedings of CODS-COMAD 2020*.
3. Sandler, M., Howard, A., Zhu, M., Zhmoginov, A., & Chen, L.-C. (2018). MobileNetV2:
   Inverted residuals and linear bottlenecks. *CVPR 2018*.
4. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). On calibration of modern
   neural networks. *ICML 2017*.
5. Geifman, Y., & El-Yaniv, R. (2017). Selective classification for deep neural networks.
   *NeurIPS 2017*.
6. Selvaraju, R. R., Cogswell, M., Das, A., Vedantam, R., Parikh, D., & Batra, D. (2017).
   Grad-CAM: Visual explanations from deep networks via gradient-based localization.
   *ICCV 2017*.
7. Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). Using deep learning for image-based
   plant disease detection. *Frontiers in Plant Science*, 7, 1419.
8. FAO (2021). *The State of Food and Agriculture 2021*. Food and Agriculture Organization.

---

## 12. Appendix

### A. Repository map

See the tree in [`README.md`](../README.md).

### B. Reproduce the committed model

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

python training/prepare_data.py
python training/train.py \
  --max-train-per-class 260 \
  --max-val-per-class 50 \
  --max-test-per-class 60 \
  --epochs 60

python scripts/build_knowledge_base.py
python scripts/fetch_plantdoc.py
python scripts/evaluate_field.py
make test
```

### C. Key configuration

| Variable | Default |
|---|---|
| `CONFIDENCE_THRESHOLD` | 0.60 |
| `MARGIN_THRESHOLD` | 0.15 |
| `MAX_UPLOAD_MB` | 8 |
| `RATE_LIMIT_PER_HOUR` | 40 |
| `SESSION_COOKIE_SECURE` | 0 |

### D. Demo checklist

- [ ] Home page and upload card
- [ ] Sample scan → confident result
- [ ] Sample unsupported → rejection message
- [ ] Low-confidence / close-call alert
- [ ] Grad-CAM comparison
- [ ] Guidance tabs and seek-help box
- [ ] Library search and disease detail
- [ ] Hindi switch
- [ ] History delete/clear
- [ ] API call with `curl`
- [ ] About page: in-distribution vs field metrics
