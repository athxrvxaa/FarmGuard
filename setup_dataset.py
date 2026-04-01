#!/usr/bin/env python3
"""
FarmGuard AI – Dataset Setup Script
Downloads PlantVillage dataset from Kaggle and prepares it for training.

Usage:
    python setup_dataset.py

Requirements:
    - Kaggle API token at ~/.kaggle/kaggle.json
    - kaggle package: pip install kaggle
"""

import os
import sys
import zipfile
import shutil
from pathlib import Path


KAGGLE_DATASET = "sebastianpalaciob/plantvillage-for-object-detection-yolo"
DATA_DIR = Path("ml/data/PlantVillage")
DOWNLOAD_DIR = Path("ml/data/downloads")


def check_kaggle_credentials():
    kaggle_json = Path.home() / ".kaggle" / "kaggle.json"
    if not kaggle_json.exists():
        print("❌ Kaggle credentials not found at ~/.kaggle/kaggle.json")
        print("\nTo set up Kaggle credentials:")
        print("  1. Go to https://www.kaggle.com/account")
        print("  2. Click 'Create New Token' under API section")
        print("  3. Download kaggle.json and place it at ~/.kaggle/kaggle.json")
        print("  4. Run: chmod 600 ~/.kaggle/kaggle.json")
        sys.exit(1)
    print("✅ Kaggle credentials found")


def download_dataset():
    import kaggle

    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    print(f"\n📥 Downloading dataset: {KAGGLE_DATASET}")
    print("   This may take a while (852 MB)...\n")

    kaggle.api.dataset_download_files(
        KAGGLE_DATASET,
        path=str(DOWNLOAD_DIR),
        unzip=False,
        quiet=False,
    )

    zip_files = list(DOWNLOAD_DIR.glob("*.zip"))
    if not zip_files:
        print("❌ Download failed — no zip file found")
        sys.exit(1)

    zip_path = zip_files[0]
    print(f"\n📦 Extracting {zip_path.name}...")

    with zipfile.ZipFile(zip_path, "r") as zf:
        zf.extractall(DOWNLOAD_DIR)

    print("✅ Extraction complete")
    return DOWNLOAD_DIR


def organize_dataset(extracted_dir: Path):
    """
    The PlantVillage YOLO dataset has images in a flat structure.
    We reorganize it into class subdirectories for Keras ImageDataGenerator.
    
    Input structure:
        extracted/images/APAS_image (1).jpg
        extracted/labels/APAS_image (1).txt  (YOLO format: class x y w h)
    
    Output structure (classification):
        ml/data/PlantVillage/
            Tomato___Early_blight/
                image1.jpg
            Apple___healthy/
                image2.jpg
    """
    print("\n🔧 Organizing dataset into class directories...")

    # Find images and labels dirs
    images_dir = None
    labels_dir = None
    for d in extracted_dir.rglob("images"):
        if d.is_dir():
            images_dir = d
            break
    for d in extracted_dir.rglob("labels"):
        if d.is_dir():
            labels_dir = d
            break

    if not images_dir:
        # Dataset might already be organized by class
        class_dirs = [d for d in extracted_dir.iterdir() if d.is_dir()]
        if len(class_dirs) > 5:
            print(f"   Found {len(class_dirs)} class directories — already organized!")
            shutil.copytree(extracted_dir, DATA_DIR, dirs_exist_ok=True)
            return

    # YOLO class mapping (from dataset README)
    # These are the 38 PlantVillage classes in order
    CLASS_NAMES = [
        "Apple___Apple_scab", "Apple___Black_rot", "Apple___Cedar_apple_rust",
        "Apple___healthy", "Blueberry___healthy",
        "Cherry_(including_sour)___Powdery_mildew", "Cherry_(including_sour)___healthy",
        "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
        "Corn_(maize)___Common_rust_", "Corn_(maize)___Northern_Leaf_Blight",
        "Corn_(maize)___healthy", "Grape___Black_rot", "Grape___Esca_(Black_Measles)",
        "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)", "Grape___healthy",
        "Orange___Haunglongbing_(Citrus_greening)", "Peach___Bacterial_spot",
        "Peach___healthy", "Pepper,_bell___Bacterial_spot", "Pepper,_bell___healthy",
        "Potato___Early_blight", "Potato___Late_blight", "Potato___healthy",
        "Raspberry___healthy", "Soybean___healthy", "Squash___Powdery_mildew",
        "Strawberry___Leaf_scorch", "Strawberry___healthy",
        "Tomato___Bacterial_spot", "Tomato___Early_blight", "Tomato___Late_blight",
        "Tomato___Leaf_Mold", "Tomato___Septoria_leaf_spot",
        "Tomato___Spider_mites Two-spotted_spider_mite", "Tomato___Target_Spot",
        "Tomato___Tomato_Yellow_Leaf_Curl_Virus", "Tomato___Tomato_mosaic_virus",
        "Tomato___healthy",
    ]

    # Create class directories
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    for cls in CLASS_NAMES:
        (DATA_DIR / cls).mkdir(exist_ok=True)

    if images_dir and labels_dir:
        image_files = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png"))
        copied = 0
        skipped = 0

        for img_path in image_files:
            label_path = labels_dir / (img_path.stem + ".txt")
            if not label_path.exists():
                skipped += 1
                continue

            # Read YOLO label — first number is class index
            with open(label_path) as f:
                lines = f.readlines()

            if not lines:
                skipped += 1
                continue

            # Use first annotation's class
            class_idx = int(lines[0].split()[0])
            if class_idx >= len(CLASS_NAMES):
                skipped += 1
                continue

            class_name = CLASS_NAMES[class_idx]
            dest = DATA_DIR / class_name / img_path.name
            shutil.copy2(img_path, dest)
            copied += 1

            if copied % 5000 == 0:
                print(f"   Processed {copied}/{len(image_files)} images...")

        print(f"✅ Organized {copied} images ({skipped} skipped) into {len(CLASS_NAMES)} classes")
    else:
        print("⚠️  Could not find images/labels directories. Check dataset structure manually.")

    # Show class distribution
    print("\n📊 Class distribution:")
    total = 0
    for cls in CLASS_NAMES:
        count = len(list((DATA_DIR / cls).glob("*")))
        total += count
        if count > 0:
            print(f"   {cls:<55} {count:>5} images")
    print(f"\n   Total: {total} images across {len(CLASS_NAMES)} classes")


def main():
    print("="*60)
    print("  FarmGuard AI – Dataset Setup")
    print("="*60)

    # Check if already downloaded
    if DATA_DIR.exists() and any(DATA_DIR.iterdir()):
        print(f"✅ Dataset already exists at {DATA_DIR}")
        print("   Delete the directory and re-run to re-download.")
        return

    check_kaggle_credentials()
    extracted_dir = download_dataset()
    organize_dataset(extracted_dir)

    print(f"\n✅ Dataset ready at: {DATA_DIR}")
    print("\nNext steps:")
    print("  cd ml")
    print("  pip install -r requirements.txt")
    print("  python training/train.py")


if __name__ == "__main__":
    main()
