"""Image validation, quality checks, inference and Grad-CAM explanations."""
from __future__ import annotations

import io
import json
import threading
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

IMAGE_SIZE = 160
MAX_PIXELS = 24_000_000
ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}


class InvalidImageError(ValueError):
    """Raised when an upload cannot be safely used as a leaf photo."""

    def __init__(self, message_key: str) -> None:
        super().__init__(message_key)
        self.message_key = message_key


def open_image(data: bytes) -> Image.Image:
    if not data:
        raise InvalidImageError("file_required")
    if len(data) > 8 * 1024 * 1024:
        raise InvalidImageError("file_type")
    try:
        with Image.open(io.BytesIO(data)) as raw:
            if raw.format not in ALLOWED_FORMATS:
                raise InvalidImageError("file_type")
            if raw.width * raw.height > MAX_PIXELS:
                raise InvalidImageError("file_type")
            image = ImageOps.exif_transpose(raw).convert("RGB")
    except InvalidImageError:
        raise
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise InvalidImageError("file_corrupt") from exc
    if min(image.size) < 160:
        raise InvalidImageError("file_small")
    return image


def prepare_image(image: Image.Image, size: int = IMAGE_SIZE) -> Image.Image:
    """Centre-crop to square then resize, preserving the subject's proportions."""
    width, height = image.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    square = image.crop((left, top, left + side, top + side))
    return square.resize((size, size), Image.Resampling.LANCZOS)


def assess_quality(image: Image.Image) -> dict[str, Any]:
    small = image.convert("RGB").resize((256, 256), Image.Resampling.BILINEAR)
    arr = np.asarray(small, dtype=np.float32) / 255.0
    gray = arr.mean(axis=2)
    brightness = float(gray.mean())
    contrast = float(gray.std())
    lap = (
        -4.0 * gray[1:-1, 1:-1]
        + gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
    )
    sharpness = float(lap.var() * 1000.0)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    green_fraction = float(
        np.mean((g > r * 1.04) & (g > b * 1.04) & (g > 0.16))
    )

    issues: list[str] = []
    if brightness < 0.18:
        issues.append("dark")
    elif brightness > 0.92:
        issues.append("overexposed")
    if sharpness < 8:
        issues.append("blurry")
    if green_fraction < 0.08:
        issues.append("low_green")
    if min(image.size) < 240:
        issues.append("small")

    brightness_score = max(0.0, 1.0 - abs(brightness - 0.52) / 0.48)
    sharpness_score = min(1.0, sharpness / 90.0)
    green_score = min(1.0, green_fraction / 0.35)
    score = 0.45 * brightness_score + 0.35 * sharpness_score + 0.20 * green_score
    if any(i in issues for i in ("dark", "overexposed", "blurry")):
        status = "poor" if score < 0.45 else "fair"
    elif issues:
        status = "fair"
    else:
        status = "good"

    return {
        "status": status,
        "score": round(float(score), 3),
        "brightness": round(brightness, 3),
        "contrast": round(contrast, 3),
        "sharpness": round(sharpness, 1),
        "green_fraction": round(green_fraction, 3),
        "width": int(image.width),
        "height": int(image.height),
        "issues": issues,
    }


def _nested_layer(model: Any, name: str):
    for layer in model.layers:
        if layer.name == name:
            return layer
        if isinstance(layer, type(model)):
            found = _nested_layer(layer, name)
            if found is not None:
                return found
    return None


def _find_last_conv(model: Any, preferred: str = "out_relu"):
    layer = _nested_layer(model, preferred)
    if layer is not None:
        return layer
    for layer in model.layers:
        if isinstance(layer, type(model)):
            found = _find_last_conv(layer, preferred)
            if found is not None:
                return found
    candidates = [layer for layer in model.layers if "conv" in layer.name.lower()]
    return candidates[-1] if candidates else None


def _colorize(cam: np.ndarray) -> np.ndarray:
    """A compact jet-like colour map without a plotting dependency."""
    x = np.clip(cam, 0.0, 1.0)
    r = np.clip(1.5 - np.abs(4.0 * x - 3.0), 0, 1)
    g = np.clip(1.5 - np.abs(4.0 * x - 2.0), 0, 1)
    b = np.clip(1.5 - np.abs(4.0 * x - 1.0), 0, 1)
    return np.stack([r, g, b], axis=-1)


def _build_gradcam_forward(model: Any):
    """Rebuild the backbone graph so Grad-CAM can reach the last convolution.

    Keras treats the nested backbone as a single layer, which disconnects the
    inner conv tensor from the outer input. Calling the inner graph explicitly
    keeps the forward pass differentiable.
    """
    try:
        import tensorflow as tf

        backbone = next(
            layer for layer in model.layers if layer.name == "mobilenetv2_backbone"
        )
        preprocess = backbone.get_layer("mobilenet_preprocess")
        base = next(
            layer
            for layer in backbone.layers
            if layer.name.startswith("mobilenetv2_") and hasattr(layer, "layers")
        )
        conv_layer = _find_last_conv(base)
        if conv_layer is None:
            return None
        inner = tf.keras.Model(base.input, [conv_layer.output, base.output])
        head = model.get_layer("classifier_head")

        def forward(tensor):
            scaled = preprocess(tensor)
            conv, features = inner(scaled)
            return conv, head(features)

        return forward
    except Exception:
        return None


def make_gradcam_overlay(model: Any, image: Image.Image, class_index: int) -> Image.Image | None:
    """Return a heat-map overlay. Grad-CAM is best-effort, never fatal."""
    try:
        import tensorflow as tf

        forward = _build_gradcam_forward(model)
        if forward is None:
            return None
        arr = np.asarray(prepare_image(image), dtype=np.float32)
        tensor = tf.convert_to_tensor(arr[None, ...])
        with tf.GradientTape() as tape:
            conv_outputs, logits = forward(tensor)
            score = logits[:, class_index]
        grads = tape.gradient(score, conv_outputs)
        if grads is None:
            return None
        weights = tf.reduce_mean(grads, axis=(0, 1))
        cam = tf.reduce_sum(conv_outputs[0] * weights, axis=-1)
        cam = tf.nn.relu(cam).numpy()
        if float(cam.max()) <= 1e-8:
            return None
        cam = cam / float(cam.max())
        cam_img = Image.fromarray(np.uint8(cam * 255)).resize(
            (IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.BICUBIC
        )
        cam_np = np.asarray(cam_img, dtype=np.float32) / 255.0
        heat = _colorize(cam_np)
        base = np.asarray(prepare_image(image).resize((480, 480), Image.Resampling.LANCZOS)).astype(
            np.float32
        )
        heat = np.asarray(
            Image.fromarray(np.uint8(heat * 255)).resize((480, 480), Image.Resampling.BICUBIC),
            dtype=np.float32,
        )
        cam_mask = np.asarray(
            cam_img.resize((480, 480), Image.Resampling.BICUBIC), dtype=np.float32
        )[..., None] / 255.0
        overlay = np.clip(base * (0.50 + 0.20 * (1 - cam_mask)) + heat * 0.50, 0, 255)
        return Image.fromarray(np.uint8(overlay))
    except Exception:
        return None


def _patch_keras_windows_h5_paths() -> None:
    """Normalize Windows backslashes in Keras 2.15 HDF5 weight lookups."""
    try:
        from keras.src.saving import saving_lib

        h5_store = saving_lib.H5IOStore
        if getattr(h5_store.get, "_agrocare_posix_patched", False):
            return
        orig_get = h5_store.get

        def _posix_get(self, path):
            if isinstance(path, str):
                path = path.replace("\\", "/")
            return orig_get(self, path)

        _posix_get._agrocare_posix_patched = True
        h5_store.get = _posix_get
    except Exception:
        pass


class Predictor:
    """Lazy, thread-safe wrapper around the exported Keras model."""

    def __init__(
        self,
        model_path: Path,
        class_names_path: Path,
        classes_path: Path,
        metadata_path: Path,
        confidence_threshold: float = 0.60,
        margin_threshold: float = 0.15,
    ) -> None:
        self.model_path = Path(model_path)
        self.class_names_path = Path(class_names_path)
        self.classes_path = Path(classes_path)
        self.metadata_path = Path(metadata_path)
        self.confidence_threshold = confidence_threshold
        self.margin_threshold = margin_threshold
        self.model = None
        self.metadata: dict[str, Any] = {}
        self.class_names: list[str] = []
        self.classes: list[dict[str, Any]] = []
        self.error: str | None = None
        self._lock = threading.Lock()
        self._load_attempted = False

    @property
    def available(self) -> bool:
        self.load()
        return self.model is not None

    def load(self) -> None:
        if self._load_attempted:
            return
        with self._lock:
            if self._load_attempted:
                return
            self._load_attempted = True
            try:
                import tensorflow as tf

                self.class_names = json.loads(
                    self.class_names_path.read_text(encoding="utf-8")
                )
                self.classes = json.loads(self.classes_path.read_text(encoding="utf-8"))
                self.metadata = json.loads(
                    self.metadata_path.read_text(encoding="utf-8")
                )
                _patch_keras_windows_h5_paths()
                self.model = tf.keras.models.load_model(str(self.model_path))
                self.temperature = float(self.metadata.get("temperature", 1.0))
                self.confidence_threshold = float(
                    self.metadata.get("confidence_threshold", self.confidence_threshold)
                )
                self.margin_threshold = float(
                    self.metadata.get("margin_threshold", self.margin_threshold)
                )
            except Exception as exc:  # pragma: no cover - depends on local model files
                self.error = str(exc)
                self.model = None

    def _softmax(self, logits: np.ndarray) -> np.ndarray:
        scaled = np.asarray(logits, dtype=np.float64).reshape(-1) / max(
            getattr(self, "temperature", 1.0), 1e-6
        )
        scaled -= scaled.max()
        exp = np.exp(scaled)
        return exp / exp.sum()

    def predict(self, image: Image.Image, explain: bool = True) -> dict[str, Any]:
        self.load()
        if self.model is None:
            raise RuntimeError(self.error or "Model unavailable")

        quality = assess_quality(image)
        arr = np.asarray(prepare_image(image), dtype=np.float32)
        with self._lock:
            logits = self.model.predict(arr[None, ...], verbose=0)
            probs = self._softmax(logits)
            order = np.argsort(probs)[::-1]
            top_indices = [int(i) for i in order[:5]]
            predictions = []
            for idx in top_indices:
                class_id = self.class_names[idx]
                meta = next((c for c in self.classes if c["id"] == class_id), None) or {}
                predictions.append(
                    {
                        "class_id": class_id,
                        "label": self._display_label(class_id, meta),
                        "confidence": float(probs[idx]),
                        "crop": meta.get("crop", ""),
                        "disease": meta.get("disease", ""),
                        "healthy": bool(meta.get("healthy", False)),
                        "supported": bool(meta.get("supported", True)),
                    }
                )

            top = predictions[0]
            reasons: list[str] = []
            if not top["supported"]:
                reasons.append("unsupported")
            else:
                if top["confidence"] < self.confidence_threshold:
                    reasons.append("low_confidence")
                if len(predictions) > 1 and (
                    top["confidence"] - predictions[1]["confidence"]
                ) < self.margin_threshold:
                    reasons.append("close_call")
                if quality["status"] == "poor":
                    reasons.append("image_quality")

            cam = None
            if explain and top["supported"]:
                cam = make_gradcam_overlay(self.model, image, top_indices[0])

        return {
            "class_id": top["class_id"],
            "label": top["label"],
            "confidence": top["confidence"],
            "uncertain": bool(reasons),
            "reasons": reasons,
            "top_predictions": predictions,
            "crop": top["crop"],
            "disease": top["disease"],
            "healthy": top["healthy"],
            "supported": top["supported"],
            "quality": quality,
            "gradcam": cam,
            "temperature": getattr(self, "temperature", 1.0),
        }

    @staticmethod
    def _display_label(class_id: str, meta: dict[str, Any]) -> str:
        if class_id == "unsupported":
            return "Not a supported plant leaf"
        crop = meta.get("crop", "")
        disease = meta.get("disease", "")
        if meta.get("healthy"):
            return f"{crop} — healthy"
        return f"{crop} — {disease}"

    def model_card(self) -> dict[str, Any]:
        self.load()
        return {
            "available": self.model is not None,
            "error": self.error,
            "metadata": self.metadata,
            "class_count": len(self.class_names),
            "supported_count": sum(1 for c in self.classes if c.get("supported", True)),
        }
