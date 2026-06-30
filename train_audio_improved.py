"""
IMPROVED Audio Classification Training
Optimized for SMALL datasets with aggressive augmentation
"""

import os
import numpy as np
import librosa
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from sklearn.model_selection import train_test_split
import json
from pathlib import Path

# Configuration
DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
OUTPUT_DIR = r"D:\vinuu\Biids\bird_identifier_pro\assets\models"
SAMPLE_RATE = 22050
DURATION = 5  # seconds
N_MELS = 128
HOP_LENGTH = 512
N_FFT = 2048

# Training parameters - OPTIMIZED FOR SMALL DATASET
BATCH_SIZE = 16  # Smaller batch = better for small data
EPOCHS = 150
LEARNING_RATE = 0.0005  # Lower LR for stability
MIN_SAMPLES_PER_CLASS = 20  # Require augmentation if less

print("=" * 80)
print("🎵 IMPROVED Audio Classification Training (Small Dataset)")
print("=" * 80)

def load_audio(file_path, duration=DURATION, sr=SAMPLE_RATE):
    """Load and preprocess audio file"""
    try:
        audio, _ = librosa.load(file_path, sr=sr, duration=duration, mono=True)
        
        # Pad if too short
        if len(audio) < sr * duration:
            audio = np.pad(audio, (0, sr * duration - len(audio)), mode='constant')
        
        return audio
    except Exception as e:
        print(f"   ⚠️  Error loading {file_path}: {e}")
        return None

def audio_to_melspectrogram(audio, sr=SAMPLE_RATE, n_mels=N_MELS):
    """Convert audio to mel-spectrogram"""
    mel_spec = librosa.feature.melspectrogram(
        y=audio,
        sr=sr,
        n_mels=n_mels,
        n_fft=N_FFT,
        hop_length=HOP_LENGTH,
        power=2.0
    )
    
    # Convert to dB scale
    mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
    
    # Normalize to [0, 1]
    mel_spec_norm = (mel_spec_db - mel_spec_db.min()) / (mel_spec_db.max() - mel_spec_db.min() + 1e-8)
    
    return mel_spec_norm

def load_dataset():
    """Load all audio files and create spectrograms"""
    print("\n📂 Loading dataset...")
    
    X = []
    y = []
    labels = []
    species_counts = {}
    
    species_dirs = sorted([d for d in os.listdir(DATA_DIR) 
                          if os.path.isdir(os.path.join(DATA_DIR, d))])
    
    for idx, species in enumerate(species_dirs):
        sounds_dir = os.path.join(DATA_DIR, species, "sounds")
        
        if not os.path.exists(sounds_dir):
            print(f"   ⚠️  No sounds folder for {species}")
            continue
        
        # Get all audio files (including augmented)
        audio_files = []
        for ext in ['.mp3', '.wav', '.ogg', '.flac', '.m4a']:
            audio_files.extend(Path(sounds_dir).rglob(f'*{ext}'))
        
        if len(audio_files) == 0:
            print(f"   ⚠️  No audio files for {species}")
            continue
        
        print(f"   [{idx+1:2d}] {species:30s} - {len(audio_files):3d} files", end=' ')
        
        loaded = 0
        for audio_file in audio_files:
            audio = load_audio(str(audio_file))
            if audio is not None:
                mel_spec = audio_to_melspectrogram(audio)
                X.append(mel_spec)
                y.append(idx)
                loaded += 1
        
        print(f"({loaded} loaded)")
        
        labels.append(species)
        species_counts[species] = loaded
    
    X = np.array(X)
    y = np.array(y)
    
    # Add channel dimension
    X = X[..., np.newaxis]
    
    print(f"\n✅ Dataset loaded:")
    print(f"   Total samples: {len(X)}")
    print(f"   Species count: {len(labels)}")
    print(f"   Input shape: {X.shape}")
    
    # Check for classes with too few samples
    low_count_species = {k: v for k, v in species_counts.items() if v < MIN_SAMPLES_PER_CLASS}
    if low_count_species:
        print(f"\n⚠️  WARNING: {len(low_count_species)} species have <{MIN_SAMPLES_PER_CLASS} samples:")
        for species, count in low_count_species.items():
            print(f"   - {species}: {count} samples")
        print(f"\n💡 RECOMMENDATION: Run augmentation first!")
        print(f"   python augment_audio_dataset.py")
        
        response = input("\n❓ Continue training anyway? (y/n): ")
        if response.lower() != 'y':
            print("❌ Training cancelled. Please augment data first.")
            exit(1)
    
    return X, y, labels

def create_improved_model(input_shape, num_classes):
    """
    SIMPLIFIED model - less prone to overfitting on small datasets
    Uses: Smaller conv layers, more dropout, batch norm
    """
    model = keras.Sequential([
        # Input layer
        layers.Input(shape=input_shape),
        
        # Block 1 - SMALLER filters
        layers.Conv2D(16, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.3),
        
        # Block 2
        layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.3),
        
        # Block 3
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.4),
        
        # Global pooling
        layers.GlobalAveragePooling2D(),
        
        # Dense layers - SMALLER
        layers.Dense(128, activation='relu'),
        layers.Dropout(0.5),
        
        # Output
        layers.Dense(num_classes, activation='softmax')
    ])
    
    return model

def main():
    # Load data
    X, y, labels = load_dataset()
    
    # Split data - USE MORE FOR TRAINING with small dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.15, random_state=42, stratify=y
    )
    
    print(f"\n📊 Data split:")
    print(f"   Training: {len(X_train)} samples")
    print(f"   Testing: {len(X_test)} samples")
    
    # Create model
    print(f"\n🏗️  Building SIMPLIFIED model...")
    model = create_improved_model(X_train.shape[1:], len(labels))
    
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy', keras.metrics.SparseTopKCategoricalAccuracy(k=5, name='top5_accuracy')]
    )
    
    print("\n📊 Model Summary:")
    model.summary()
    
    # Callbacks - AGGRESSIVE early stopping
    callbacks = [
        keras.callbacks.EarlyStopping(
            monitor='val_loss',
            patience=20,  # Stop if no improvement for 20 epochs
            restore_best_weights=True,
            verbose=1
        ),
        keras.callbacks.ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=10,
            min_lr=1e-6,
            verbose=1
        ),
        keras.callbacks.ModelCheckpoint(
            'best_audio_model.keras',
            monitor='val_accuracy',
            save_best_only=True,
            verbose=0
        )
    ]
    
    # AGGRESSIVE data augmentation during training
    datagen = keras.preprocessing.image.ImageDataGenerator(
        width_shift_range=0.3,   # More aggressive
        height_shift_range=0.1,
        fill_mode='nearest'
    )
    
    print(f"\n🚀 Training with AGGRESSIVE augmentation for {EPOCHS} epochs...")
    print(f"   (Early stopping enabled - may stop earlier)\n")
    
    history = model.fit(
        datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
        validation_data=(X_test, y_test),
        epochs=EPOCHS,
        callbacks=callbacks,
        verbose=1
    )
    
    # Evaluate
    print(f"\n📈 Evaluating best model...")
    test_loss, test_acc, test_top5 = model.evaluate(X_test, y_test, verbose=0)
    
    print(f"\n✅ Final Results:")
    print(f"   Test Accuracy: {test_acc*100:.2f}%")
    print(f"   Top-5 Accuracy: {test_top5*100:.2f}%")
    print(f"   Test Loss: {test_loss:.4f}")
    
    # Warning if accuracy is still low
    if test_acc < 0.30:
        print(f"\n⚠️  WARNING: Accuracy is still low!")
        print(f"   Recommendations:")
        print(f"   1. Run augmentation to get 50+ samples per species")
        print(f"   2. Consider reducing number of species (keep top 10-15)")
        print(f"   3. Collect more diverse audio recordings")
    
    # Convert to TFLite
    print(f"\n🔄 Converting to TensorFlow Lite...")
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    converter = tf.lite.TFLiteConverter.from_keras_model(model)
    converter.optimizations = [tf.lite.Optimize.DEFAULT]
    tflite_model = converter.convert()
    
    output_path = os.path.join(OUTPUT_DIR, "indian_bird_audio_quantized.tflite")
    with open(output_path, 'wb') as f:
        f.write(tflite_model)
    
    model_size_mb = len(tflite_model) / (1024 * 1024)
    print(f"✅ TFLite model saved: {output_path}")
    print(f"   Model size: {model_size_mb:.2f} MB")
    
    # Save labels
    labels_path = os.path.join(OUTPUT_DIR, "indian_bird_audio_labels.json")
    with open(labels_path, 'w', encoding='utf-8') as f:
        json.dump({"labels": labels}, f, indent=2, ensure_ascii=False)
    print(f"✅ Labels saved: {labels_path}")
    
    # Save model info
    info_path = os.path.join(OUTPUT_DIR, "indian_bird_audio_model_info.json")
    with open(info_path, 'w', encoding='utf-8') as f:
        json.dump({
            "num_classes": len(labels),
            "species": labels,
            "sample_rate": SAMPLE_RATE,
            "duration": DURATION,
            "n_mels": N_MELS,
            "test_accuracy": float(test_acc),
            "top5_accuracy": float(test_top5),
            "model_size_mb": round(model_size_mb, 2),
            "total_samples": len(X),
            "architecture": "Simplified CNN (small dataset optimized)"
        }, f, indent=2)
    print(f"✅ Model info saved: {info_path}")
    
    print("\n" + "=" * 80)
    print("✅ IMPROVED AUDIO TRAINING COMPLETE!")
    print("=" * 80)

if __name__ == "__main__":
    main()