"""
FarmGuard AI - Quick Setup Verifier
====================================
Run this BEFORE convert_dataset.py to check everything is working.
Takes about 30 seconds.

Run: python verify_setup.py
"""

import sys
from pathlib import Path

print("=" * 55)
print("  FarmGuard AI — Setup Verifier")
print("=" * 55)

# ── 1. Python version ─────────────────────────────────────
print(f"\n[1] Python version: {sys.version}")
major, minor = sys.version_info[:2]
if major == 3 and minor == 10:
    print("    ✅ Python 3.10 — correct")
else:
    print(f"    ⚠️  Expected Python 3.10, got {major}.{minor}")

# ── 2. Check packages ─────────────────────────────────────
print("\n[2] Checking packages...")
packages = {
    "tensorflow": "2.15",
    "numpy": None,
    "PIL": None,
    "sklearn": None,
    "matplotlib": None,
    "yaml": None,
    "tqdm": None,
    "cv2": None,
}

all_ok = True
for pkg, min_ver in packages.items():
    try:
        mod = __import__(pkg)
        ver = getattr(mod, "__version__", "?")
        print(f"    ✅ {pkg:<15} {ver}")
    except ImportError:
        print(f"    ❌ {pkg:<15} NOT INSTALLED")
        all_ok = False

if not all_ok:
    print("\n    Run: pip install tensorflow==2.15.0 numpy pillow scikit-learn matplotlib seaborn tqdm pyyaml opencv-python")
    sys.exit(1)

# ── 3. Check GPU ──────────────────────────────────────────
print("\n[3] Checking GPU...")
import tensorflow as tf
gpus = tf.config.list_physical_devices("GPU")
if gpus:
    print(f"    ✅ GPU found: {gpus}")
else:
    print("    ⚠️  No GPU found — training will use CPU")
    print("       (This is fine but will be slower — ~3-5 hours)")

# ── 4. Check dataset paths ────────────────────────────────
print("\n[4] Checking dataset...")
DATASET_DIR  = Path(r"E:\datasets\PlantVillage_for_object_detection\Dataset")
IMAGES_DIR   = DATASET_DIR / "images"
LABELS_DIR   = DATASET_DIR / "labels"
CLASSES_FILE = DATASET_DIR / "classes.yaml"

paths = {
    "Dataset root" : DATASET_DIR,
    "images/"      : IMAGES_DIR,
    "labels/"      : LABELS_DIR,
    "classes.yaml" : CLASSES_FILE,
}
for name, path in paths.items():
    if path.exists():
        if path.is_dir():
            count = len(list(path.iterdir()))
            print(f"    ✅ {name:<15} {path}  ({count:,} items)")
        else:
            print(f"    ✅ {name:<15} {path}")
    else:
        print(f"    ❌ {name:<15} NOT FOUND: {path}")
        all_ok = False

# ── 5. Show classes.yaml content ──────────────────────────
if CLASSES_FILE.exists():
    print("\n[5] classes.yaml content:")
    import yaml
    with open(CLASSES_FILE) as f:
        data = yaml.safe_load(f)
    print(f"    Raw type: {type(data)}")
    if isinstance(data, dict):
        for k, v in data.items():
            print(f"    {k}: {v}")
    elif isinstance(data, list):
        for i, name in enumerate(data):
            print(f"    [{i:02d}] {name}")

# ── 6. Spot-check a label file ────────────────────────────
if LABELS_DIR.exists():
    print("\n[6] Sample label file:")
    label_files = list(LABELS_DIR.glob("*.txt"))
    if label_files:
        sample = label_files[0]
        print(f"    File: {sample.name}")
        with open(sample) as f:
            lines = f.readlines()
        for line in lines[:3]:
            parts = line.strip().split()
            print(f"    {line.strip()}")
            if parts:
                print(f"    → class_id={parts[0]}, cx={parts[1]}, cy={parts[2]}, w={parts[3]}, h={parts[4]}")
    else:
        print("    ❌ No .txt label files found")

# ── Summary ───────────────────────────────────────────────
print("\n" + "=" * 55)
if all_ok:
    print("  ✅ All checks passed! Ready to run:")
    print("     python convert_dataset.py")
else:
    print("  ❌ Fix the issues above, then re-run this script")
print("=" * 55)