"""
Train Indian Bird Species Audio Classification Model
Creates a TensorFlow Lite model for bird call recognition
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import librosa
import json
from pathlib import Path
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt

# Configuration
DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
OUTPUT_DIR = r"D:\vinuu\Biids\bird_identifier_pro\assets\models"
SAMPLE_RATE = 22050
DURATION = 5  # seconds
N_MELS = 128
HOP_LENGTH = 512
N_FFT = 2048
BATCH_SIZE = 32
EPOCHS = 100
LEARNING_RATE = 0.001

print("=" * 60)
print("🎵 Indian Bird Audio Classification Training")
print("=" * 60)

def load_audio_file(file_path):
    """Load and preprocess audio file"""
    try:
        # Load audio
        audio, sr = librosa.load(file_path, sr=SAMPLE_RATE, duration=DURATION)
        
        # Pad if too short
        if len(audio) < SAMPLE_RATE * DURATION:
            audio = np.pad(audio, (0, SAMPLE_RATE * DURATION - len(audio)))
        
        # Trim if too long
        audio = audio[:SAMPLE_RATE * DURATION]
        
        return audio, sr
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return None, None

def audio_to_melspectrogram(audio, sr):
    """Convert audio to mel-spectrogram"""
    mel_spec = librosa.feature.melspectrogram(
        y=audio,
        sr=sr,
        n_mels=N_MELS,
        hop_length=HOP_LENGTH,
        n_fft=N_FFT
    )
    
    # Convert to dB scale
    mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
    
    return mel_spec_db

def load_dataset():
    """Load all audio files and create dataset"""
    X = []
    y = []
    labels = []
    
    print("\n📁 Loading audio dataset...")
    
    # Get bird folders
    bird_folders = sorted([f for f in os.listdir(DATA_DIR) 
                          if os.path.isdir(os.path.join(DATA_DIR, f))])
    
    for class_idx, bird_folder in enumerate(bird_folders):
        sounds_dir = os.path.join(DATA_DIR, bird_folder, "sounds")
        
        if not os.path.exists(sounds_dir):
            print(f"   ⚠️  No sounds folder for {bird_folder}")
            continue
        
        # Get audio files
        audio_files = [f for f in os.listdir(sounds_dir) 
                       if f.lower().endswith(('.mp3', '.wav', '.ogg', '.flac'))]
        
        if not audio_files:
            print(f"   ⚠️  No audio files for {bird_folder}")
            continue
        
        print(f"   {class_idx+1:2d}. {bird_folder:40s} - {len(audio_files)} files")
        labels.append(bird_folder)
        
        # Load audio files
        for audio_file in audio_files:
            file_path = os.path.join(sounds_dir, audio_file)
            audio, sr = load_audio_file(file_path)
            
            if audio is not None:
                mel_spec = audio_to_melspectrogram(audio, sr)
                X.append(mel_spec)
                y.append(class_idx)
    
    return np.array(X), np.array(y), labels

# Load dataset
X, y, labels = load_dataset()

if len(X) == 0:
    print("\n❌ No audio data found! Run download_xeno_audio.py first.")
    exit(1)

print(f"\n✅ Loaded {len(X)} audio samples across {len(labels)} species")
print(f"   Shape: {X.shape}")

# Reshape for CNN: (samples, height, width, channels)
X = X[..., np.newaxis]  # Add channel dimension
print(f"   Reshaped: {X.shape}")

# Normalize
X = (X - X.mean()) / X.std()

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\n📊 Dataset split:")
print(f"   Training: {len(X_train)} samples")
print(f"   Testing: {len(X_test)} samples")

# Convert to categorical
y_train_cat = keras.utils.to_categorical(y_train, len(labels))
y_test_cat = keras.utils.to_categorical(y_test, len(labels))

# Build Model
print("\n🏗️  Building CNN model...")

model = keras.Sequential([
    # Input layer
    layers.Input(shape=X.shape[1:]),
    
    # Conv Block 1
    layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    # Conv Block 2
    layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    # Conv Block 3
    layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.3),
    
    # Conv Block 4
    layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.3),
    
    # Flatten and Dense
    layers.GlobalAveragePooling2D(),
    layers.Dense(512, activation='relu'),
    layers.Dropout(0.5),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.4),
    layers.Dense(len(labels), activation='softmax')
])

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=5, name='top5_accuracy')]
)

print("\n📊 Model Summary:")
model.summary()

# Data Augmentation
datagen = keras.preprocessing.image.ImageDataGenerator(
    width_shift_range=0.1,
    height_shift_range=0.1,
    horizontal_flip=False,  # Don't flip audio spectrograms
)

# Train Model
print(f"\n🚀 Training model for {EPOCHS} epochs...")

callbacks = [
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=15,
        restore_best_weights=True
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=7,
        min_lr=1e-7
    ),
    keras.callbacks.ModelCheckpoint(
        os.path.join(OUTPUT_DIR, 'best_audio_model.h5'),
        monitor='val_accuracy',
        save_best_only=True
    )
]

history = model.fit(
    datagen.flow(X_train, y_train_cat, batch_size=BATCH_SIZE),
    validation_data=(X_test, y_test_cat),
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

# Evaluate
print("\n📈 Evaluating model...")
test_loss, test_accuracy, test_top5 = model.evaluate(X_test, y_test_cat)
print(f"\n   Test Accuracy: {test_accuracy*100:.2f}%")
print(f"   Top-5 Accuracy: {test_top5*100:.2f}%")
print(f"   Test Loss: {test_loss:.4f}")

# Convert to TensorFlow Lite
print("\n🔄 Converting to TensorFlow Lite...")

converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

tflite_path = os.path.join(OUTPUT_DIR, "indian_bird_audio_quantized.tflite")
with open(tflite_path, 'wb') as f:
    f.write(tflite_model)

print(f"✅ TFLite model saved: {tflite_path}")
print(f"   Model size: {len(tflite_model) / (1024*1024):.2f} MB")

# Save labels
labels_data = {
    "labels": labels,
    "num_classes": len(labels),
    "sample_rate": SAMPLE_RATE,
    "duration": DURATION,
    "n_mels": N_MELS
}

labels_path = os.path.join(OUTPUT_DIR, "indian_bird_audio_labels.json")
with open(labels_path, 'w') as f:
    json.dump(labels_data, f, indent=2)

print(f"✅ Labels saved: {labels_path}")

# Save model info
model_info = {
    "model_name": "Indian Bird Audio Classifier",
    "num_classes": len(labels),
    "test_accuracy": float(test_accuracy),
    "top5_accuracy": float(test_top5),
    "model_size_mb": len(tflite_model) / (1024*1024),
    "species": labels,
    "audio_config": {
        "sample_rate": SAMPLE_RATE,
        "duration": DURATION,
        "n_mels": N_MELS,
        "hop_length": HOP_LENGTH,
        "n_fft": N_FFT
    }
}

info_path = os.path.join(OUTPUT_DIR, "indian_bird_audio_model_info.json")
with open(info_path, 'w') as f:
    json.dump(model_info, f, indent=2)

print(f"✅ Model info saved: {info_path}")

print("\n" + "=" * 60)
print("✅ AUDIO TRAINING COMPLETE!")
print("=" * 60)
print(f"\n📁 Output files:")
print(f"   1. Model: {tflite_path}")
print(f"   2. Labels: {labels_path}")
print(f"   3. Info: {info_path}")
print(f"\n🎯 Final Metrics:")
print(f"   Test Accuracy: {test_accuracy*100:.2f}%")
print(f"   Top-5 Accuracy: {test_top5*100:.2f}%")
print(f"   Model Size: {len(tflite_model) / (1024*1024):.2f} MB")
print("\n✨ Ready to use in Flutter app!")