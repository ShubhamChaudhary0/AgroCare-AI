"""CSRF, headers and upload safety checks."""
from __future__ import annotations

import io
from pathlib import Path

import pytest

from app import create_app, db

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def secure_app(tmp_path):
    config = {
        "TESTING": True,
        "SECRET_KEY": "csrf-test",
        "DATABASE": tmp_path / "secure.sqlite3",
        "UPLOAD_FOLDER": tmp_path / "uploads",
        "CSRF_ENABLED": True,
        "RATE_LIMIT_PER_HOUR": 1000,
    }
    application = create_app(config)
    with application.app_context():
        db.init_db()
    return application


def test_csrf_blocks_state_change_without_token(secure_app):
    client = secure_app.test_client()
    client.get("/")
    response = client.post("/history/clear", follow_redirects=False)
    assert response.status_code == 400
    assert "session expired" in response.get_data(as_text=True).lower()


def test_csrf_allows_state_change_with_token(secure_app):
    client = secure_app.test_client()
    client.get("/")
    with client.session_transaction() as session:
        token = session["csrf_token"]
    response = client.post(
        "/history/clear",
        data={"csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 302


def test_api_is_exempt_from_csrf_but_still_validates_input(secure_app):
    client = secure_app.test_client()
    client.get("/")
    response = client.post(
        "/api/predict",
        data={"image": (io.BytesIO(b"broken"), "leaf.jpg")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 422
    assert response.is_json


def test_security_headers(secure_app):
    response = secure_app.test_client().get("/")
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert "frame-ancestors 'none'" in response.headers["Content-Security-Policy"]
    assert "script-src 'self'" in response.headers["Content-Security-Policy"]


def test_upload_limit_is_configured(secure_app):
    assert secure_app.config["MAX_CONTENT_LENGTH"] == 8 * 1024 * 1024


def test_oversized_upload_returns_413(secure_app):
    client = secure_app.test_client()
    client.get("/")
    with client.session_transaction() as session:
        token = session["csrf_token"]
    payload = {
        "csrf_token": token,
        "image": (io.BytesIO(b"x" * (9 * 1024 * 1024)), "big.jpg"),
    }
    response = client.post(
        "/diagnose",
        data=payload,
        content_type="multipart/form-data",
        follow_redirects=False,
    )
    assert response.status_code == 413
