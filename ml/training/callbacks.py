"""Training callbacks for FarmGuard AI."""

import tensorflow as tf
from pathlib import Path


def build_callbacks(output_dir: Path, phase: str = "initial"):
    callbacks = [
        # Save best model checkpoint
        tf.keras.callbacks.ModelCheckpoint(
            filepath=str(output_dir / f"best_model_{phase}.keras"),
            monitor="val_accuracy",
            save_best_only=True,
            verbose=1,
        ),
        # Reduce LR on plateau
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1,
        ),
        # Early stopping
        tf.keras.callbacks.EarlyStopping(
            monitor="val_accuracy",
            patience=7,
            restore_best_weights=True,
            verbose=1,
        ),
        # TensorBoard logging
        tf.keras.callbacks.TensorBoard(
            log_dir=str(output_dir / "logs" / phase),
            histogram_freq=1,
        ),
        # CSV logger
        tf.keras.callbacks.CSVLogger(
            str(output_dir / f"training_log_{phase}.csv")
        ),
    ]
    return callbacks
