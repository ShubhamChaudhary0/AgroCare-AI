"""Human-facing pages and screening flow."""
from __future__ import annotations


def test_home_page_renders(client):
    response = client.get("/")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "AgroCare AI" in body
    assert "Start a leaf check" in body
    assert "Try a sample" in body
    assert "AI-assisted crop health screening" not in body
    assert 'class="secure-chip"' not in body
    assert "Plant disease prediction system based on deep learning" in body
    assert "text/html" in response.content_type


def test_library_lists_all_supported_classes(client):
    response = client.get("/library")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert body.count('class="disease-card ') == 38
    assert "Tomato" in body


def test_library_search_filters_results(client):
    response = client.get("/library?q=blight&status=diseased")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "Late blight" in body
    assert "Apple scab" not in body


def test_disease_detail_has_bilingual_guidance(client):
    response = client.get("/library/tomato_late_blight")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "Late blight" in body
    assert "Symptoms" in body
    assert "Treatment" in body
    assert "Prevention" in body
    assert "पिछेती झुलसा" in body


def test_healthy_class_page(client):
    response = client.get("/library/tomato_healthy")
    assert response.status_code == 200
    assert "healthy" in response.get_data(as_text=True).lower()


def test_about_and_privacy_pages(client):
    about = client.get("/about")
    assert about.status_code == 200
    body = about.get_data(as_text=True)
    assert "MobileNetV2" in body
    assert "<strong>AgroCare AI is a plant disease prediction system based on deep learning.</strong>" in body
    assert "Field-image stress test" in body
    assert "16.96%" in body or "17.0%" in body

    privacy = client.get("/privacy")
    assert privacy.status_code == 200
    assert "anonymous" in privacy.get_data(as_text=True).lower()


def test_language_switch_and_translated_library(client):
    switch = client.get("/language/hi?next=/library")
    assert switch.status_code == 302
    assert switch.headers["Location"].endswith("/library")

    response = client.get("/library")
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "रोग और स्वास्थ्य पुस्तकालय" in body
    assert 'lang="hi"' in body


def test_language_switch_rejects_external_redirect(client):
    response = client.get("/language/hi?next=//evil.example")
    assert response.status_code == 302
    assert "evil.example" not in response.headers["Location"]


def test_unknown_page_returns_styled_404(client):
    response = client.get("/missing-page")
    assert response.status_code == 404
    assert "404" in response.get_data(as_text=True)


def test_sample_screening_creates_result_and_history(client):
    response = client.post(
        "/diagnose/sample",
        data={"sample": "tomato_late_blight.jpg"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    result_url = response.headers["Location"]
    assert result_url.startswith("/result/")

    result = client.get(result_url)
    assert result.status_code == 200
    body = result.get_data(as_text=True)
    assert "Late blight" in body
    assert "confidence" in body.lower()
    assert "Where the model looked" in body
    assert 'data-tab-panel="symptoms"' in body
    assert 'data-tab-panel="treatment"' in body
    assert 'data-tab-panel="prevention"' in body

    history = client.get("/history")
    assert history.status_code == 200
    assert "Late blight" in history.get_data(as_text=True)


def test_unsupported_sample_is_rejected_with_guidance(client):
    response = client.post(
        "/diagnose/sample",
        data={"sample": "unsupported.jpg"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert "Not a supported plant leaf" in body
    assert "photo" in body.lower()


def test_sample_path_traversal_is_blocked(client):
    response = client.post(
        "/diagnose/sample",
        data={"sample": "../../app/config.py"},
        follow_redirects=False,
    )
    assert response.status_code == 404


def test_delete_and_clear_history(client):
    client.post("/diagnose/sample", data={"sample": "apple_scab.jpg"})
    scans = client.get("/api/history").get_json()["scans"]
    assert scans
    scan_id = scans[0]["scan_id"]

    deleted = client.post(f"/history/{scan_id}/delete", follow_redirects=False)
    assert deleted.status_code == 302
    remaining = client.get("/api/history").get_json()["scans"]
    assert all(item["scan_id"] != scan_id for item in remaining)

    cleared = client.post("/history/clear", follow_redirects=False)
    assert cleared.status_code == 302
    assert client.get("/api/history").get_json()["count"] == 0
