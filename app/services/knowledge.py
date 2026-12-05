"""Curated disease knowledge base, loaded once at application start-up."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class KnowledgeBase:
    def __init__(self, kb_path: Path, classes_path: Path) -> None:
        payload = json.loads(Path(kb_path).read_text(encoding="utf-8"))
        self.meta = {k: v for k, v in payload.items() if k != "diseases"}
        self._items: list[dict[str, Any]] = payload["diseases"]
        self._by_id = {item["id"]: item for item in self._items}
        if len(self._by_id) != len(self._items):
            raise ValueError("Duplicate disease ids in knowledge base")
        self.classes = json.loads(Path(classes_path).read_text(encoding="utf-8"))
        self._class_by_id = {item["id"]: item for item in self.classes}
        missing = sorted(set(self._by_id) - set(self._class_by_id))
        if missing:
            raise ValueError(f"Knowledge base ids not present in model classes: {missing}")

    def all(self) -> list[dict[str, Any]]:
        return list(self._items)

    def get(self, disease_id: str) -> dict[str, Any] | None:
        return self._by_id.get(disease_id)

    def class_meta(self, class_id: str) -> dict[str, Any] | None:
        return self._class_by_id.get(class_id)

    def supported_classes(self) -> list[dict[str, Any]]:
        return [c for c in self.classes if c.get("supported", True)]

    def crops(self) -> list[dict[str, Any]]:
        seen: dict[str, dict[str, Any]] = {}
        for item in self._items:
            crop = item["crop"]
            if crop not in seen:
                seen[crop] = {
                    "name": crop,
                    "name_hi": item["crop_hi"],
                    "count": 0,
                    "disease_count": 0,
                }
            seen[crop]["count"] += 1
            if not item["healthy"]:
                seen[crop]["disease_count"] += 1
        return sorted(seen.values(), key=lambda c: c["name"].lower())

    def search(
        self,
        query: str = "",
        crop: str = "",
        status: str = "",
    ) -> list[dict[str, Any]]:
        query = query.strip().lower()
        results = []
        for item in self._items:
            if crop and item["crop"].lower() != crop.lower():
                continue
            if status == "healthy" and not item["healthy"]:
                continue
            if status == "diseased" and item["healthy"]:
                continue
            haystack = " ".join(
                [
                    item["crop"],
                    item["disease"],
                    item.get("crop_hi", ""),
                    item.get("disease_hi", ""),
                    item.get("category", ""),
                    " ".join(item.get("symptoms", [])),
                    " ".join(item.get("symptoms_hi", [])),
                ]
            ).lower()
            if query and query not in haystack:
                continue
            results.append(item)
        return results

    def stats(self) -> dict[str, int]:
        return {
            "classes": len(self.supported_classes()),
            "crops": len(self.crops()),
            "diseases": sum(1 for item in self._items if not item["healthy"]),
            "healthy": sum(1 for item in self._items if item["healthy"]),
        }

    @staticmethod
    def localized(item: dict[str, Any], field: str, lang: str = "en") -> Any:
        if lang == "hi":
            return item.get(f"{field}_hi") or item.get(field) or ""
        return item.get(field) or ""
