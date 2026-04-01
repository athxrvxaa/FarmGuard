"""
Data pipeline for PlantVillage dataset.
Handles loading, augmentation, and tf.data pipeline construction.
"""

import tensorflow as tf
from pathlib import Path
from typing import Tuple


def build_datasets(config: dict):
    """
    Build train/val/test tf.data.Dataset from PlantVillage directory.
    
    Expected structure:
        data/PlantVillage/
            Apple___Apple_scab/
                image1.jpg
                image2.jpg
            Apple___Black_rot/
                ...
    
    Returns:
        train_ds, val_ds, test_ds, class_names
    """
    data_dir = Path(config["data_dir"])
    img_size = config["img_size"]
    batch_size = config["batch_size"]
    seed = config["seed"]
    val_split = config["val_split"]

    # Load full dataset (train + val split)
    full_train = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=val_split + config["test_split"],
        subset="training",
        seed=seed,
        image_size=(img_size, img_size),
        batch_size=None,  # We'll batch manually after augmentation
        label_mode="int",
        shuffle=True,
    )

    val_test_ds = tf.keras.utils.image_dataset_from_directory(
        data_dir,
        validation_split=val_split + config["test_split"],
        subset="validation",
        seed=seed,
        image_size=(img_size, img_size),
        batch_size=None,
        label_mode="int",
        shuffle=False,
    )

    class_names = full_train.class_names

    # Split val/test
    val_test_size = sum(1 for _ in val_test_ds)
    val_size = int(val_test_size * (val_split / (val_split + config["test_split"])))

    val_ds = val_test_ds.take(val_size)
    test_ds = val_test_ds.skip(val_size)

    # Augmentation pipeline (training only)
    augmentation = tf.keras.Sequential([
        tf.keras.layers.RandomFlip("horizontal"),
        tf.keras.layers.RandomRotation(0.15),
        tf.keras.layers.RandomZoom(0.1),
        tf.keras.layers.RandomBrightness(0.1),
        tf.keras.layers.RandomContrast(0.1),
    ], name="augmentation")

    def preprocess_train(image, label):
        image = tf.cast(image, tf.float32) / 255.0
        image = augmentation(image, training=True)
        return image, label

    def preprocess_eval(image, label):
        image = tf.cast(image, tf.float32) / 255.0
        return image, label

    AUTOTUNE = tf.data.AUTOTUNE

    train_ds = (
        full_train
        .map(preprocess_train, num_parallel_calls=AUTOTUNE)
        .batch(batch_size)
        .prefetch(AUTOTUNE)
        .cache()
    )

    val_ds = (
        val_ds
        .map(preprocess_eval, num_parallel_calls=AUTOTUNE)
        .batch(batch_size)
        .prefetch(AUTOTUNE)
        .cache()
    )

    test_ds = (
        test_ds
        .map(preprocess_eval, num_parallel_calls=AUTOTUNE)
        .batch(batch_size)
        .prefetch(AUTOTUNE)
    )

    return train_ds, val_ds, test_ds, class_names
