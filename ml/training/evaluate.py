"""
Evaluation and Grad-CAM explainability for FarmGuard AI.
"""

import json
import numpy as np
import tensorflow as tf
import matplotlib.pyplot as plt
import matplotlib.cm as cm
from pathlib import Path
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns


def evaluate_model(model, test_ds, class_names, output_dir: Path) -> dict:
    """Full evaluation: accuracy, classification report, confusion matrix."""
    print("  Running evaluation on test set...")

    # Collect predictions
    y_true, y_pred = [], []
    for images, labels in test_ds:
        preds = model.predict(images, verbose=0)
        y_pred.extend(np.argmax(preds, axis=1))
        y_true.extend(labels.numpy())

    y_true = np.array(y_true)
    y_pred = np.array(y_pred)

    # Metrics
    accuracy = np.mean(y_true == y_pred)
    # Top-3 accuracy
    top3 = 0
    for images, labels in test_ds:
        preds = model.predict(images, verbose=0)
        top3_preds = np.argsort(preds, axis=1)[:, -3:]
        for i, label in enumerate(labels.numpy()):
            if label in top3_preds[i]:
                top3 += 1
    top3_accuracy = top3 / len(y_true)

    results = {
        "accuracy": float(accuracy),
        "top3_accuracy": float(top3_accuracy),
        "num_test_samples": int(len(y_true)),
    }

    with open(output_dir / "test_results.json", "w") as f:
        json.dump(results, f, indent=2)

    # Classification report
    report = classification_report(
        y_true, y_pred, target_names=class_names, output_dict=True
    )
    with open(output_dir / "classification_report.json", "w") as f:
        json.dump(report, f, indent=2)

    # Confusion matrix (top 15 classes for readability)
    cm = confusion_matrix(y_true, y_pred)
    plt.figure(figsize=(20, 16))
    sns.heatmap(
        cm,
        annot=False,
        fmt="d",
        cmap="Greens",
        xticklabels=class_names,
        yticklabels=class_names,
    )
    plt.title("Confusion Matrix – FarmGuard AI")
    plt.ylabel("True Label")
    plt.xlabel("Predicted Label")
    plt.xticks(rotation=90, fontsize=7)
    plt.yticks(rotation=0, fontsize=7)
    plt.tight_layout()
    plt.savefig(output_dir / "confusion_matrix.png", dpi=150)
    plt.close()

    print(f"  Test Accuracy  : {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"  Top-3 Accuracy : {top3_accuracy:.4f} ({top3_accuracy*100:.2f}%)")

    return results


def plot_training_history(history1, history2, output_dir: Path):
    """Plot combined training history from both phases."""
    acc = history1.history["accuracy"] + history2.history["accuracy"]
    val_acc = history1.history["val_accuracy"] + history2.history["val_accuracy"]
    loss = history1.history["loss"] + history2.history["loss"]
    val_loss = history1.history["val_loss"] + history2.history["val_loss"]
    fine_tune_start = len(history1.history["accuracy"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("FarmGuard AI – Training History", fontsize=14)

    # Accuracy plot
    ax1.plot(acc, label="Train Accuracy")
    ax1.plot(val_acc, label="Val Accuracy")
    ax1.axvline(fine_tune_start, color="red", linestyle="--", label="Fine-tune start")
    ax1.set_title("Accuracy")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Accuracy")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # Loss plot
    ax2.plot(loss, label="Train Loss")
    ax2.plot(val_loss, label="Val Loss")
    ax2.axvline(fine_tune_start, color="red", linestyle="--", label="Fine-tune start")
    ax2.set_title("Loss")
    ax2.set_xlabel("Epoch")
    ax2.set_ylabel("Loss")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / "training_history.png", dpi=150)
    plt.close()
    print(f"  Training plot saved.")


def gradcam_heatmap(model, image, class_idx, layer_name="expanded_conv_15/project/BatchNorm"):
    """
    Generate Grad-CAM heatmap for a given image and class.
    Highlights the leaf region that triggered the prediction.

    Args:
        model: Trained Keras model
        image: Preprocessed image tensor [1, H, W, 3]
        class_idx: Predicted class index
        layer_name: Name of the last conv layer in MobileNetV3

    Returns:
        heatmap: np.ndarray of shape [H, W], values in [0,1]
    """
    grad_model = tf.keras.Model(
        inputs=model.inputs,
        outputs=[model.get_layer(layer_name).output, model.output],
    )

    with tf.GradientTape() as tape:
        conv_outputs, predictions = grad_model(image)
        loss = predictions[:, class_idx]

    grads = tape.gradient(loss, conv_outputs)
    pooled_grads = tf.reduce_mean(grads, axis=(0, 1, 2))
    conv_outputs = conv_outputs[0]
    heatmap = conv_outputs @ pooled_grads[..., tf.newaxis]
    heatmap = tf.squeeze(heatmap)
    heatmap = tf.maximum(heatmap, 0) / (tf.math.reduce_max(heatmap) + 1e-8)
    return heatmap.numpy()


def overlay_gradcam(original_image_path: str, heatmap: np.ndarray,
                    alpha: float = 0.4) -> np.ndarray:
    """
    Overlay Grad-CAM heatmap on original image.
    Returns composite image as np.ndarray.
    """
    import cv2

    img = cv2.imread(original_image_path)
    img = cv2.resize(img, (224, 224))
    heatmap_resized = cv2.resize(heatmap, (img.shape[1], img.shape[0]))
    heatmap_colored = cm.jet(heatmap_resized)[:, :, :3]
    heatmap_colored = (heatmap_colored * 255).astype(np.uint8)
    heatmap_colored = cv2.cvtColor(heatmap_colored, cv2.COLOR_RGB2BGR)
    superimposed = cv2.addWeighted(img, 1 - alpha, heatmap_colored, alpha, 0)
    return superimposed
