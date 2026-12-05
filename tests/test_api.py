"""JSON API contract tests."""
from __future__ import annotations

import io


def test_health_and_model_info(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    payload = health.get_json()
    assert payload["status"] == "ok"
    assert payload["model_available"] is True
    assert payload["classes"] == 39
    assert payload["supported_classes"] == 38

    model = client.get("/api/model").get_json()
    assert model["available"] is True
    assert model["class_count"] == 39
    assert model["supported_count"] == 38
    assert model["metrics"]["supported_test"]["supported_accuracy"] > 0.9


def test_classes_endpoint(client):
    payload = client.get("/api/classes").get_json()
    assert payload["count"] == 38
    ids = {item["id"] for item in payload["classes"]}
    assert "tomato_late_blight" in ids
    assert "unsupported" not in ids


def test_disease_endpoints_are_bilingual(client):
    listing = client.get("/api/diseases?q=blight&lang=hi").get_json()
    assert listing["language"] == "hi"
    assert listing["count"] >= 1
    assert "disease_hi" not in listing["diseases"][0]
    assert "disease" in listing["diseases"][0]

    detail = client.get("/api/diseases/tomato_late_blight").get_json()
    assert detail["crop"] == "Tomato"
    assert detail["treatment"]
    assert detail["prevention"]

    hindi = client.get("/api/diseases/tomato_late_blight?lang=hi").get_json()
    assert hindi["crop"] == "टमाटर"
    assert hindi["crop"] != detail["crop"]


def test_unknown_disease_returns_json_404(client):
    response = client.get("/api/diseases/not-a-real-class")
    assert response.status_code == 404
    assert response.get_json()["error"] == "not_found"


def test_predict_requires_an_image(client):
    response = client.post("/api/predict", data={})
    assert response.status_code == 400
    assert response.get_json()["error"] == "missing_image"


def test_predict_rejects_corrupt_image(client):
    response = client.post(
        "/api/predict",
        data={"image": (io.BytesIO(b"not really an image"), "leaf.jpg")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 422
    assert response.get_json()["error"] == "file_corrupt"


def test_predict_returns_structured_screening_result(client, sample_image_bytes):
    response = client.post(
        "/api/predict",
        data={"image": (io.BytesIO(sample_image_bytes), "tomato.jpg")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["prediction"]["class_id"] == "tomato_late_blight"
    assert payload["prediction"]["supported"] is True
    assert 0.0 < payload["confidence"] <= 1.0
    assert len(payload["top_predictions"]) == 3
    assert payload["image_quality"]["status"] in {"good", "fair", "poor"}
    assert payload["guidance"]["treatment"]
    assert "not a guaranteed diagnosis" in payload["disclaimer"].lower()
    assert payload["result_url"].startswith("/result/")


def test_predict_flags_unsupported_image(client, unsupported_image_bytes):
    response = client.post(
        "/api/predict",
        data={"image": (io.BytesIO(unsupported_image_bytes), "background.jpg")},
        content_type="multipart/form-data",
    )
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["prediction"]["supported"] is False
    assert payload["uncertain"] is True
    assert "unsupported" in payload["uncertainty_reasons"]
    assert payload["guidance"] is None


def test_api_history_tracks_scan(client, sample_image_bytes):
    before = client.get("/api/history").get_json()["count"]
    client.post(
        "/api/predict",
        data={"image": (io.BytesIO(sample_image_bytes), "tomato.jpg")},
        content_type="multipart/form-data",
    )
    after = client.get("/api/history").get_json()
    assert after["count"] == before + 1
    assert after["scans"][0]["class_id"] == "tomato_late_blight"
