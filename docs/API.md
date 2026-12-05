# API reference

Base URL: `http://127.0.0.1:5000` in development. All responses are JSON unless noted.

The API is designed for scripts, notebooks and mobile clients. It is exempt from CSRF
because it does not rely on browser cookies, but it **is** rate-limited per IP
(`RATE_LIMIT_PER_HOUR`, default 40 screening requests/hour). Requests that create a scan
still use the anonymous session cookie, so a client that wants `/api/history` should
retain cookies between calls.

---

## `GET /api/health`

Liveness and model readiness. Does not load the full model if it is not already loaded
beyond the normal lazy check.

```json
{
  "status": "ok",
  "model_available": true,
  "model_version": "1.0.0",
  "classes": 39,
  "supported_classes": 38
}
```

`status` is `"degraded"` if the model cannot be loaded; the HTTP status remains 200 so a
load balancer can distinguish “process up, model down” from “process down”.

---

## `GET /api/model`

Model card, thresholds and both evaluation summaries.

```json
{
  "available": true,
  "architecture": "MobileNetV2 (ImageNet, frozen) + 2-layer MLP head",
  "dataset": "PlantVillage (unaugmented, 38 classes)",
  "version": "1.0.0",
  "trained_at": "2026-11-30T07:26:20Z",
  "input_size": 160,
  "class_count": 39,
  "supported_count": 38,
  "metrics": {
    "supported_test": {
      "supported_accuracy": 0.9425,
      "supported_macro_f1": 0.9411,
      "num_supported_test_images": 2225,
      "num_background_test_images": 60,
      "ood_recall_on_background_test": 1.0
    },
    "overall_test": {
      "accuracy": 0.9440,
      "macro_f1": 0.9426,
      "top3_accuracy": 0.9926,
      "ece": 0.00776,
      "temperature": 1.7
    }
  },
  "confidence_threshold": 0.6,
  "margin_threshold": 0.15,
  "field_eval": {
    "dataset": "PlantDoc test split (real-world field images)",
    "num_images": 230,
    "accuracy": 0.1696,
    "top3_accuracy": 0.3957,
    "uncertain_rate": 0.6174,
    "coverage": 0.3826,
    "selective_accuracy": 0.2159
  }
}
```

`field_eval` is `null` if the field metrics file is absent.

---

## `GET /api/classes`

The 38 supported classes, in human-readable form. The rejection class is intentionally
not listed here.

```json
{
  "count": 38,
  "classes": [
    {
      "id": "apple_scab",
      "label": "Apple — Apple scab",
      "crop": "Apple",
      "disease": "Apple scab",
      "healthy": false
    }
  ]
}
```

---

## `GET /api/diseases`

Search the bilingual knowledge base.

Query parameters (all optional):

| Parameter | Values | Meaning |
|---|---|---|
| `q` | text | Case-insensitive search across crop, disease, category and symptoms (English + Hindi) |
| `crop` | crop name | Exact crop match, e.g. `Tomato` |
| `status` | `healthy` or `diseased` | Filter by class health |
| `lang` | `en` or `hi` | Localise returned strings; default `en` |

```json
{
  "count": 6,
  "language": "en",
  "diseases": [
    {
      "id": "tomato_late_blight",
      "crop": "Tomato",
      "disease": "Late blight",
      "healthy": false,
      "category": "Oomycete disease",
      "severity": "high",
      "pathogen": "Phytophthora infestans",
      "symptoms": ["…"],
      "treatment": ["…"],
      "prevention": ["…"],
      "seek_help": "…"
    }
  ]
}
```

With `lang=hi`, the `crop`, `disease`, `category`, `symptoms`, `treatment`,
`prevention` and `seek_help` fields are replaced by Hindi text. The stable `id` and
numeric/boolean metadata do not change.

---

## `GET /api/diseases/<id>`

One entry, same shape as an item above. `404` with `{"error": "not_found"}` if the id is
unknown.

```bash
curl 'http://127.0.0.1:5000/api/diseases/tomato_late_blight?lang=hi'
```

---

## `POST /api/predict`

Screen one image.

**Request:** `multipart/form-data`

| Field | Required | Description |
|---|---|---|
| `image` | yes | JPG, PNG or WebP, ≤ 8 MB, at least 160 × 160 px |
| `lang` | no | `en` (default) or `hi`; controls the returned guidance language |

```bash
curl -X POST http://127.0.0.1:5000/api/predict \
  -F "image=@leaf.jpg" \
  -F "lang=en"
```

**Success — `200 OK`:**

```json
{
  "scan_id": "2a70c93546574843a898e15d92f5cca3",
  "result_url": "/result/2a70c93546574843a898e15d92f5cca3",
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
  "top_predictions": [
    { "class_id": "tomato_late_blight", "label": "Tomato — Late blight", "confidence": 0.884708, "supported": true },
    { "class_id": "tomato_leaf_mold", "label": "Tomato — Leaf mold", "confidence": 0.0412, "supported": true },
    { "class_id": "tomato_target_spot", "label": "Tomato — Target spot", "confidence": 0.0201, "supported": true }
  ],
  "image_quality": {
    "status": "good",
    "score": 0.84,
    "brightness": 0.51,
    "contrast": 0.22,
    "sharpness": 92.4,
    "green_fraction": 0.61,
    "width": 1200,
    "height": 900,
    "issues": []
  },
  "guidance": {
    "id": "tomato_late_blight",
    "crop": "Tomato",
    "disease": "Late blight",
    "healthy": false,
    "category": "Oomycete disease",
    "severity": "high",
    "pathogen": "Phytophthora infestans",
    "symptoms": ["…"],
    "treatment": ["…"],
    "prevention": ["…"],
    "seek_help": "…"
  },
  "language": "en",
  "disclaimer": "Screening support only. This is not a guaranteed diagnosis. …"
}
```

`guidance` is `null` when the prediction is `unsupported`.

**Uncertainty reasons:** `unsupported`, `low_confidence`, `close_call`,
`image_quality`. They may appear together. `uncertain` is `true` if any reason is present.

**Errors:**

| Status | Body | Cause |
|---|---|---|
| 400 | `{"error": "missing_image", "message": "…"}` | No `image` field |
| 422 | `{"error": "file_required"}` | Empty file |
| 422 | `{"error": "file_type"}` | Not JPG/PNG/WebP, too large, or too many pixels |
| 422 | `{"error": "file_small"}` | Smaller than 160 × 160 |
| 422 | `{"error": "file_corrupt"}` | Image cannot be decoded |
| 429 | `{"error": "rate_limited", "message": "…"}` | Per-IP budget exceeded |
| 503 | `{"error": "model_unavailable", "message": "…"}` | Model files could not be loaded |
| 500 | `{"error": "internal_error"}` | Unexpected server error |

The server also enforces Flask's `MAX_CONTENT_LENGTH`; a body over 8 MB returns `413` with
an HTML error page for browser routes, or the framework's response for API routes.

---

## `GET /api/history`

The current anonymous session's scans, newest first (max 50).

```json
{
  "count": 2,
  "scans": [
    {
      "scan_id": "…",
      "created_at": "2026-11-30T13:10:43+00:00",
      "class_id": "tomato_late_blight",
      "label": "Tomato — Late blight",
      "confidence": 0.884708,
      "uncertain": false,
      "result_url": "/result/…"
    }
  ]
}
```

A client that wants history must preserve the session cookie returned by `/api/predict`.
There is no cross-session or user-level history; this is a privacy feature.

---

## Python example

```python
import requests

with open("leaf.jpg", "rb") as handle:
    response = requests.post(
        "http://127.0.0.1:5000/api/predict",
        files={"image": ("leaf.jpg", handle, "image/jpeg")},
        data={"lang": "hi"},
        timeout=60,
    )
response.raise_for_status()
result = response.json()

print(result["prediction"]["crop"], result["prediction"]["disease"])
print(f"{result['confidence']:.1%}")
if result["uncertain"]:
    print("Please confirm with an agricultural expert:", result["uncertainty_reasons"])
else:
    print(result["guidance"]["treatment"])
```

---

## Design notes

- Prediction is single-label; mixed infections are not modelled.
- Confidence is temperature-calibrated, not raw softmax.
- `unsupported` is a trained rejection class; it is not an error code.
- The API never returns a diagnosis without the disclaimer.
- Images are stored under `app/static/uploads/` and linked to the anonymous session. In a
  production deployment, add retention rules and access controls appropriate to your
  jurisdiction.
