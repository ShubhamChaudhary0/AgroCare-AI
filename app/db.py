"""Small SQLite data layer for anonymous scan history."""
from __future__ import annotations

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS scans (
    id TEXT PRIMARY KEY,
    visitor_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    original_name TEXT,
    image_path TEXT NOT NULL,
    gradcam_path TEXT,
    class_id TEXT NOT NULL,
    label TEXT NOT NULL,
    confidence REAL NOT NULL,
    uncertain INTEGER NOT NULL,
    reasons TEXT NOT NULL DEFAULT '[]',
    top_predictions TEXT NOT NULL DEFAULT '[]',
    quality TEXT NOT NULL DEFAULT '{}',
    lang TEXT NOT NULL DEFAULT 'en',
    feedback TEXT,
    feedback_note TEXT
);
CREATE INDEX IF NOT EXISTS idx_scans_visitor_created
    ON scans (visitor_id, created_at DESC);
"""


def get_db() -> sqlite3.Connection:
    if "db" not in g:
        database = Path(current_app.config["DATABASE"])
        database.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(database)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


def close_db(_error: BaseException | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    db = get_db()
    db.executescript(SCHEMA)
    db.commit()


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
    with app.app_context():
        init_db()


def _deserialize(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    item = dict(row)
    for key in ("reasons", "top_predictions", "quality"):
        try:
            item[key] = json.loads(item.get(key) or "{}") if key == "quality" else json.loads(item.get(key) or "[]")
        except (json.JSONDecodeError, TypeError):
            item[key] = {} if key == "quality" else []
    item["uncertain"] = bool(item["uncertain"])
    return item


def create_scan(
    *,
    visitor_id: str,
    original_name: str,
    image_path: str,
    gradcam_path: str | None,
    prediction: dict[str, Any],
    quality: dict[str, Any],
    lang: str,
) -> str:
    scan_id = uuid.uuid4().hex
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    top = [
        {
            "class_id": p["class_id"],
            "label": p["label"],
            "confidence": round(float(p["confidence"]), 6),
        }
        for p in prediction.get("top_predictions", [])
    ]
    get_db().execute(
        """
        INSERT INTO scans (
            id, visitor_id, created_at, original_name, image_path, gradcam_path,
            class_id, label, confidence, uncertain, reasons, top_predictions,
            quality, lang
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            scan_id,
            visitor_id,
            now,
            original_name[:255],
            image_path,
            gradcam_path,
            prediction["class_id"],
            prediction["label"],
            float(prediction["confidence"]),
            int(bool(prediction["uncertain"])),
            json.dumps(prediction.get("reasons", [])),
            json.dumps(top),
            json.dumps(quality),
            lang,
        ),
    )
    get_db().commit()
    return scan_id


def get_scan(scan_id: str, visitor_id: str) -> dict[str, Any] | None:
    row = get_db().execute(
        "SELECT * FROM scans WHERE id = ? AND visitor_id = ?", (scan_id, visitor_id)
    ).fetchone()
    return _deserialize(row)


def list_scans(visitor_id: str, limit: int = 40) -> list[dict[str, Any]]:
    rows = get_db().execute(
        "SELECT * FROM scans WHERE visitor_id = ? ORDER BY created_at DESC LIMIT ?",
        (visitor_id, limit),
    ).fetchall()
    return [_deserialize(row) for row in rows if row is not None]


def delete_scan(scan_id: str, visitor_id: str) -> bool:
    cursor = get_db().execute(
        "DELETE FROM scans WHERE id = ? AND visitor_id = ?", (scan_id, visitor_id)
    )
    get_db().commit()
    return cursor.rowcount > 0


def clear_scans(visitor_id: str) -> int:
    cursor = get_db().execute("DELETE FROM scans WHERE visitor_id = ?", (visitor_id,))
    get_db().commit()
    return cursor.rowcount


def set_feedback(scan_id: str, visitor_id: str, helpful: str, note: str = "") -> bool:
    if helpful not in {"yes", "no"}:
        return False
    cursor = get_db().execute(
        "UPDATE scans SET feedback = ?, feedback_note = ? WHERE id = ? AND visitor_id = ?",
        (helpful, note[:500], scan_id, visitor_id),
    )
    get_db().commit()
    return cursor.rowcount > 0


def scan_counts() -> dict[str, int]:
    row = get_db().execute(
        """
        SELECT COUNT(*) AS total,
               COALESCE(SUM(uncertain), 0) AS uncertain,
               COALESCE(SUM(CASE WHEN feedback = 'yes' THEN 1 ELSE 0 END), 0) AS helpful
        FROM scans
        """
    ).fetchone()
    return {key: int(row[key]) for key in ("total", "uncertain", "helpful")}
