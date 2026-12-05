"""Application configuration with safe demo defaults and environment overrides."""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]

try:  # optional: load .env for `python run.py` as well as `flask run`
    from dotenv import load_dotenv

    load_dotenv(BASE_DIR / ".env")
except ImportError:  # pragma: no cover - dependency is listed in requirements.txt
    pass


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-this-secret")
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_UPLOAD_MB", "8")) * 1024 * 1024
    UPLOAD_FOLDER = Path(os.environ.get("UPLOAD_FOLDER", BASE_DIR / "app" / "static" / "uploads"))
    DATABASE = Path(os.environ.get("DATABASE_PATH", BASE_DIR / "instance" / "agrocare.sqlite3"))
    MODEL_PATH = Path(os.environ.get("MODEL_PATH", BASE_DIR / "model" / "agrocare_model.keras"))
    CLASS_NAMES_PATH = Path(os.environ.get("CLASS_NAMES_PATH", BASE_DIR / "model" / "class_names.json"))
    CLASSES_PATH = Path(os.environ.get("CLASSES_PATH", BASE_DIR / "model" / "classes.json"))
    METADATA_PATH = Path(os.environ.get("METADATA_PATH", BASE_DIR / "model" / "metadata.json"))
    KNOWLEDGE_PATH = Path(os.environ.get("KNOWLEDGE_PATH", BASE_DIR / "data" / "knowledge_base.json"))
    FIELD_METRICS_PATH = Path(
        os.environ.get(
            "FIELD_METRICS_PATH", BASE_DIR / "model" / "field_eval_plantdoc.json"
        )
    )
    SAMPLE_DIR = BASE_DIR / "app" / "static" / "samples"

    CONFIDENCE_THRESHOLD = float(os.environ.get("CONFIDENCE_THRESHOLD", "0.60"))
    MARGIN_THRESHOLD = float(os.environ.get("MARGIN_THRESHOLD", "0.15"))
    RATE_LIMIT_PER_HOUR = int(os.environ.get("RATE_LIMIT_PER_HOUR", "40"))
    CSRF_ENABLED = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = os.environ.get("SESSION_COOKIE_SECURE", "0") == "1"
    PREFERRED_URL_SCHEME = "https" if SESSION_COOKIE_SECURE else "http"
    JSON_AS_ASCII = False
    TEMPLATES_AUTO_RELOAD = os.environ.get("FLASK_ENV") == "development"


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    CSRF_ENABLED = False
    RATE_LIMIT_PER_HOUR = 1000
    DATABASE = Path("/tmp/agrocare-test.sqlite3")
    UPLOAD_FOLDER = Path("/tmp/agrocare-test-uploads")
