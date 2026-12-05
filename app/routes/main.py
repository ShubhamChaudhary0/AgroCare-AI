"""Human-facing routes: upload, results, library and history."""
from __future__ import annotations

import json
from pathlib import Path

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from PIL import Image
from werkzeug.utils import secure_filename

from app import db
from app.i18n import get_lang, translate
from app.ml.predictor import InvalidImageError, open_image
from app.security import limit
from app.services.screening import screen_image

bp = Blueprint("main", __name__)


def _visitor_id() -> str:
    return session["visitor_id"]


def _sample_cards() -> list[dict]:
    kb = current_app.extensions["kb"]
    sample_dir = Path(current_app.config["SAMPLE_DIR"])
    cards = []
    for path in sorted(sample_dir.glob("*")):
        if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            continue
        meta = kb.class_meta(path.stem) or {}
        if path.stem == "unsupported":
            label = translate("sample_unsupported")
            label_hi = "पत्ती नहीं"
            crop = ""
            crop_hi = ""
        else:
            crop = meta.get("crop", path.stem.replace("_", " ").title())
            disease = meta.get("disease", "")
            label = "Healthy" if meta.get("healthy") else disease
            label_hi = "स्वस्थ" if meta.get("healthy") else disease
            item = kb.get(path.stem)
            crop_hi = item.get("crop_hi", crop) if item else crop
            label_hi = (
                ("स्वस्थ" if meta.get("healthy") else item.get("disease_hi", label))
                if item
                else label_hi
            )
        cards.append(
            {
                "file": path.name,
                "class_id": path.stem,
                "crop": crop,
                "crop_hi": crop_hi,
                "label": label,
                "label_hi": label_hi,
            }
        )
    # Show a balanced, small selection in a stable order.
    priority = [
        "tomato_late_blight",
        "apple_scab",
        "corn_common_rust",
        "tomato_healthy",
        "potato_early_blight",
        "grape_black_rot",
        "strawberry_leaf_scorch",
        "unsupported",
    ]
    by_id = {card["class_id"]: card for card in cards}
    return [by_id[i] for i in priority if i in by_id] + [
        card for card in cards if card["class_id"] not in priority
    ]


def _screen(image: Image.Image, original_name: str, lang: str):
    try:
        scan_id, _ = screen_image(image, original_name, lang, _visitor_id())
        return scan_id
    except Exception:
        current_app.logger.exception("Screening failed")
        flash(translate("model_unavailable"), "error")
        return None


@bp.get("/")
def index():
    predictor = current_app.extensions["predictor"]
    metadata = predictor.metadata or {}
    supported_metrics = metadata.get("supported_test_metrics", {})
    accuracy = supported_metrics.get("supported_accuracy")
    return render_template(
        "index.html",
        samples=_sample_cards(),
        accuracy=accuracy,
        metadata=metadata,
    )


@bp.post("/diagnose")
@limit("predict")
def diagnose():
    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        flash(translate("file_required"), "error")
        return redirect(url_for("main.index") + "#check")
    try:
        data = uploaded.read()
        image = open_image(data)
    except InvalidImageError as exc:
        flash(translate(exc.message_key), "error")
        return redirect(url_for("main.index") + "#check")

    scan_id = _screen(
        image, secure_filename(uploaded.filename) or "leaf-photo", get_lang()
    )
    if not scan_id:
        return redirect(url_for("main.index") + "#check")
    return redirect(url_for("main.result", scan_id=scan_id))


@bp.post("/diagnose/sample")
@limit("predict")
def diagnose_sample():
    name = Path(request.form.get("sample", "")).name
    path = Path(current_app.config["SAMPLE_DIR"]) / name
    if not path.is_file() or path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        abort(404)
    try:
        image = open_image(path.read_bytes())
    except InvalidImageError as exc:
        flash(translate(exc.message_key), "error")
        return redirect(url_for("main.index") + "#check")

    scan_id = _screen(image, f"sample-{name}", get_lang())
    if not scan_id:
        return redirect(url_for("main.index") + "#check")
    return redirect(url_for("main.result", scan_id=scan_id))


@bp.get("/result/<scan_id>")
def result(scan_id: str):
    scan = db.get_scan(scan_id, _visitor_id())
    if scan is None:
        abort(404)
    kb = current_app.extensions["kb"]
    meta = kb.class_meta(scan["class_id"]) or {}
    disease = kb.get(scan["class_id"])
    lang = get_lang()
    top = []
    for item in scan["top_predictions"]:
        class_meta = kb.class_meta(item["class_id"]) or {}
        top.append(
            {
                **item,
                "crop": class_meta.get("crop", ""),
                "healthy": bool(class_meta.get("healthy")),
                "supported": bool(class_meta.get("supported", True)),
            }
        )
    return render_template(
        "result.html",
        scan=scan,
        disease=disease,
        meta=meta,
        top_predictions=top,
        lang=lang,
        display_label=kb.localized(disease, "disease", lang) if disease else scan["label"],
        crop_label=kb.localized(disease, "crop", lang) if disease else "",
        cam_url=url_for("static", filename=scan["gradcam_path"]) if scan["gradcam_path"] else None,
        image_url=url_for("static", filename=scan["image_path"]),
        confidence_style=f"--confidence: {scan['confidence'] * 100:.1f}%",
    )


@bp.get("/library")
def library():
    kb = current_app.extensions["kb"]
    query = request.args.get("q", "").strip()
    crop = request.args.get("crop", "").strip()
    status = request.args.get("status", "").strip()
    results = kb.search(query=query, crop=crop, status=status)
    return render_template(
        "library.html",
        results=results,
        query=query,
        selected_crop=crop,
        selected_status=status,
    )


@bp.get("/library/<disease_id>")
def disease_detail(disease_id: str):
    disease = current_app.extensions["kb"].get(disease_id)
    if disease is None:
        abort(404)
    related = [
        item
        for item in current_app.extensions["kb"].all()
        if item["crop"] == disease["crop"] and item["id"] != disease_id
    ][:4]
    return render_template("disease.html", disease=disease, related=related)


@bp.get("/history")
def history():
    scans = db.list_scans(_visitor_id(), limit=50)
    kb = current_app.extensions["kb"]
    for scan in scans:
        item = kb.get(scan["class_id"])
        scan["display_label"] = (
            f"{kb.localized(item, 'crop', get_lang())} — {kb.localized(item, 'disease', get_lang())}"
            if item
            else scan["label"]
        )
        scan["image_url"] = url_for("static", filename=scan["image_path"])
    return render_template("history.html", scans=scans)


@bp.post("/history/<scan_id>/delete")
def delete_history(scan_id: str):
    db.delete_scan(scan_id, _visitor_id())
    return redirect(url_for("main.history"))


@bp.post("/history/clear")
def clear_history():
    db.clear_scans(_visitor_id())
    return redirect(url_for("main.history"))


@bp.post("/feedback/<scan_id>")
def feedback(scan_id: str):
    payload = request.get_json(silent=True) or request.form
    helpful = str(payload.get("helpful", ""))
    note = str(payload.get("note", ""))
    if db.set_feedback(scan_id, _visitor_id(), helpful, note):
        return jsonify({"ok": True, "message": translate("feedback_thanks")})
    return jsonify({"ok": False, "error": "not_found"}), 404


@bp.get("/about")
def about():
    kb = current_app.extensions["kb"]
    predictor = current_app.extensions["predictor"]
    card = predictor.model_card()
    metadata = card.get("metadata", {})
    field = None
    field_path = current_app.config.get("FIELD_METRICS_PATH")
    if field_path and Path(field_path).is_file():
        try:
            field = json.loads(Path(field_path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            current_app.logger.warning("Could not read field metrics at %s", field_path)
    return render_template(
        "about.html",
        card=card,
        metadata=metadata,
        kb_stats=kb.stats(),
        field=field,
    )


@bp.get("/language/<lang>")
def language(lang: str):
    if lang not in {"en", "hi"}:
        abort(404)
    session["lang"] = lang
    target = request.args.get("next", "")
    if not target.startswith("/") or target.startswith("//"):
        target = url_for("main.index")
    return redirect(target)


@bp.get("/privacy")
def privacy():
    return render_template("privacy.html")
