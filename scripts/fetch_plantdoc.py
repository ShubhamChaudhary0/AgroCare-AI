"""Download the PlantDoc *test* split for an external field-image evaluation.

PlantDoc (Singh et al., CODS-COMAD 2020) contains real-world, in-field leaf
photos rather than the lab-style PlantVillage images used for training.  Only
the 236 test images whose folders map cleanly onto AgroCare's 38 supported
classes are downloaded.

Usage:
    python scripts/fetch_plantdoc.py
    python scripts/fetch_plantdoc.py --limit 5   # quick check
"""
from __future__ import annotations

import argparse
import csv
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DEST = PROJECT_ROOT / "data" / "external" / "plantdoc"
TREE_URL = (
    "https://api.github.com/repos/pratikkayal/PlantDoc-Dataset/"
    "git/trees/master?recursive=1"
)
RAW_ROOT = (
    "https://raw.githubusercontent.com/pratikkayal/PlantDoc-Dataset/master/"
)

# PlantDoc folder -> AgroCare class id. Folders without a clean one-to-one
# mapping are deliberately skipped so the evaluation stays honest.
FOLDER_TO_CLASS = {
    "Apple Scab Leaf": "apple_scab",
    "Apple leaf": "apple_healthy",
    "Apple rust leaf": "apple_cedar_apple_rust",
    "Bell_pepper leaf spot": "pepper_bell_bacterial_spot",
    "Bell_pepper leaf": "pepper_bell_healthy",
    "Blueberry leaf": "blueberry_healthy",
    "Cherry leaf": "cherry_healthy",
    "Corn Gray leaf spot": "corn_cercospora_leaf_spot",
    "Corn leaf blight": "corn_northern_leaf_blight",
    "Corn rust leaf": "corn_common_rust",
    "Peach leaf": "peach_healthy",
    "Potato leaf early blight": "potato_early_blight",
    "Potato leaf late blight": "potato_late_blight",
    "Raspberry leaf": "raspberry_healthy",
    "Soyabean leaf": "soybean_healthy",
    "Squash Powdery mildew leaf": "squash_powdery_mildew",
    "Strawberry leaf": "strawberry_healthy",
    "Tomato Early blight leaf": "tomato_early_blight",
    "Tomato Septoria leaf spot": "tomato_septoria_leaf_spot",
    "Tomato leaf bacterial spot": "tomato_bacterial_spot",
    "Tomato leaf late blight": "tomato_late_blight",
    "Tomato leaf mosaic virus": "tomato_mosaic_virus",
    "Tomato leaf yellow virus": "tomato_yellow_leaf_curl_virus",
    "Tomato leaf": "tomato_healthy",
    "Tomato mold leaf": "tomato_leaf_mold",
    "grape leaf black rot": "grape_black_rot",
    "grape leaf": "grape_healthy",
}


def _request(url: str, *, timeout: int = 60) -> bytes:
    request = urllib.request.Request(
        url, headers={"User-Agent": "AgroCare-AI-field-eval/1.0"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def list_test_files() -> list[dict]:
    payload = json.loads(_request(TREE_URL))
    files = []
    for item in payload.get("tree", []):
        if item.get("type") != "blob":
            continue
        parts = item["path"].split("/")
        if len(parts) < 3 or parts[0] != "test":
            continue
        folder = parts[1]
        class_id = FOLDER_TO_CLASS.get(folder)
        if class_id is None:
            continue
        files.append(
            {
                "path": item["path"],
                "folder": folder,
                "class_id": class_id,
                "name": parts[-1],
            }
        )
    return files


def download_one(item: dict, dest: Path, overwrite: bool) -> Path:
    target_dir = dest / item["class_id"]
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / item["name"]
    if target.exists() and not overwrite:
        return target
    url = RAW_ROOT + urllib.parse.quote(item["path"], safe="/")
    for attempt in range(4):
        try:
            target.write_bytes(_request(url))
            return target
        except (urllib.error.URLError, TimeoutError):
            if attempt == 3:
                raise
            time.sleep(1.5 * (attempt + 1))
    return target


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dest", type=Path, default=DEFAULT_DEST)
    parser.add_argument("--limit", type=int, default=0, help="Images per class")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    files = list_test_files()
    if args.limit:
        limited: list[dict] = []
        seen: dict[str, int] = {}
        for item in files:
            count = seen.get(item["class_id"], 0)
            if count >= args.limit:
                continue
            seen[item["class_id"]] = count + 1
            limited.append(item)
        files = limited

    if not files:
        raise SystemExit("No matching PlantDoc test files found.")

    args.dest.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {len(files)} field images to {args.dest} …")
    written = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(download_one, item, args.dest, args.overwrite): item
            for item in files
        }
        for index, future in enumerate(as_completed(futures), start=1):
            item = futures[future]
            try:
                path = future.result()
            except Exception as exc:  # pragma: no cover - network dependent
                print(f"  ! {item['path']}: {exc}")
                continue
            written.append(
                {
                    "path": str(path.relative_to(PROJECT_ROOT)),
                    "class_id": item["class_id"],
                    "source_folder": item["folder"],
                }
            )
            if index % 25 == 0 or index == len(files):
                print(f"  {index}/{len(files)}")

    manifest = args.dest / "manifest.csv"
    with manifest.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["path", "class_id", "source_folder"]
        )
        writer.writeheader()
        writer.writerows(sorted(written, key=lambda row: (row["class_id"], row["path"])))

    print(f"Saved {len(written)} images and {manifest}")


if __name__ == "__main__":
    main()
