"""JSON API for programmatic screening and knowledge-base access."""
from __future__ import annotations

import json
from pathlib import Path

from flask import Blueprint, abort, current_app, jsonify, request, session, url_for

from app import db
from app.ml.predictor import InvalidImageError, open_image
from app.security import limit
from app.services.screening import screen_image

bp = Blueprint("api", __name__, url_prefix="/api")

DISCLAIMER = (
    "Screening support only. This is not a guaranteed diagnosis. Confirm with a "
    "qualified agricultural expert before treatment, especially for pesticides."
)


def _lang() -> str:
    value = request.args.get("lang") or request.form.get("lang") or "en"
    return value if value in {"en", "hi"} else "en"


def _localized_entry(kb, disease: dict, lang: str) -> dict:
    return {
        "id": disease["id"],
        "crop": kb.localized(disease, "crop", lang),
        "disease": kb.localized(disease, "disease", lang),
        "healthy": disease["healthy"],
        "category": kb.localized(disease, "category", lang),
        "severity": disease["severity"],
        "pathogen": disease.get("pathogen", ""),
        "symptoms": kb.localized(disease, "symptoms", lang),
        "treatment": kb.localized(disease, "treatment", lang),
        "prevention": kb.localized(disease, "prevention", lang),
        "seek_help": kb.localized(disease, "seek_help", lang),
    }


@bp.get("/health")
def health():
    predictor = current_app.extensions["predictor"]
    return jsonify(
        {
            "status": "ok" if predictor.available else "degraded",
            "model_available": predictor.available,
            "model_version": predictor.metadata.get("version"),
            "classes": len(predictor.class_names),
            "supported_classes": sum(
                1 for c in predictor.classes if c.get("supported", True)
            ),
        }
    )


@bp.get("/model")
def model_info():
    predictor = current_app.extensions["predictor"]
    card = predictor.model_card()
    field = None
    field_path = current_app.config.get("FIELD_METRICS_PATH")
    if field_path and Path(field_path).is_file():
        try:
            field = json.loads(Path(field_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            current_app.logger.warning("Could not read field metrics at %s", field_path)
    return jsonify(
        {
            "available": card["available"],
            "architecture": card["metadata"].get("architecture"),
            "dataset": card["metadata"].get("dataset"),
            "version": card["metadata"].get("version"),
            "trained_at": card["metadata"].get("trained_at"),
            "input_size": card["metadata"].get("input_size"),
            "class_count": card["class_count"],
            "supported_count": card["supported_count"],
            "metrics": {
                "supported_test": card["metadata"].get("supported_test_metrics", {}),
                "overall_test": card["metadata"].get("test_metrics", {}),
            },
            "confidence_threshold": card["metadata"].get("confidence_threshold"),
            "margin_threshold": card["metadata"].get("margin_threshold"),
            "field_eval": field,
        }
    )


@bp.get("/classes")
def classes():
    kb = current_app.extensions["kb"]
    return jsonify(
        {
            "count": len(kb.supported_classes()),
            "classes": [
                {
                    "id": c["id"],
                    "label": c["label"],
                    "crop": c["crop"],
                    "disease": c["disease"],
                    "healthy": bool(c["healthy"]),
                }
                for c in kb.supported_classes()
            ],
        }
    )


@bp.get("/diseases")
def diseases():
    kb = current_app.extensions["kb"]
    lang = _lang()
    query = request.args.get("q", "")
    crop = request.args.get("crop", "")
    status = request.args.get("status", "")
    results = kb.search(query=query, crop=crop, status=status)
    return jsonify(
        {
            "count": len(results),
            "language": lang,
            "diseases": [_localized_entry(kb, item, lang) for item in results],
        }
    )


@bp.get("/diseases/<disease_id>")
def disease(disease_id: str):
    kb = current_app.extensions["kb"]
    item = kb.get(disease_id)
    if item is None:
        abort(404)
    return jsonify(_localized_entry(kb, item, _lang()))


@bp.post("/predict")
@limit("api_predict")
def predict():
    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        return (
            jsonify(
                {
                    "error": "missing_image",
                    "message": "Send a multipart/form-data request with an 'image' field.",
                }
            ),
            400,
        )

    try:
        image = open_image(uploaded.read())
    except InvalidImageError as exc:
        messages = {
            "file_type": "Use a JPG, PNG or WebP image under 8 MB.",
            "file_corrupt": "The image could not be read.",
            "file_small": "The image must be at least 160 x 160 pixels.",
            "file_required": "The image field is empty.",
        }
        return (
            jsonify(
                {
                    "error": exc.message_key,
                    "message": messages.get(exc.message_key, "Invalid image."),
                }
            ),
            422,
        )

    lang = _lang()
    try:
        scan_id, result = screen_image(
            image,
            uploaded.filename or "leaf-photo",
            lang,
            session["visitor_id"],
        )
    except RuntimeError:
        return (
            jsonify(
                {
                    "error": "model_unavailable",
                    "message": "The screening model is not available.",
                }
            ),
            503,
        )

    kb = current_app.extensions["kb"]
    disease_entry = kb.get(result["class_id"]) if result["supported"] else None
    return jsonify(
        {
            "scan_id": scan_id,
            "result_url": url_for("main.result", scan_id=scan_id),
            "prediction": {
                "class_id": result["class_id"],
                "label": result["label"],
                "crop": result["crop"],
                "disease": result["disease"],
                "healthy": result["healthy"],
                "supported": result["supported"],
            },
            "confidence": round(result["confidence"], 6),
            "uncertain": result["uncertain"],
            "uncertainty_reasons": result["reasons"],
            "top_predictions": [
                {
                    "class_id": p["class_id"],
                    "label": p["label"],
                    "confidence": round(p["confidence"], 6),
                    "supported": p["supported"],
                }
                for p in result["top_predictions"][:3]
            ],
            "image_quality": result["quality"],
            "guidance": (
                _localized_entry(kb, disease_entry, lang) if disease_entry else None
            ),
            "language": lang,
            "disclaimer": DISCLAIMER,
        }
    )


@bp.get("/history")
def history():
    scans = db.list_scans(session["visitor_id"], limit=50)
    return jsonify(
        {
            "count": len(scans),
            "scans": [
                {
                    "scan_id": scan["id"],
                    "created_at": scan["created_at"],
                    "class_id": scan["class_id"],
                    "label": scan["label"],
                    "confidence": round(scan["confidence"], 6),
                    "uncertain": scan["uncertain"],
                    "result_url": url_for("main.result", scan_id=scan["id"]),
                }
                for scan in scans
            ],
        }
    )
