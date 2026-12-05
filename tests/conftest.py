"""Shared pytest fixtures."""
from __future__ import annotations

from pathlib import Path

import pytest

from app import create_app, db

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def app(tmp_path_factory):
    config = {
        "TESTING": True,
        "SECRET_KEY": "test-secret",
        "DATABASE": tmp_path_factory.mktemp("db") / "agrocare-test.sqlite3",
        "UPLOAD_FOLDER": tmp_path_factory.mktemp("uploads"),
        "CSRF_ENABLED": False,
        "RATE_LIMIT_PER_HOUR": 1000,
        "MODEL_PATH": ROOT / "model" / "agrocare_model.keras",
        "CLASS_NAMES_PATH": ROOT / "model" / "class_names.json",
        "CLASSES_PATH": ROOT / "model" / "classes.json",
        "METADATA_PATH": ROOT / "model" / "metadata.json",
        "KNOWLEDGE_PATH": ROOT / "data" / "knowledge_base.json",
        "SAMPLE_DIR": ROOT / "app" / "static" / "samples",
    }
    application = create_app(config)
    with application.app_context():
        db.init_db()
    yield application


@pytest.fixture()
def client(app):
    with app.test_client() as test_client:
        yield test_client


@pytest.fixture(scope="session")
def sample_image_bytes():
    return (ROOT / "app" / "static" / "samples" / "tomato_late_blight.jpg").read_bytes()


@pytest.fixture(scope="session")
def unsupported_image_bytes():
    return (ROOT / "app" / "static" / "samples" / "unsupported.jpg").read_bytes()
