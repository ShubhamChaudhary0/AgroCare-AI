"""Shared helpers for dataset preparation, training and evaluation."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw" / "Plant_leave_diseases_dataset_without_augmentation"
MODEL_DIR = PROJECT_ROOT / "model"
MANIFEST_PATH = DATA_DIR / "dataset_manifest.csv"
CLASS_NAMES_PATH = MODEL_DIR / "class_names.json"
METADATA_PATH = MODEL_DIR / "metadata.json"

IMAGE_SIZE = 160
SEED = 42
EXCLUDED_CLASSES: set[str] = set()


CLASS_ID_OVERRIDES = {
    "Apple___Apple_scab": "apple_scab",
    "Apple___Black_rot": "apple_black_rot",
    "Apple___Cedar_apple_rust": "apple_cedar_apple_rust",
    "Apple___healthy": "apple_healthy",
    "Blueberry___healthy": "blueberry_healthy",
    "Cherry___Powdery_mildew": "cherry_powdery_mildew",
    "Cherry___healthy": "cherry_healthy",
    "Corn___Cercospora_leaf_spot Gray_leaf_spot": "corn_cercospora_leaf_spot",
    "Corn___Common_rust": "corn_common_rust",
    "Corn___Northern_Leaf_Blight": "corn_northern_leaf_blight",
    "Corn___healthy": "corn_healthy",
    "Grape___Black_rot": "grape_black_rot",
    "Grape___Esca_(Black_Measles)": "grape_esca_black_measles",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": "grape_leaf_blight",
    "Grape___healthy": "grape_healthy",
    "Orange___Haunglongbing_(Citrus_greening)": "orange_huanglongbing",
    "Peach___Bacterial_spot": "peach_bacterial_spot",
    "Peach___healthy": "peach_healthy",
    "Pepper,_bell___Bacterial_spot": "pepper_bell_bacterial_spot",
    "Pepper,_bell___healthy": "pepper_bell_healthy",
    "Potato___Early_blight": "potato_early_blight",
    "Potato___Late_blight": "potato_late_blight",
    "Potato___healthy": "potato_healthy",
    "Raspberry___healthy": "raspberry_healthy",
    "Soybean___healthy": "soybean_healthy",
    "Squash___Powdery_mildew": "squash_powdery_mildew",
    "Strawberry___Leaf_scorch": "strawberry_leaf_scorch",
    "Strawberry___healthy": "strawberry_healthy",
    "Tomato___Bacterial_spot": "tomato_bacterial_spot",
    "Tomato___Early_blight": "tomato_early_blight",
    "Tomato___Late_blight": "tomato_late_blight",
    "Tomato___Leaf_Mold": "tomato_leaf_mold",
    "Tomato___Septoria_leaf_spot": "tomato_septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite": "tomato_spider_mites",
    "Tomato___Target_Spot": "tomato_target_spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "tomato_yellow_leaf_curl_virus",
    "Tomato___Tomato_mosaic_virus": "tomato_mosaic_virus",
    "Tomato___healthy": "tomato_healthy",
    "Background_without_leaves": "unsupported",
}


def slugify_class(folder_name: str) -> str:
    """Turn a PlantVillage folder name into a stable, URL-safe class id."""
    if folder_name in CLASS_ID_OVERRIDES:
        return CLASS_ID_OVERRIDES[folder_name]
    value = folder_name.replace(",", "").replace("(", "").replace(")", "")
    value = value.replace("___", " ").replace("_", " ")
    value = re.sub(r"[^a-zA-Z0-9]+", "_", value).strip("_").lower()
    return value


def pretty_label(folder_name: str) -> str:
    if folder_name == "Background_without_leaves":
        return "Not a supported plant leaf"
    crop, _, disease = folder_name.partition("___")
    crop = crop.replace("_", " ").replace(",", "").strip()
    disease = disease.replace("_", " ").strip()
    if disease.lower() == "healthy":
        return f"{crop} — healthy"
    disease = disease.replace("  ", " ")
    return f"{crop} — {disease}"


def load_class_names() -> list[str]:
    return json.loads(CLASS_NAMES_PATH.read_text(encoding="utf-8"))


def softmax(logits: np.ndarray, temperature: float = 1.0) -> np.ndarray:
    scaled = np.asarray(logits, dtype=np.float64) / max(float(temperature), 1e-6)
    scaled = scaled - np.max(scaled, axis=-1, keepdims=True)
    exp = np.exp(scaled)
    return exp / np.sum(exp, axis=-1, keepdims=True)


def read_metadata() -> dict:
    return json.loads(METADATA_PATH.read_text(encoding="utf-8"))


def set_reproducible(seed: int = SEED) -> None:
    import random

    import tensorflow as tf

    random.seed(seed)
    np.random.seed(seed)
    tf.random.set_seed(seed)
    tf.keras.utils.set_random_seed(seed)
