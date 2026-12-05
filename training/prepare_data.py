"""Create a reproducible, class-balanced train/validation/test split.

Run from the project root:
    python training/prepare_data.py
"""
from __future__ import annotations

import csv
import json
import random
import shutil
from collections import Counter, defaultdict
from pathlib import Path

from common import (
    CLASS_NAMES_PATH,
    EXCLUDED_CLASSES,
    MANIFEST_PATH,
    MODEL_DIR,
    PROJECT_ROOT,
    RAW_DIR,
    SEED,
    pretty_label,
    slugify_class,
)

VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def allocate(n: int) -> tuple[int, int, int]:
    """Return (train, val, test) sizes, keeping every class represented."""
    if n >= 350:
        return n - 110, 50, 60
    if n >= 200:
        return n - 75, 35, 40
    if n >= 100:
        return n - 45, 20, 25
    test = max(8, n // 5)
    val = max(8, n // 6)
    train = n - test - val
    if train < 8:
        test, val = max(4, n // 6), max(4, n // 6)
        train = n - test - val
    return train, val, test


def main() -> None:
    if not RAW_DIR.exists():
        raise SystemExit(
            f"Dataset not found at {RAW_DIR}. See README.md for the download command."
        )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    folders = sorted(p for p in RAW_DIR.iterdir() if p.is_dir())
    folders = [p for p in folders if p.name not in EXCLUDED_CLASSES]

    rows: list[dict[str, str]] = []
    classes: list[dict] = []
    counts: dict[str, Counter] = defaultdict(Counter)

    for folder in folders:
        class_id = slugify_class(folder.name)
        files = sorted(
            p for p in folder.iterdir() if p.suffix.lower() in VALID_EXTENSIONS
        )
        rng.shuffle(files)
        n_train, n_val, n_test = allocate(len(files))
        split_files = {
            "train": files[:n_train],
            "val": files[n_train : n_train + n_val],
            "test": files[n_train + n_val : n_train + n_val + n_test],
        }
        for split, split_paths in split_files.items():
            for path in split_paths:
                rows.append(
                    {
                        "path": str(path.relative_to(PROJECT_ROOT)),
                        "class_id": class_id,
                        "label": pretty_label(folder.name),
                        "split": split,
                    }
                )
                counts[split][class_id] += 1

        classes.append(
            {
                "id": class_id,
                "label": pretty_label(folder.name),
                "crop": (
                    "Unsupported"
                    if folder.name == "Background_without_leaves"
                    else folder.name.partition("___")[0].replace("_", " ").replace(",", "")
                ),
                "disease": (
                    "Not a supported leaf"
                    if folder.name == "Background_without_leaves"
                    else folder.name.partition("___")[2].replace("_", " ")
                ),
                "healthy": (
                    False
                    if folder.name == "Background_without_leaves"
                    else folder.name.partition("___")[2].lower() == "healthy"
                ),
                "supported": folder.name != "Background_without_leaves",
                "source_folder": folder.name,
                "images": len(files),
            }
        )

    class_ids = [c["id"] for c in classes]
    if len(set(class_ids)) != len(class_ids):
        raise SystemExit("Class id collision detected; check slugify_class().")

    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    with MANIFEST_PATH.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["path", "class_id", "label", "split"])
        writer.writeheader()
        writer.writerows(rows)

    (MODEL_DIR / "class_names.json").write_text(
        json.dumps(class_ids, indent=2) + "\n", encoding="utf-8"
    )
    (MODEL_DIR / "classes.json").write_text(
        json.dumps(classes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    # Copy a few held-out test images for the in-app demo gallery.
    samples_dir = PROJECT_ROOT / "app" / "static" / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)
    preferred = [
        "Tomato___Late_blight",
        "Tomato___healthy",
        "Potato___Early_blight",
        "Apple___Apple_scab",
        "Corn___Common_rust",
        "Grape___Black_rot",
        "Pepper,_bell___Bacterial_spot",
        "Strawberry___Leaf_scorch",
        "Background_without_leaves",
    ]
    by_folder = {p.name: p for p in folders}
    for folder_name in preferred:
        folder = by_folder.get(folder_name)
        if not folder:
            continue
        files = sorted(p for p in folder.iterdir() if p.suffix.lower() in VALID_EXTENSIONS)
        if not files:
            continue
        chosen = files[-1]
        target = samples_dir / f"{slugify_class(folder_name)}{chosen.suffix.lower()}"
        shutil.copyfile(chosen, target)

    print(f"Prepared {len(rows)} images across {len(classes)} classes.")
    print(f"  train: {sum(counts['train'].values())}")
    print(f"  val:   {sum(counts['val'].values())}")
    print(f"  test:  {sum(counts['test'].values())}")
    print(f"Manifest: {MANIFEST_PATH}")
    print(f"Classes:  {MODEL_DIR / 'classes.json'}")


if __name__ == "__main__":
    main()
