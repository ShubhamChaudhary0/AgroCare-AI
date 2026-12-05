"""Knowledge-base integrity tests."""
from __future__ import annotations

import json
from pathlib import Path

from app.services.knowledge import KnowledgeBase

ROOT = Path(__file__).resolve().parents[1]
VALID_SEVERITY = {"none", "low", "moderate", "high", "very_high"}


def make_kb() -> KnowledgeBase:
    return KnowledgeBase(
        ROOT / "data" / "knowledge_base.json", ROOT / "model" / "classes.json"
    )


def test_knowledge_base_covers_every_supported_class():
    kb = make_kb()
    assert len(kb.all()) == 38
    assert len(kb.supported_classes()) == 38
    for item in kb.all():
        assert kb.class_meta(item["id"]) is not None
        assert kb.class_meta(item["id"])["supported"] is True


def test_every_entry_has_bilingual_guidance():
    kb = make_kb()
    for item in kb.all():
        for field in ("crop", "disease", "category"):
            assert item.get(field), (item["id"], field)
            assert item.get(f"{field}_hi"), (item["id"], f"{field}_hi")
        for field in ("symptoms", "treatment", "prevention"):
            assert isinstance(item[field], list) and item[field], (item["id"], field)
            assert isinstance(item[f"{field}_hi"], list) and item[f"{field}_hi"], (
                item["id"],
                f"{field}_hi",
            )
            assert len(item[field]) == len(item[f"{field}_hi"]), (item["id"], field)
        assert item["severity"] in VALID_SEVERITY
        assert isinstance(item["healthy"], bool)
        assert item["seek_help"]
        assert item["seek_help_hi"]


def test_crop_registry_and_search():
    kb = make_kb()
    crops = kb.crops()
    assert len(crops) == 14
    assert any(c["name"] == "Tomato" for c in crops)

    hits = kb.search(query="blight", status="diseased")
    assert hits and all(not item["healthy"] for item in hits)

    healthy = kb.search(status="healthy")
    assert healthy and all(item["healthy"] for item in healthy)


def test_localization_falls_back_to_english():
    kb = make_kb()
    item = kb.get("tomato_late_blight")
    assert KnowledgeBase.localized(item, "disease", "hi") != item["disease"]
    assert KnowledgeBase.localized(item, "disease", "en") == item["disease"]
    assert KnowledgeBase.localized({"crop": "Tomato"}, "crop", "hi") == "Tomato"


def test_classes_file_marks_only_background_as_unsupported():
    classes = json.loads((ROOT / "model" / "classes.json").read_text())
    assert len(classes) == 39
    unsupported = [c for c in classes if not c.get("supported", True)]
    assert len(unsupported) == 1
    assert unsupported[0]["id"] == "unsupported"
