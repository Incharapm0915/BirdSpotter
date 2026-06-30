# BirdSpotter

An AI-powered bird identification app built with Flutter that recognizes bird species from both images and audio recordings. Trained on 200+ species with ~86% image classification accuracy and ~62% audio classification accuracy.

## Features

- **Image Identification** — Point your camera at a bird or pick a photo from your gallery to identify the species instantly
- **Audio Identification** — Record bird calls or upload audio clips for species recognition
- **200+ Species** — Covers 201 bird species with 226 classes trained on 11,788 images and 531 audio samples
- **Offline Inference** — All ML models run on-device using TFLite (no internet required for identification)
- **Bird Info** — Detailed species information, descriptions, and metadata for each identified bird
- **History & Favorites** — Save and review past identifications with SQLite local storage
- **Location Tagging** — Optionally attach GPS coordinates to sightings

## Tech Stack

| Layer | Technology |
|---|---|
| App | Flutter 3.x (Dart) |
| ML Inference | tflite_flutter |
| Image Classification | CNN — 85.97% accuracy |
| Audio Classification | CNN — 62.5% accuracy |
| Model Training | TensorFlow / Keras (Python) |
| Audio Features | Librosa (mel-spectrograms) |
| Local Storage | SQLite (sqflite) |
| State Management | Provider |

## Project Structure

```
BirdSpotter/
├── app/                          # Flutter application
│   ├── lib/
│   │   ├── main.dart
│   │   ├── models/               # Data models
│   │   ├── screens/              # UI screens
│   │   └── services/             # ML classifiers & utilities
│   └── assets/
│       ├── models/               # TFLite models (image + audio)
│       └── data/                 # Species labels & metadata JSON
├── train_image_classifier.py     # Image model training script
├── train_audio_classifier.py     # Audio model training script
├── train_audio_improved.py       # Improved audio training pipeline
├── dataset_preprocessor.py       # Dataset preparation utilities
├── requirements.txt              # Python training dependencies
└── training_info.json            # Training run metadata
```

## Getting Started

### Run the Flutter App

```bash
cd app
flutter pub get
flutter run
```

> Requires Flutter SDK 3.0+ and Android SDK / Xcode for device deployment.

### Train the Models (Python)

```bash
pip install -r requirements.txt

# Train image classifier
python train_image_classifier.py

# Train audio classifier
python train_audio_improved.py
```

> Training requires a GPU. Place your dataset under `bird_dataset/` following the `<id>.<Species_Name>/` folder convention.

## Model Performance

| Model | Accuracy | Input |
|---|---|---|
| Image classifier | 85.97% | 224×224 RGB image |
| Audio classifier | 62.5% | Mel-spectrogram from 5s clip |

## Requirements

- Flutter 3.0+
- Dart SDK 3.0+
- Python 3.9+ (training only)
- TensorFlow 2.15+ (training only)

## License

This project is for educational and research purposes.
