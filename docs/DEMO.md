# Five-minute demo script

A presentation sequence that shows the product, the engineering and the honesty of the
evaluation. Start the app first:

```bash
source .venv/bin/activate
python run.py
# open http://127.0.0.1:5000
```

---

## 0:00 — Open the home page

> “AgroCare AI is a confidence-aware screening tool for crop leaves. The first thing to
> notice is that it does not just say ‘here is a disease’. It shows confidence, flags
> uncertainty, and gives guidance in English or Hindi.”

Point out:

- upload card and sample gallery;
- **94.2% PlantVillage test accuracy** stat — say “held-out lab-style test set”;
- “How it works” and the 38-class / 14-crop coverage.

---

## 0:45 — Screen a confident sample

Click the **Tomato late blight** sample.

On the result page:

1. **Diagnosis and confidence ring** — “88% calibrated confidence.”
2. **Top alternatives** — “The second and third classes are shown, not hidden.”
3. **Grad-CAM** — “The overlay shows where the model looked. On clean images it tends to
   highlight the lesion.”
4. **Guidance tabs** — click Symptoms, Treatment, Prevention. “Every class has bilingual
   guidance; this is the part a label alone does not give.”
5. **Seek-help box** — “Even a confident result routes high-impact decisions to a human.”

---

## 1:45 — Show the uncertainty pathway

Go back and click the **Not a leaf** sample.

> “This is the 39th class: unsupported. The model was trained on background images so it
> can refuse to force a diagnosis. The result page explains what to photograph instead.”

Then mention the other gates:

- low confidence (< 0.60),
- close call (top-1 minus top-2 < 0.15),
- poor image quality.

> “These are visible reasons, not a hidden threshold. That is the core design idea.”

---

## 2:30 — Hindi

Click the language toggle.

> “The entire interface and the guidance switch to Hindi. The knowledge base stores
> parallel English and Hindi fields, not machine translation at request time.”

Show a disease detail page in Hindi and point out the bilingual name.

---

## 3:00 — Library and history

- Open **Disease library**, search “blight”, filter by crop/health.
- Open a disease detail: severity, pathogen, symptoms, treatment, prevention, related
  classes.
- Open **History**: the scans from the demo, with confidence and “needs confirmation”
  tags. Delete one; clear all.

> “History is scoped to an anonymous session. No account, no personal data, and the user
> can erase it.”

---

## 3:45 — API

In a terminal:

```bash
curl -X POST http://127.0.0.1:5000/api/predict \
  -F "image=@app/static/samples/tomato_late_blight.jpg" \
  -F "lang=en" | python -m json.tool | head -40
```

> “The same pipeline is available as JSON. The response includes the prediction,
> confidence, uncertainty reasons, top-3, image quality, localized guidance and a
> disclaimer.”

---

## 4:15 — Engineering and honesty

Open **About**.

- Model card: MobileNetV2 + MLP, 39 outputs, temperature 1.70.
- Confusion matrix and training curves.
- **Field-image stress test** panel: 230 PlantDoc images, 17.0% top-1, 61.7% flagged.

> “This is the most important slide. The lab test is 94%; the field test is 17%. That gap
> is the domain gap. We report it instead of hiding it. The app is a screening and
> teaching prototype, not an autonomous diagnostic. The next step is local field data and
> domain adaptation.”

Mention:

- 42 automated tests;
- CSRF, rate limiting, security headers;
- Docker/Gunicorn deployment;
- the knowledge base is validated against the class list at startup.

---

## 4:45 — Close

> “AgroCare AI combines transfer learning, calibration, a rejection class, Grad-CAM,
> bilingual guidance and an honest field evaluation in one deployable Flask app. The
> contribution is not only the 94% lab accuracy; it is the uncertainty pathway and the
> evidence that lab accuracy does not equal field readiness.”

Invite questions; keep `docs/VIVA.md` open.

---

## Backup demos

If the live model is slow or unavailable:

- show `model/confusion_matrix.png` and `model/training_history.png`;
- show `model/field_eval_plantdoc.json`;
- run `pytest -q` to show the test suite;
- show the API response saved in `docs/API.md`;
- walk through the architecture diagram in `docs/PROJECT_REPORT.md`.
