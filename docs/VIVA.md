# Viva preparation

Short, defensible answers to the questions most likely to be asked. Where a number is
quoted, it comes from `model/metadata.json` or `model/field_eval_plantdoc.json`.

---

## Problem and scope

**Q: What problem does AgroCare AI solve?**
It gives a grower a first-pass screening of a leaf photo: the likely class, a calibrated
confidence, an explicit uncertainty warning, and practical bilingual guidance. It is not a
replacement for an agronomist.

**Q: Why 38 classes plus “unsupported”?**
The 38 are the PlantVillage crop-health classes. The 39th class is trained on background
images so the model can reject a non-leaf photo instead of forcing one of the 38 labels.
It is a trained class, not an error code.

**Q: Why these 14 crops?**
They are the crops with labelled public PlantVillage data and a clean class structure. The
design is modular: adding a crop means adding classes, data, KB entries and retraining.

**Q: What is out of scope?**
Autonomous diagnosis, pesticide dosing, whole-field images, unsupported crops, severity
quantification and mixed infections.

---

## Data

**Q: Which dataset did you use?**
The unaugmented PlantVillage release (Hughes & Salathé, 2015), accessed via the Kaggle
mirror `vipoooool/new-plant-diseases-dataset`. The model was trained on 38 classes plus
`Background_without_leaves` as the rejection class.

**Q: How did you split the data?**
`training/prepare_data.py` uses a seeded (`SEED = 42`), class-aware split: 51,258 train,
1,905 validation, 2,285 test. Each class contributes a fixed number of validation/test
images so rare classes are represented.

**Q: Did you augment the data?**
Not in the committed run. The model uses a frozen backbone with cached features, and the
goal was a reproducible CPU-friendly baseline. Augmentation is listed as future work.

**Q: Is there leakage?**
The split is image-level, not plant-level. PlantVillage has multiple photos of similar
leaves, so near-duplicate leakage is possible. This is stated as a threat to validity.

**Q: How big was the actual training run?**
The committed model used a cap of 260 images per class: 9,917 training images, 1,905
validation and 2,285 test. The full manifest is retained for a longer run.

---

## Model

**Q: Why MobileNetV2?**
It is small, fast on CPU and has strong ImageNet features. Freezing the backbone and
training a small head gives a compact artefact (~19 MB) suitable for a web demo.

**Q: Why freeze the backbone?**
With a modest dataset and CPU-only training, feature extraction is fast and less prone to
overfitting. The head still has enough capacity for 39 classes.

**Q: What is the head?**
BatchNorm → Dense(512, ReLU, L2) → Dropout(0.35) → Dense(256, ReLU, L2) → Dropout(0.2) →
Dense(39 logits).

**Q: How did you train it?**
Adam at 1.5e-3, sparse categorical cross-entropy, class weights, batch size 64, early
stopping (patience 10), `ReduceLROnPlateau`. Best validation accuracy was 94.59% at epoch
11; early stopping restored it after epoch 21.

**Q: What accuracy did you get?**
94.25% top-1 on the 38 supported held-out test classes; 94.40% overall including the
rejection class; macro F1 94.11%; top-3 99.26%.

**Q: Which classes are weakest?**
Tomato early blight (F1 0.686), corn northern leaf blight (0.807), tomato Septoria
(0.814) and corn Cercospora (0.822). They are visually similar disease pairs, which the
confusion matrix confirms.

---

## Calibration and uncertainty

**Q: What is temperature scaling?**
A post-hoc calibration method that divides logits by a scalar `T` fitted on validation
data. It does not change the argmax but makes probabilities more honest. Here `T = 1.70`
and ECE fell to 0.0078.

**Q: Why is calibration important?**
A softmax score is not a probability of correctness. The app uses confidence to decide
when to abstain, so the score must mean something.

**Q: When does the app say “uncertain”?**
When the top class is `unsupported`, calibrated confidence < 0.60, the top-1/top-2 margin
< 0.15, or image quality is poor. Reasons can combine.

**Q: Why a margin gate?**
Two classes can both have moderate probability. A small margin means the model cannot
separate them, even if the top score is not tiny.

**Q: How does image quality affect the result?**
Brightness, sharpness and green coverage are measured. A poor image adds the
`image_quality` reason and the UI asks for a retake. It does not silently lower the
diagnosis.

**Q: Does the unsupported class catch every unknown crop?**
No. It recognises background-like images similar to its training data. It is not a
universal open-set detector; that is a limitation and future work.

---

## Evaluation

**Q: What is the difference between the 94% and 17% numbers?**
94% is the held-out PlantVillage test, which resembles the training distribution. 17% is
zero-shot PlantDoc, real field photos. The difference is the domain gap.

**Q: Why is field accuracy so low?**
PlantVillage has controlled single leaves on plain backgrounds; PlantDoc has clutter,
multiple leaves, shadows, different cameras and broader labels. Centre-cropping can also
cut the lesion.

**Q: Is the model useless then?**
No. It is a useful screening and teaching prototype and a strong in-distribution
classifier. It is not field-ready. The app says so and recommends expert confirmation.

**Q: Does the uncertainty gate fix the field problem?**
Partly. It flags 61.7% of field images, but selective accuracy on the rest is still only
21.6%. That is exactly why the app does not claim field readiness.

**Q: What is selective accuracy?**
Accuracy on the subset the model chooses to answer (not flagged uncertain). It trades
coverage for accuracy.

**Q: How did you evaluate the rejection class?**
60 held-out background images were all classified as `unsupported` (recall 1.00). No
supported test image was rejected. The sample is small, so this is indicative.

**Q: What about the OOD experiment?**
A frozen-feature k-NN score separated PlantVillage validation from PlantDoc with AUC
0.964. Flagging on it reduced coverage without a useful selective-accuracy gain, so it was
not deployed. It is documented as a negative result.

**Q: What are the threats to validity?**
Image-level split, possible near-duplicates, noisy/broad PlantDoc labels, small field
sample (230), and unvalidated Hindi translations.

---

## System and implementation

**Q: Why Flask and not Django/FastAPI?**
Flask is minimal and readable for a project of this size. Jinja templates and a small
number of routes keep the code easy to explain and test. FastAPI would be a good choice
for an API-only service; this project needs server-rendered pages too.

**Q: Why SQLite?**
Zero configuration and enough for a single-server prototype. The repository layer isolates
SQL, so PostgreSQL is a straightforward migration.

**Q: How is privacy handled?**
No accounts. A random session id scopes history. Photos are processed locally, not sent to
a third-party AI. Users can delete a scan or clear all history.

**Q: How is CSRF handled?**
Browser POSTs carry a session-bound token checked by `validate_csrf`. API routes are
exempt because they are designed for non-browser clients; they are still rate-limited.

**Q: How is rate limiting implemented?**
An in-process per-IP deque with an hourly window. It is adequate for one server; a
multi-instance deployment should use Redis or a gateway.

**Q: How does Grad-CAM work here?**
The frozen backbone is nested, so the code rebuilds the inner graph, runs a differentiable
forward pass, takes the gradient of the predicted logit w.r.t. the last conv feature map,
and overlays the weighted activation. It is best-effort and never blocks a scan.

**Q: What happens if the model file is missing?**
The predictor reports unavailable, `/api/health` returns `degraded`, and the UI shows a
friendly “model unavailable” message instead of crashing.

**Q: How is the knowledge base kept consistent with the model?**
`KnowledgeBase` checks that every KB id exists in `classes.json` and fails at startup if
not. The builder validates bilingual list lengths and required fields.

**Q: How many tests?**
42 pytest tests covering pages, API, KB integrity, image validation, model inference,
CSRF, headers and upload limits.

**Q: How would you deploy it?**
Docker or Gunicorn behind Nginx/Caddy with TLS, one worker (TensorFlow loaded once),
persistent `instance/` and uploads, `SECRET_KEY` set, `SESSION_COOKIE_SECURE=1`. See the
Dockerfile and README.

---

## Ethics and critique

**Q: Could this cause harm?**
Yes, if a confident wrong label leads to unnecessary pesticide. Mitigations: screening
framing, visible uncertainty, expert-confirmation guidance, no dosing advice, and an
honest field evaluation. It should not be deployed autonomously.

**Q: Is the Hindi good enough?**
It is functional and complete, but it has not been reviewed by a native-speaking
agronomist. That is stated in the report and model card.

**Q: What would you do with more time?**
Collect local field data, fine-tune/domain-adapt, add leaf segmentation, calibrate
abstention on field data, run an expert pilot, and add severity estimation.

**Q: What is the main contribution?**
An end-to-end, bilingual, confidence-aware screening app with a rejection class, Grad-CAM,
a curated KB and an honest external evaluation — not just a classifier notebook.

**Q: What would you change if you started again?**
Collect a small field validation set **before** finalising the model, and design the
uncertainty policy around field data from the start.

---

## Quick numbers to memorise

| Number | Meaning |
|---:|---|
| 55,448 | PlantVillage images |
| 39 | output classes (38 supported + unsupported) |
| 14 | crops |
| 94.25% | supported-class held-out top-1 |
| 94.11% | supported-class macro F1 |
| 99.26% | top-3 |
| 0.0078 | ECE after temperature scaling |
| 1.70 | calibration temperature |
| 60/60 | background test images rejected |
| 230 | PlantDoc field images evaluated |
| 16.96% | zero-shot field top-1 |
| 61.74% | field images flagged uncertain |
| 21.59% | selective accuracy on confident field images |
| 42 | automated tests |
