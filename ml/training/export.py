"""
Export trained model to TFLite for Flutter on-device inference.
Applies int8 quantization for smaller model size and faster inference.
"""

import tensorflow as tf
import numpy as np
from pathlib import Path


def export_to_tflite(model, output_dir: Path, config: dict) -> str:
    """
    Export model to TFLite with quantization.
    
    Produces two files:
    - plant_disease_model.tflite      (float32, ~13MB)
    - plant_disease_model_int8.tflite (int8 quantized, ~3.5MB)
    """
    # ── Float32 TFLite ─────────────────────────────────────────────────────
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    tflite_model = converter.convert()

    float_path = output_dir / "plant_disease_model.tflite"
    with open(float_path, "wb") as f:
        f.write(tflite_model)
    print(f"  Float32 TFLite: {float_path} ({len(tflite_model)/1024/1024:.1f} MB)")

    # ── Int8 Quantized TFLite ──────────────────────────────────────────────
    def representative_dataset():
        """Yield 100 calibration samples for quantization."""
        img_size = config["img_size"]
        for _ in range(100):
            data = np.random.rand(1, img_size, img_size, 3).astype(np.float32)
            yield [data]

    converter_int8 = tf.lite.TFLiteConverter.from_keras_model(model)
    converter_int8.optimizations = [tf.lite.Optimize.DEFAULT]
    converter_int8.representative_dataset = representative_dataset
    converter_int8.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
    converter_int8.inference_input_type = tf.uint8
    converter_int8.inference_output_type = tf.uint8

    try:
        tflite_int8 = converter_int8.convert()
        int8_path = output_dir / "plant_disease_model_int8.tflite"
        with open(int8_path, "wb") as f:
            f.write(tflite_int8)
        print(f"  Int8 TFLite:   {int8_path} ({len(tflite_int8)/1024/1024:.1f} MB)")
    except Exception as e:
        print(f"  Int8 quantization failed: {e}. Using float32 model.")
        int8_path = float_path

    # Copy to Flutter assets dir
    flutter_assets = Path("../mobile/assets/models/")
    flutter_assets.mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.copy(float_path, flutter_assets / "plant_disease_model.tflite")
    print(f"  Copied to Flutter assets: {flutter_assets}")

    return str(float_path)


def benchmark_tflite(tflite_path: str, num_runs: int = 50):
    """Benchmark TFLite inference latency."""
    import time

    interpreter = tf.lite.Interpreter(model_path=tflite_path)
    interpreter.allocate_tensors()
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    input_shape = input_details[0]["shape"]

    # Warm up
    dummy = np.random.rand(*input_shape).astype(np.float32)
    interpreter.set_tensor(input_details[0]["index"], dummy)
    interpreter.invoke()

    # Benchmark
    latencies = []
    for _ in range(num_runs):
        start = time.perf_counter()
        interpreter.set_tensor(input_details[0]["index"], dummy)
        interpreter.invoke()
        latencies.append((time.perf_counter() - start) * 1000)  # ms

    print(f"\n  TFLite Benchmark ({num_runs} runs):")
    print(f"    Mean latency  : {np.mean(latencies):.2f} ms")
    print(f"    P99 latency   : {np.percentile(latencies, 99):.2f} ms")
    print(f"    Min / Max     : {np.min(latencies):.2f} / {np.max(latencies):.2f} ms")
