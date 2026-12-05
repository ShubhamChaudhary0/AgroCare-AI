"""Evaluate the exported model on an external, folder-labelled field dataset.

Expected layout (as produced by scripts/fetch_plantdoc.py):

    data/external/plantdoc/
        apple_scab/*.jpg
        tomato_late_blight/*.jpg
        manifest.csv

The script reports clean top-1 accuracy, coverage/selective accuracy under the
app's uncertainty gates, unsupported predictions and per-class results.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.ml.predictor import Predictor, open_image  # noqa: E402

DEFAULT_DATA = PROJECT_ROOT / "data" / "external" / "plantdoc"
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def load_rows(data_dir: Path) -> list[dict[str, str]]:
    manifest = data_dir / "manifest.csv"
    if manifest.exists():
        with manifest.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        resolved = []
        for row in rows:
            path = PROJECT_ROOT / row["path"]
            if path.exists():
                resolved.append({**row, "resolved_path": str(path)})
        if resolved:
            return resolved
    rows = []
    for path in sorted(data_dir.rglob("*")):
        if path.suffix.lower() not in VALID_EXTENSIONS:
            continue
        if path.parent == data_dir:
            continue
        rows.append(
            {
                "path": str(path.relative_to(PROJECT_ROOT)),
                "class_id": path.parent.name,
                "source_folder": path.parent.name,
                "resolved_path": str(path),
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument(
        "--output", type=Path, default=PROJECT_ROOT / "model" / "field_eval_plantdoc.json"
    )
    parser.add_argument("--predictions", type=Path, default=None)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    rows = load_rows(args.data)
    if args.limit:
        rows = rows[: args.limit]
    if not rows:
        raise SystemExit(f"No labelled images found under {args.data}")

    predictor = Predictor(
        PROJECT_ROOT / "model" / "agrocare_model.keras",
        PROJECT_ROOT / "model" / "class_names.json",
        PROJECT_ROOT / "model" / "classes.json",
        PROJECT_ROOT / "model" / "metadata.json",
    )
    if not predictor.available:
        raise SystemExit(f"Model unavailable: {predictor.error}")

    predictions = []
    for index, row in enumerate(rows, start=1):
        try:
            image = open_image(Path(row["resolved_path"]).read_bytes())
        except Exception as exc:  # unreadable / unsupported file
            print(f"  skip {row['path']}: {exc}")
            continue
        result = predictor.predict(image, explain=False)
        predictions.append(
            {
                "truth": row["class_id"],
                "source_folder": row.get("source_folder", ""),
                "path": row["path"],
                "prediction": result["class_id"],
                "confidence": round(float(result["confidence"]), 6),
                "uncertain": bool(result["uncertain"]),
                "reasons": result["reasons"],
                "supported": bool(result["supported"]),
                "correct": result["class_id"] == row["class_id"],
                "top3": [p["class_id"] for p in result["top_predictions"][:3]],
                "quality": result["quality"]["status"],
            }
        )
        if index % 40 == 0:
            print(f"  {index}/{len(rows)}")

    if not predictions:
        raise SystemExit("No images could be evaluated.")

    total = len(predictions)
    correct = sum(p["correct"] for p in predictions)
    confident = [p for p in predictions if not p["uncertain"]]
    selective_correct = sum(p["correct"] for p in confident)
    top3 = sum(p["truth"] in p["top3"] for p in predictions)
    supported = sum(p["supported"] for p in predictions)
    reason_counts = Counter(reason for p in predictions for reason in p["reasons"])

    per_class: dict[str, dict] = {}
    by_class = defaultdict(list)
    for item in predictions:
        by_class[item["truth"]].append(item)
    for class_id, items in sorted(by_class.items()):
        class_confident = [p for p in items if not p["uncertain"]]
        per_class[class_id] = {
            "n": len(items),
            "accuracy": round(sum(p["correct"] for p in items) / len(items), 4),
            "coverage": round(len(class_confident) / len(items), 4),
            "selective_accuracy": (
                round(sum(p["correct"] for p in class_confident) / len(class_confident), 4)
                if class_confident
                else None
            ),
            "mean_confidence": round(
                sum(p["confidence"] for p in items) / len(items), 4
            ),
        }

    confusion = Counter(
        (p["truth"], p["prediction"]) for p in predictions if not p["correct"]
    )
    summary = {
        "dataset": "PlantDoc test split (real-world field images)",
        "num_images": total,
        "num_classes": len(by_class),
        "accuracy": round(correct / total, 4),
        "top3_accuracy": round(top3 / total, 4),
        "coverage": round(len(confident) / total, 4),
        "selective_accuracy": round(selective_correct / max(len(confident), 1), 4),
        "uncertain_rate": round(1 - len(confident) / total, 4),
        "supported_prediction_rate": round(supported / total, 4),
        "mean_confidence": round(
            sum(p["confidence"] for p in predictions) / total, 4
        ),
        "uncertainty_reasons": dict(reason_counts),
        "per_class": per_class,
        "top_confusions": [
            {"truth": truth, "predicted": predicted, "count": count}
            for (truth, predicted), count in confusion.most_common(12)
        ],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({k: summary[k] for k in summary if k != "per_class"}, indent=2))

    pred_path = args.predictions or args.output.with_name(
        args.output.stem + "_predictions.csv"
    )
    with pred_path.open("w", newline="", encoding="utf-8") as handle:
        fields = [
            "truth",
            "prediction",
            "confidence",
            "uncertain",
            "supported",
            "correct",
            "quality",
            "reasons",
            "path",
        ]
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for item in predictions:
            writer.writerow({**item, "reasons": "|".join(item["reasons"])})
    print(f"\nWrote {args.output} and {pred_path}")


if __name__ == "__main__":
    main()
