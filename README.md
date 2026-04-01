# 🌿 FarmGuard AI
**Team NeuralHarvest | Solution Challenge 2026 – Build with AI**

> AI-powered crop disease detection for farmers. Take a photo of any leaf → get instant disease identification and treatment recommendations. Works offline.

---

## 📱 Screenshots

| Home | Camera | Result | Dashboard |
|------|--------|--------|-----------|
| Green gradient home screen | Leaf capture screen | Disease result + treatment | Farm health overview |

---

## 🏗️ Architecture

```
Farmer takes leaf photo
        ↓
Flutter mobile app (iOS/Android)
        ↓
TFLite on-device inference (offline)  ←── MobileNetV3Small model
        ↓                                    (trained on PlantVillage, 38 classes)
Disease prediction + confidence %
        ↓
Treatment recommendation
        ↓
Optional sync → Firebase Firestore
        ↓
Regional heatmap / outbreak alerts
```

## 📁 Project Structure

```
farmguard_ai/
├── mobile/                     # Flutter app
│   ├── lib/
│   │   ├── main.dart
│   │   ├── screens/
│   │   │   ├── home_screen.dart
│   │   │   ├── camera_screen.dart
│   │   │   ├── result_screen.dart
│   │   │   ├── history_screen.dart
│   │   │   └── dashboard_screen.dart
│   │   ├── services/
│   │   │   ├── disease_detector.dart    # TFLite inference
│   │   │   ├── disease_database.dart    # 38-class disease info
│   │   │   ├── recommendation_service.dart
│   │   │   ├── firebase_service.dart    # Cloud sync
│   │   │   └── local_storage_service.dart # Hive offline storage
│   │   └── models/
│   │       └── prediction_result.dart
│   ├── assets/
│   │   └── models/
│   │       └── plant_disease_model.tflite  ← Put your trained model here
│   └── pubspec.yaml
│
├── ml/                         # Python ML pipeline
│   ├── training/
│   │   ├── train.py            # Main training script
│   │   ├── data_pipeline.py    # Dataset loading + augmentation
│   │   ├── model_builder.py    # MobileNetV3 architecture
│   │   ├── callbacks.py        # Training callbacks
│   │   ├── evaluate.py         # Metrics + Grad-CAM explainability
│   │   ├── export.py           # TFLite export + quantization
│   │   └── farmguard_training_notebook.ipynb  # Kaggle/Colab notebook
│   └── requirements.txt
│
├── backend/
│   └── functions/
│       └── main.py             # Firebase Cloud Functions
│
├── setup_dataset.py            # Download PlantVillage from Kaggle
└── README.md
```

---

## 🚀 Quick Start

### Step 1: Download Dataset

```bash
# Install Kaggle CLI
pip install kaggle

# Set up credentials at ~/.kaggle/kaggle.json
# Then run:
python setup_dataset.py
```

### Step 2: Train the Model

**Option A: Local training (GPU recommended)**
```bash
cd ml
pip install -r requirements.txt
python training/train.py --epochs 30 --fine_tune_epochs 15
```

**Option B: Kaggle notebook (free T4 GPU)**
1. Upload `ml/training/farmguard_training_notebook.ipynb` to Kaggle
2. Add the PlantVillage dataset
3. Enable GPU accelerator
4. Run all cells (~1.5 hours)
5. Download `plant_disease_model.tflite` from outputs

### Step 3: Add Model to Flutter

```bash
cp ml/outputs/<timestamp>/plant_disease_model.tflite \
   mobile/assets/models/plant_disease_model.tflite
```

### Step 4: Run Flutter App

```bash
cd mobile
flutter pub get
flutter run
```

---

## 🧠 Model Details

| Property | Value |
|----------|-------|
| Architecture | MobileNetV3Small |
| Input size | 224 × 224 × 3 |
| Output classes | 38 (PlantVillage) |
| Base weights | ImageNet |
| Training strategy | Transfer learning + fine-tuning |
| Expected accuracy | ~97% (top-1) |
| TFLite size | ~13 MB (float32) / ~3.5 MB (int8) |
| Inference speed | ~50ms on mid-range Android |

### Training Pipeline
1. **Data preprocessing** – resize to 224×224, normalize to [0,1]
2. **Augmentation** – random flip, rotation, zoom, brightness, contrast
3. **Phase 1** – freeze MobileNetV3 base, train classification head (30 epochs)
4. **Phase 2** – unfreeze from layer 100, fine-tune at 1e-5 LR (15 epochs)
5. **Evaluation** – accuracy, top-3 accuracy, confusion matrix, classification report
6. **Export** – float32 TFLite + int8 quantized TFLite

---

## 🌿 Supported Crops & Diseases

| Crop | Diseases Detected |
|------|-------------------|
| Apple | Apple Scab, Black Rot, Cedar Apple Rust, Healthy |
| Tomato | Early Blight, Late Blight, Leaf Mold, Bacterial Spot, Septoria, + 4 more |
| Potato | Early Blight, Late Blight, Healthy |
| Corn | Cercospora Leaf Spot, Common Rust, Northern Leaf Blight, Healthy |
| Grape | Black Rot, Black Measles, Leaf Blight, Healthy |
| Pepper | Bacterial Spot, Healthy |
| + 8 more | Blueberry, Cherry, Orange, Peach, Raspberry, Soybean, Squash, Strawberry |

---

## 🔥 Firebase Setup (Optional)

1. Create a Firebase project at [console.firebase.google.com](https://console.firebase.google.com)
2. Enable Authentication (Anonymous), Firestore, Storage
3. Download `google-services.json` → place in `mobile/android/app/`
4. Download `GoogleService-Info.plist` → place in `mobile/ios/Runner/`
5. Deploy Cloud Functions:
   ```bash
   cd backend
   npm install -g firebase-tools
   firebase deploy --only functions
   ```

---

## 🛣️ Roadmap

- [x] MVP: disease detection + treatment recommendations
- [x] Offline inference (TFLite)
- [x] Scan history (Hive local storage)
- [x] Farm dashboard
- [ ] Grad-CAM explainability overlay
- [ ] Regional disease heatmap
- [ ] AI crop doctor chatbot (Gemini API)
- [ ] Pest detection (YOLOv8)
- [ ] Multi-language support (Hindi, Marathi, Tamil)
- [ ] Farmer community / marketplace

---

## 👥 Team NeuralHarvest

Building AI solutions for agriculture.  
**FarmGuard AI** — detect crop diseases early, reduce crop loss, enable sustainable farming.

*Solution Challenge 2026 – Build with AI*
