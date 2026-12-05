"""Image validation, quality scoring and model-level smoke tests."""
from __future__ import annotations

import io
from pathlib import Path

import pytest
from PIL import Image

from app.ml.predictor import (
    InvalidImageError,
    Predictor,
    assess_quality,
    open_image,
    prepare_image,
)

ROOT = Path(__file__).resolve().parents[1]


def test_open_image_accepts_sample():
    data = (ROOT / "app" / "static" / "samples" / "tomato_late_blight.jpg").read_bytes()
    image = open_image(data)
    assert image.mode == "RGB"
    assert min(image.size) >= 160


@pytest.mark.parametrize("data,key", [(b"", "file_required"), (b"nope", "file_corrupt")])
def test_open_image_rejects_bad_input(data, key):
    with pytest.raises(InvalidImageError) as exc:
        open_image(data)
    assert exc.value.message_key == key


def test_open_image_rejects_tiny_image():
    buffer = io.BytesIO()
    Image.new("RGB", (80, 80), "green").save(buffer, "PNG")
    with pytest.raises(InvalidImageError) as exc:
        open_image(buffer.getvalue())
    assert exc.value.message_key == "file_small"


def test_open_image_rejects_unsupported_format():
    buffer = io.BytesIO()
    Image.new("RGB", (300, 300), "green").save(buffer, "GIF")
    with pytest.raises(InvalidImageError) as exc:
        open_image(buffer.getvalue())
    assert exc.value.message_key == "file_type"


def test_prepare_image_is_square_and_normalised_size():
    image = Image.new("RGB", (900, 400), "green")
    prepared = prepare_image(image)
    assert prepared.size == (160, 160)


def test_quality_assessment_on_clear_leaf():
    image = Image.open(ROOT / "app" / "static" / "samples" / "tomato_late_blight.jpg")
    quality = assess_quality(image)
    assert quality["status"] in {"good", "fair"}
    assert 0.0 <= quality["score"] <= 1.0
    assert 0.0 <= quality["green_fraction"] <= 1.0
    assert quality["width"] > 0 and quality["height"] > 0


def test_dark_image_is_flagged():
    quality = assess_quality(Image.new("RGB", (256, 256), (2, 3, 2)))
    assert quality["status"] == "poor"
    assert "dark" in quality["issues"]


def test_predictor_loads_model_and_predicts_sample():
    predictor = Predictor(
        ROOT / "model" / "agrocare_model.keras",
        ROOT / "model" / "class_names.json",
        ROOT / "model" / "classes.json",
        ROOT / "model" / "metadata.json",
    )
    assert predictor.available is True
    card = predictor.model_card()
    assert card["class_count"] == 39
    assert card["supported_count"] == 38

    image = Image.open(ROOT / "app" / "static" / "samples" / "tomato_late_blight.jpg")
    result = predictor.predict(image, explain=False)
    assert result["class_id"] == "tomato_late_blight"
    assert result["confidence"] > 0.5
    assert len(result["top_predictions"]) == 5
    assert sorted(
        (p["confidence"] for p in result["top_predictions"]), reverse=True
    ) == [p["confidence"] for p in result["top_predictions"]]
    assert result["quality"]["status"] in {"good", "fair", "poor"}
    assert result["gradcam"] is None
