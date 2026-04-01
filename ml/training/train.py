"""
FarmGuard AI – Model Training Pipeline
Model: MobileNetV3Small (transfer learning on PlantVillage dataset)
Dataset: PlantVillage for object detection YOLO (Kaggle: sebastianpalaciob/plantvillage-for-object-detection-yolo)
Output: TFLite model for on-device inference in Flutter
"""

import os
import json
import argparse
import numpy as np
import tensorflow as tf
from pathlib import Path
from datetime import datetime

from data_pipeline import build_datasets
from model_builder import build_model
from callbacks import build_callbacks
from evaluate import evaluate_model, plot_training_history
from export import export_to_tflite

# ─── Config ───────────────────────────────────────────────────────────────────

DEFAULT_CONFIG = {
    "data_dir": "./data/PlantVillage",
    "output_dir": "./outputs",
    "img_size": 224,
    "batch_size": 32,
    "epochs": 30,
    "fine_tune_epochs": 15,
    "learning_rate": 1e-3,
    "fine_tune_lr": 1e-5,
    "val_split": 0.15,
    "test_split": 0.10,
    "seed": 42,
    "num_classes": 38,  # PlantVillage has 38 disease classes
    "fine_tune_at": 100,  # Unfreeze layers from this index during fine-tuning
}

# ─── Main ─────────────────────────────────────────────────────────────────────

def train(config: dict):
    print("\n" + "="*60)
    print("  FarmGuard AI – Training Pipeline")
    print("="*60)
    print(f"  TensorFlow version : {tf.__version__}")
    print(f"  GPU available      : {len(tf.config.list_physical_devices('GPU')) > 0}")
    print(f"  Image size         : {config['img_size']}x{config['img_size']}")
    print(f"  Batch size         : {config['batch_size']}")
    print(f"  Epochs             : {config['epochs']} + {config['fine_tune_epochs']} (fine-tune)")
    print("="*60 + "\n")

    output_dir = Path(config["output_dir"]) / datetime.now().strftime("%Y%m%d_%H%M%S")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Save config
    with open(output_dir / "config.json", "w") as f:
        json.dump(config, f, indent=2)

    # ── 1. Data ───────────────────────────────────────────────────────────────
    print("[1/5] Building datasets...")
    train_ds, val_ds, test_ds, class_names = build_datasets(config)
    print(f"      Classes found: {len(class_names)}")
    assert len(class_names) == config["num_classes"], (
        f"Expected {config['num_classes']} classes, found {len(class_names)}"
    )

    # Save class names
    with open(output_dir / "class_names.json", "w") as f:
        json.dump(class_names, f, indent=2)

    # ── 2. Model ──────────────────────────────────────────────────────────────
    print("\n[2/5] Building MobileNetV3 model...")
    model = build_model(config, num_classes=len(class_names))
    model.summary()

    # ── 3. Initial training (frozen base) ─────────────────────────────────────
    print(f"\n[3/5] Training top layers for {config['epochs']} epochs...")
    history1 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=config["epochs"],
        callbacks=build_callbacks(output_dir, phase="initial"),
        verbose=1,
    )

    # ── 4. Fine-tuning (unfreeze base) ────────────────────────────────────────
    print(f"\n[4/5] Fine-tuning from layer {config['fine_tune_at']} for {config['fine_tune_epochs']} epochs...")
    base_model = model.layers[0]  # MobileNetV3 base
    base_model.trainable = True
    for layer in base_model.layers[:config["fine_tune_at"]]:
        layer.trainable = False

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=config["fine_tune_lr"]),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy", tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3_acc")],
    )

    total_epochs = config["epochs"] + config["fine_tune_epochs"]
    history2 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=total_epochs,
        initial_epoch=config["epochs"],
        callbacks=build_callbacks(output_dir, phase="finetune"),
        verbose=1,
    )

    # ── 5. Evaluate & export ──────────────────────────────────────────────────
    print("\n[5/5] Evaluating and exporting...")
    test_results = evaluate_model(model, test_ds, class_names, output_dir)
    plot_training_history(history1, history2, output_dir)

    # Export to TFLite
    tflite_path = export_to_tflite(model, output_dir, config)
    print(f"\n✅ TFLite model saved to: {tflite_path}")
    print(f"   Test accuracy: {test_results['accuracy']:.4f}")
    print(f"   Top-3 accuracy: {test_results['top3_accuracy']:.4f}")
    print(f"\nAll outputs saved to: {output_dir}")

    return model, test_results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FarmGuard AI Training")
    parser.add_argument("--data_dir", type=str, default=DEFAULT_CONFIG["data_dir"])
    parser.add_argument("--output_dir", type=str, default=DEFAULT_CONFIG["output_dir"])
    parser.add_argument("--epochs", type=int, default=DEFAULT_CONFIG["epochs"])
    parser.add_argument("--batch_size", type=int, default=DEFAULT_CONFIG["batch_size"])
    parser.add_argument("--fine_tune_epochs", type=int, default=DEFAULT_CONFIG["fine_tune_epochs"])
    args = parser.parse_args()

    config = {**DEFAULT_CONFIG, **vars(args)}
    train(config)
