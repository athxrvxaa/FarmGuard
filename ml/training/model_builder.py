"""
MobileNetV3Small model builder for FarmGuard AI.
Uses transfer learning from ImageNet weights.
"""

import tensorflow as tf


def build_model(config: dict, num_classes: int) -> tf.keras.Model:
    """
    Build MobileNetV3Small model with custom classification head.
    
    Architecture:
        Input (224×224×3)
        → MobileNetV3Small (ImageNet pretrained, frozen initially)
        → GlobalAveragePooling2D
        → BatchNormalization
        → Dense(256, relu)
        → Dropout(0.3)
        → Dense(num_classes, softmax)
    """
    img_size = config["img_size"]

    # Base model — MobileNetV3Small
    base_model = tf.keras.applications.MobileNetV3Small(
        input_shape=(img_size, img_size, 3),
        include_top=False,
        weights="imagenet",
        include_preprocessing=False,  # We handle preprocessing in data pipeline
    )
    base_model.trainable = False  # Freeze during initial training

    inputs = tf.keras.Input(shape=(img_size, img_size, 3), name="input_image")
    x = base_model(inputs, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D(name="gap")(x)
    x = tf.keras.layers.BatchNormalization(name="bn")(x)
    x = tf.keras.layers.Dense(256, activation="relu", name="dense_256")(x)
    x = tf.keras.layers.Dropout(0.3, name="dropout")(x)
    outputs = tf.keras.layers.Dense(
        num_classes, activation="softmax", name="predictions"
    )(x)

    model = tf.keras.Model(inputs, outputs, name="FarmGuardAI_MobileNetV3")

    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=config["learning_rate"]),
        loss="sparse_categorical_crossentropy",
        metrics=[
            "accuracy",
            tf.keras.metrics.TopKCategoricalAccuracy(k=3, name="top3_acc"),
        ],
    )

    return model
