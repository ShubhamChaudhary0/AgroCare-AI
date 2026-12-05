"""Shared screening service used by the web form and the JSON API."""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from flask import current_app
from PIL import Image

from app import db


def save_image(image: Image.Image, stem: str, suffix: str = "") -> str:
    target = Path(current_app.config["UPLOAD_FOLDER"]) / f"{stem}{suffix}.jpg"
    target.parent.mkdir(parents=True, exist_ok=True)
    display = image.copy()
    display.thumbnail((1400, 1400), Image.Resampling.LANCZOS)
    display.convert("RGB").save(target, "JPEG", quality=88, optimize=True)
    return f"uploads/{target.name}"


def screen_image(
    image: Image.Image,
    original_name: str,
    lang: str,
    visitor_id: str,
    explain: bool = True,
) -> tuple[str, dict[str, Any]]:
    predictor = current_app.extensions["predictor"]
    if not predictor.available:
        raise RuntimeError("model_unavailable")

    result = predictor.predict(image, explain=explain)
    stem = uuid.uuid4().hex
    image_path = save_image(image, stem)
    gradcam_path = None
    if result.get("gradcam") is not None:
        gradcam_path = save_image(result["gradcam"], stem, "_gradcam")

    scan_id = db.create_scan(
        visitor_id=visitor_id,
        original_name=original_name,
        image_path=image_path,
        gradcam_path=gradcam_path,
        prediction=result,
        quality=result["quality"],
        lang=lang,
    )
    return scan_id, result
