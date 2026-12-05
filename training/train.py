"""Train the AgroCare AI image classifier with MobileNetV2 transfer learning.

The ImageNet backbone is frozen and used once to extract features. A compact
classification head is trained on those cached features, which makes training
practical on a CPU. The final exported model contains the backbone, so inference
is a single end-to-end call.

    python training/train.py
    python training/train.py --max-train-per-class 120   # faster smoke run
"""
from __future__ import annotations

import argparse
import json
import math
import time
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    log_loss,
)
from sklearn.utils.class_weight import compute_class_weight

from common import (
    IMAGE_SIZE,
    MANIFEST_PATH,
    METADATA_PATH,
    MODEL_DIR,
    PROJECT_ROOT,
    SEED,
    load_class_names,
    set_reproducible,
    softmax,
)

AUTOTUNE = tf.data.AUTOTUNE
BATCH_SIZE = 32
HEAD_BATCH_SIZE = 64


def decode_image(path: tf.Tensor) -> tf.Tensor:
    raw = tf.io.read_file(path)
    image = tf.io.decode_image(raw, channels=3, expand_animations=False)
    image = tf.image.resize(image, [IMAGE_SIZE, IMAGE_SIZE], method="bilinear")
    image.set_shape([IMAGE_SIZE, IMAGE_SIZE, 3])
    return tf.cast(image, tf.float32)


def make_image_dataset(paths: list[str], labels: list[int], training: bool = False):
    ds = tf.data.Dataset.from_tensor_slices((paths, labels))
    if training:
        ds = ds.shuffle(min(len(paths), 4096), seed=SEED, reshuffle_each_iteration=False)
    ds = ds.map(lambda p, y: (decode_image(p), y), num_parallel_calls=AUTOTUNE)
    return ds.batch(BATCH_SIZE).prefetch(AUTOTUNE)


def build_backbone() -> tf.keras.Model:
    base = tf.keras.applications.MobileNetV2(
        input_shape=(IMAGE_SIZE, IMAGE_SIZE, 3),
        include_top=False,
        weights="imagenet",
        pooling="avg",
    )
    inputs = tf.keras.Input(shape=(IMAGE_SIZE, IMAGE_SIZE, 3), name="raw_image")
    scaled = tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1.0, name="mobilenet_preprocess")(
        inputs
    )
    outputs = base(scaled)
    return tf.keras.Model(inputs, outputs, name="mobilenetv2_backbone")


def extract_features(
    backbone: tf.keras.Model, paths: list[str], labels: list[int]
) -> tuple[np.ndarray, np.ndarray]:
    ds = make_image_dataset(paths, labels)
    features = backbone.predict(ds, verbose=1, batch_size=BATCH_SIZE)
    return np.asarray(features, dtype=np.float32), np.asarray(labels, dtype=np.int64)


def build_head(num_classes: int) -> tf.keras.Model:
    inputs = tf.keras.Input(shape=(1280,), name="embedding")
    x = tf.keras.layers.BatchNormalization()(inputs)
    x = tf.keras.layers.Dense(
        512,
        activation="relu",
        kernel_regularizer=tf.keras.regularizers.l2(1e-4),
    )(x)
    x = tf.keras.layers.Dropout(0.35)(x)
    x = tf.keras.layers.Dense(
        192, activation="relu", kernel_regularizer=tf.keras.regularizers.l2(1e-4)
    )(x)
    x = tf.keras.layers.Dropout(0.2)(x)
    outputs = tf.keras.layers.Dense(num_classes, name="logits")(x)
    return tf.keras.Model(inputs, outputs, name="classifier_head")


def balanced_weights(labels: np.ndarray, num_classes: int) -> dict[int, float]:
    counts = Counter(labels.tolist())
    weights = {
        cls: math.sqrt(len(labels) / (num_classes * max(counts.get(cls, 1), 1)))
        for cls in range(num_classes)
    }
    mean = sum(weights.values()) / len(weights)
    return {k: v / mean for k, v in weights.items()}


def expected_calibration_error(probs: np.ndarray, labels: np.ndarray, bins: int = 10) -> float:
    confidences = probs.max(axis=1)
    predictions = probs.argmax(axis=1)
    correct = predictions == labels
    ece = 0.0
    edges = np.linspace(0.0, 1.0, bins + 1)
    for low, high in zip(edges[:-1], edges[1:]):
        mask = (confidences > low) & (confidences <= high)
        if mask.sum() == 0:
            continue
        acc = correct[mask].mean()
        conf = confidences[mask].mean()
        ece += (mask.sum() / len(labels)) * abs(acc - conf)
    return float(ece)


def tune_temperature(logits: np.ndarray, labels: np.ndarray) -> float:
    best_t, best_loss = 1.0, float("inf")
    for t in np.arange(0.4, 4.01, 0.05):
        loss = log_loss(labels, softmax(logits, t), labels=list(range(logits.shape[1])))
        if loss < best_loss:
            best_t, best_loss = float(t), float(loss)
    return best_t


def save_training_plot(history: dict, path: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
    ax1.plot(history["loss"], label="train", color="#1f5c3a")
    ax1.plot(history["val_loss"], label="validation", color="#e08e35")
    ax1.set_title("Loss")
    ax1.set_xlabel("Epoch")
    ax1.legend()
    ax2.plot(history["accuracy"], label="train", color="#1f5c3a")
    ax2.plot(history["val_accuracy"], label="validation", color="#e08e35")
    ax2.set_title("Accuracy")
    ax2.set_xlabel("Epoch")
    ax2.set_ylim(0, 1)
    ax2.legend()
    fig.suptitle("AgroCare AI — training history", fontweight="bold")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def save_confusion_matrix(
    labels: np.ndarray, predictions: np.ndarray, class_names: list[str], path: Path
) -> None:
    cm = confusion_matrix(labels, predictions, normalize="true")
    size = max(10, len(class_names) * 0.35)
    fig, ax = plt.subplots(figsize=(size, size))
    im = ax.imshow(cm, interpolation="nearest", cmap="Greens", vmin=0, vmax=1)
    ax.set_title("Normalised confusion matrix — held-out test set")
    ax.set_xlabel("Predicted class")
    ax.set_ylabel("True class")
    ax.set_xticks(range(len(class_names)))
    ax.set_yticks(range(len(class_names)))
    ax.set_xticklabels(class_names, rotation=90, fontsize=6)
    ax.set_yticklabels(class_names, fontsize=6)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def metrics_block(probs: np.ndarray, labels: np.ndarray) -> dict:
    predictions = probs.argmax(axis=1)
    top3 = np.argsort(probs, axis=1)[:, -3:]
    top3_accuracy = float(np.mean([y in row for y, row in zip(labels, top3)]))
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "macro_f1": float(f1_score(labels, predictions, average="macro")),
        "weighted_f1": float(f1_score(labels, predictions, average="weighted")),
        "top3_accuracy": top3_accuracy,
        "log_loss": float(log_loss(labels, probs, labels=list(range(probs.shape[1])))),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-train-per-class", type=int, default=0)
    parser.add_argument("--max-val-per-class", type=int, default=0)
    parser.add_argument("--max-test-per-class", type=int, default=0)
    parser.add_argument("--epochs", type=int, default=60)
    args = parser.parse_args()

    set_reproducible()
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    if not MANIFEST_PATH.exists():
        raise SystemExit("Missing dataset manifest. Run training/prepare_data.py first.")

    manifest = pd.read_csv(MANIFEST_PATH)
    class_names = load_class_names()
    class_to_index = {name: i for i, name in enumerate(class_names)}
    manifest["label_idx"] = manifest["class_id"].map(class_to_index)
    if manifest["label_idx"].isna().any():
        raise SystemExit("Manifest contains a class missing from class_names.json.")

    def cap_split(frame: pd.DataFrame, per_class: int) -> pd.DataFrame:
        if per_class <= 0:
            return frame.copy()
        return (
            frame.groupby("class_id", group_keys=False)
            .apply(lambda g: g.sample(min(len(g), per_class), random_state=SEED))
            .reset_index(drop=True)
        )

    train_df = cap_split(manifest[manifest.split == "train"], args.max_train_per_class)
    val_df = cap_split(manifest[manifest.split == "val"], args.max_val_per_class)
    test_df = cap_split(manifest[manifest.split == "test"], args.max_test_per_class)

    print(f"Train {len(train_df)} | Val {len(val_df)} | Test {len(test_df)}")
    print("Building MobileNetV2 backbone (ImageNet weights)…")
    backbone = build_backbone()

    started = time.time()
    train_x, train_y = extract_features(
        backbone, train_df["path"].tolist(), train_df["label_idx"].tolist()
    )
    val_x, val_y = extract_features(
        backbone, val_df["path"].tolist(), val_df["label_idx"].tolist()
    )
    test_x, test_y = extract_features(
        backbone, test_df["path"].tolist(), test_df["label_idx"].tolist()
    )
    print(f"Feature extraction took {(time.time() - started) / 60:.1f} min")

    head = build_head(len(class_names))
    head.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=1.5e-3),
        loss=tf.keras.losses.SparseCategoricalCrossentropy(from_logits=True),
        metrics=["accuracy"],
    )
    head.summary()

    checkpoint = MODEL_DIR / "head_best.keras"
    callbacks = [
        tf.keras.callbacks.ModelCheckpoint(
            str(checkpoint), monitor="val_accuracy", save_best_only=True, verbose=1
        ),
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss", patience=10, restore_best_weights=True, verbose=1
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=4, min_lr=1e-6, verbose=1
        ),
    ]
    history = head.fit(
        train_x,
        train_y,
        validation_data=(val_x, val_y),
        epochs=args.epochs,
        batch_size=HEAD_BATCH_SIZE,
        class_weight=balanced_weights(train_y, len(class_names)),
        callbacks=callbacks,
        verbose=2,
    )

    val_logits = head.predict(val_x, batch_size=HEAD_BATCH_SIZE, verbose=0)
    test_logits = head.predict(test_x, batch_size=HEAD_BATCH_SIZE, verbose=0)
    temperature = tune_temperature(val_logits, val_y)
    val_probs = softmax(val_logits, temperature)
    test_probs = softmax(test_logits, temperature)
    val_metrics = metrics_block(val_probs, val_y)
    test_metrics = metrics_block(test_probs, test_y)
    test_metrics["ece"] = expected_calibration_error(test_probs, test_y)
    test_metrics["temperature"] = temperature
    test_metrics["num_test_images"] = int(len(test_y))

    class_meta = json.loads((MODEL_DIR / "classes.json").read_text(encoding="utf-8"))
    supported_indices = [i for i, c in enumerate(class_meta) if c.get("supported", True)]
    unsupported_indices = [i for i, c in enumerate(class_meta) if not c.get("supported", True)]
    supported_metrics: dict = {}
    if unsupported_indices:
        unsupported_idx = unsupported_indices[0]
        crop_mask = test_y != unsupported_idx
        crop_y = test_y[crop_mask]
        crop_probs = test_probs[crop_mask]
        pred_supported = np.asarray(supported_indices)[crop_probs[:, supported_indices].argmax(axis=1)]
        pred_all = crop_probs.argmax(axis=1)
        supported_metrics = {
            "supported_accuracy": float((pred_supported == crop_y).mean()),
            "supported_macro_f1": float(
                f1_score(crop_y, pred_supported, labels=supported_indices, average="macro")
            ),
            "rejection_rate_on_supported_images": float((pred_all == unsupported_idx).mean()),
            "ood_recall_on_background_test": float(
                (test_probs[~crop_mask].argmax(axis=1) == unsupported_idx).mean()
            ),
            "num_supported_test_images": int(crop_mask.sum()),
            "num_background_test_images": int((~crop_mask).sum()),
        }

    report = classification_report(
        test_y,
        test_probs.argmax(axis=1),
        labels=list(range(len(class_names))),
        target_names=class_names,
        output_dict=True,
        zero_division=0,
    )

    # Confidence-gated coverage: what accuracy do we get if uncertain scans are
    # referred to an expert instead of answered?
    gate_rows = []
    for threshold in [0.40, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90]:
        answered = test_probs.max(axis=1) >= threshold
        if answered.any():
            acc = float(
                (test_probs[answered].argmax(axis=1) == test_y[answered]).mean()
            )
        else:
            acc = 0.0
        gate_rows.append(
            {
                "threshold": threshold,
                "coverage": float(answered.mean()),
                "selective_accuracy": acc,
            }
        )

    # Out-of-distribution sanity check using PlantVillage's "background"
    # photographs, which were never used as a training class.
    background_dir = (
        PROJECT_ROOT
        / "data"
        / "raw"
        / "Plant_leave_diseases_dataset_without_augmentation"
        / "Background_without_leaves"
    )
    ood = {}
    if background_dir.exists():
        bg_paths = sorted(str(p) for p in background_dir.glob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"})[:250]
        bg_x, _ = extract_features(backbone, bg_paths, [0] * len(bg_paths))
        bg_probs = softmax(head.predict(bg_x, batch_size=HEAD_BATCH_SIZE, verbose=0), temperature)
        ood = {
            "num_images": len(bg_paths),
            "mean_max_confidence": float(bg_probs.max(axis=1).mean()),
            "flagged_at_0.60": float((bg_probs.max(axis=1) < 0.60).mean()),
            "flagged_at_0.70": float((bg_probs.max(axis=1) < 0.70).mean()),
            "flagged_at_0.80": float((bg_probs.max(axis=1) < 0.80).mean()),
        }

    # Export the end-to-end model used by the web application.
    inputs = tf.keras.Input(shape=(IMAGE_SIZE, IMAGE_SIZE, 3), name="leaf_image")
    embedding = backbone(inputs)
    logits = head(embedding)
    model = tf.keras.Model(inputs, logits, name="agrocare_ai")
    model.save(MODEL_DIR / "agrocare_model.keras")

    metadata = {
        "version": "1.0.0",
        "architecture": "MobileNetV2 (ImageNet, frozen) + 2-layer MLP head",
        "input_size": IMAGE_SIZE,
        "num_classes": len(class_names),
        "temperature": temperature,
        "confidence_threshold": 0.60,
        "margin_threshold": 0.15,
        "trained_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "dataset": "PlantVillage (unaugmented, 38 classes)",
        "train_images": int(len(train_y)),
        "val_images": int(len(val_y)),
        "test_images": int(len(test_y)),
        "val_metrics": val_metrics,
        "test_metrics": test_metrics,
        "supported_test_metrics": supported_metrics,
        "confidence_gate": gate_rows,
        "ood_background_check": ood,
        "per_class_report": report,
    }
    METADATA_PATH.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    (MODEL_DIR / "test_metrics.json").write_text(
        json.dumps(
            {"overall": test_metrics, "supported": supported_metrics}, indent=2
        ),
        encoding="utf-8",
    )

    predictions_df = test_df[["path", "class_id", "label"]].copy()
    predictions_df["predicted_id"] = [class_names[i] for i in test_probs.argmax(axis=1)]
    predictions_df["confidence"] = test_probs.max(axis=1)
    predictions_df["correct"] = predictions_df["class_id"] == predictions_df["predicted_id"]
    predictions_df.to_csv(MODEL_DIR / "test_predictions.csv", index=False)

    save_training_plot(history.history, MODEL_DIR / "training_history.png")
    save_confusion_matrix(test_y, test_probs.argmax(axis=1), class_names, MODEL_DIR / "confusion_matrix.png")

    print("\nTest metrics")
    for key, value in test_metrics.items():
        print(f"  {key}: {value}")
    print(f"Temperature: {temperature:.2f}")
    print(f"OOD background check: {ood}")
    print(f"Saved model to {MODEL_DIR / 'agrocare_model.keras'}")


if __name__ == "__main__":
    main()
