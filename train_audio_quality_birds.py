"""
Bird Audio Classifier - Quality Birds Only
Trains ONLY on species with GOOD audio data (15+ samples)
Perfect for demo/presentation!
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import librosa
import numpy as np
import json
import os
from pathlib import Path
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
OUTPUT_PATH = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'
MIN_AUDIO_SAMPLES = 15  # Only train on birds with 15+ audio files
SAMPLE_RATE = 22050
DURATION = 5
N_MELS = 128
HOP_LENGTH = 512
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 16  # Smaller batch for better learning
EPOCHS = 100  # More epochs for better accuracy

print("🚀 Bird Audio Classifier - QUALITY BIRDS ONLY")
print(f"📁 Dataset: {DATASET_PATH}")
print(f"🎯 Minimum audio samples: {MIN_AUDIO_SAMPLES}")
print()

os.makedirs(OUTPUT_PATH, exist_ok=True)

def audio_to_melspectrogram(audio_path, target_shape=(224, 224)):
    """Convert audio file to mel-spectrogram image"""
    try:
        y, sr = librosa.load(audio_path, sr=SAMPLE_RATE, duration=DURATION)
        
        if len(y) < SAMPLE_RATE * DURATION:
            y = np.pad(y, (0, SAMPLE_RATE * DURATION - len(y)), mode='constant')
        
        mel_spec = librosa.feature.melspectrogram(
            y=y, sr=sr, n_mels=N_MELS, hop_length=HOP_LENGTH, n_fft=2048
        )
        
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        mel_spec_norm = (mel_spec_db - mel_spec_db.min()) / (mel_spec_db.max() - mel_spec_db.min() + 1e-8)
        
        mel_spec_resized = tf.image.resize(
            mel_spec_norm[..., np.newaxis], target_shape
        ).numpy().squeeze()
        
        mel_spec_rgb = np.stack([mel_spec_resized] * 3, axis=-1)
        return mel_spec_rgb
        
    except Exception as e:
        return None

def count_audio_files(sounds_path):
    """Count audio files in folder"""
    if not os.path.exists(sounds_path):
        return 0
    return len([f for f in os.listdir(sounds_path) 
               if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))])

def load_quality_audio_dataset():
    """Load ONLY species with sufficient audio samples"""
    bird_folders = sorted([f for f in os.listdir(DATASET_PATH) 
                          if os.path.isdir(os.path.join(DATASET_PATH, f))])
    
    print("📊 Scanning dataset for birds with good audio...")
    print(f"   Looking for species with {MIN_AUDIO_SAMPLES}+ audio files\n")
    
    # First pass: Find birds with enough audio
    quality_birds = []
    for folder in bird_folders:
        sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
        audio_count = count_audio_files(sounds_path)
        
        if audio_count >= MIN_AUDIO_SAMPLES:
            quality_birds.append({
                'folder': folder,
                'audio_count': audio_count
            })
    
    # Sort by audio count (most audio first)
    quality_birds.sort(key=lambda x: x['audio_count'], reverse=True)
    
    print(f"✅ Found {len(quality_birds)} birds with {MIN_AUDIO_SAMPLES}+ audio files:")
    print("\nTop birds by audio count:")
    for i, bird in enumerate(quality_birds[:10], 1):
        print(f"   {i}. {bird['folder']}: {bird['audio_count']} audio files")
    
    if len(quality_birds) > 10:
        print(f"   ... and {len(quality_birds) - 10} more\n")
    
    # Second pass: Load audio data
    X = []
    y = []
    species_labels = []
    
    print("\n🎵 Loading audio spectrograms...")
    for class_idx, bird_info in enumerate(tqdm(quality_birds, desc="Processing")):
        folder = bird_info['folder']
        sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
        
        # Extract clean name
        if '.' in folder:
            clean_name = folder.split('.', 1)[1].replace('_', ' ')
        else:
            clean_name = folder.replace('_', ' ')
        species_labels.append(clean_name)
        
        # Load ALL audio files for this species
        audio_files = [f for f in os.listdir(sounds_path) 
                      if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))]
        
        for audio_file in audio_files:
            audio_path = os.path.join(sounds_path, audio_file)
            spec = audio_to_melspectrogram(audio_path)
            
            if spec is not None:
                X.append(spec)
                y.append(class_idx)
    
    return np.array(X), np.array(y), species_labels, quality_birds

# Load dataset
X, y, species_labels, quality_birds = load_quality_audio_dataset()

NUM_CLASSES = len(species_labels)

print(f"\n{'='*60}")
print(f"✅ TRAINING DATASET READY")
print(f"{'='*60}")
print(f"   Species: {NUM_CLASSES}")
print(f"   Total samples: {len(X)}")
print(f"   Avg samples per species: {len(X)/NUM_CLASSES:.1f}")
print(f"   Shape: {X.shape}")
print(f"{'='*60}\n")

if NUM_CLASSES < 10:
    print("⚠️ WARNING: Less than 10 species found!")
    print("   Consider lowering MIN_AUDIO_SAMPLES or adding more audio")
    input("   Press ENTER to continue anyway...")

# Save labels
audio_labels_data = {
    "labels": species_labels,
    "num_classes": NUM_CLASSES,
    "min_samples": MIN_AUDIO_SAMPLES,
    "quality_birds": [bird['folder'] for bird in quality_birds]
}

with open(os.path.join(OUTPUT_PATH, 'audio_labels.json'), 'w') as f:
    json.dump(audio_labels_data, f, indent=2)
print(f"✅ Saved audio_labels.json with {NUM_CLASSES} quality species\n")

# Convert labels to categorical
y_categorical = keras.utils.to_categorical(y, NUM_CLASSES)

# Shuffle and split
indices = np.random.permutation(len(X))
split_idx = int(0.85 * len(X))  # 85% train, 15% validation

train_indices = indices[:split_idx]
val_indices = indices[split_idx:]

X_train, X_val = X[train_indices], X[val_indices]
y_train, y_val = y_categorical[train_indices], y_categorical[val_indices]

print(f"📊 Train/Val Split:")
print(f"   Training: {len(X_train)} samples")
print(f"   Validation: {len(X_val)} samples\n")

# Build Model
print("🏗️ Building audio model...")

model = keras.Sequential([
    # Conv Block 1
    layers.Conv2D(32, (3, 3), activation='relu', padding='same', input_shape=(224, 224, 3)),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.2),
    
    # Conv Block 2
    layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.3),
    
    # Conv Block 3
    layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.3),
    
    # Conv Block 4
    layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.4),
    
    # Dense layers
    layers.Flatten(),
    layers.Dense(512, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.5),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.4),
    layers.Dense(NUM_CLASSES, activation='softmax')
])

model.summary()

# Compile
print("\n⚙️ Compiling model...")

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=min(5, NUM_CLASSES), name='top_5_accuracy')]
)

# Callbacks
callbacks = [
    keras.callbacks.ModelCheckpoint(
        'best_audio_quality.h5',
        save_best_only=True,
        monitor='val_accuracy',
        mode='max',
        verbose=1
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=7,
        min_lr=1e-7,
        verbose=1
    ),
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=15,
        restore_best_weights=True,
        verbose=1
    )
]

# Train with data augmentation
print(f"\n🎓 Training audio model ({NUM_CLASSES} classes)...")
print(f"   This will take ~30-60 minutes\n")

datagen = tf.keras.preprocessing.image.ImageDataGenerator(
    rotation_range=15,
    width_shift_range=0.15,
    height_shift_range=0.15,
    horizontal_flip=True,
    zoom_range=0.1
)

history = model.fit(
    datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

# Load best weights
model.load_weights('best_audio_quality.h5')

# Evaluate
print("\n📊 Evaluating model...")
results = model.evaluate(X_val, y_val, verbose=0)

print(f"\n{'='*60}")
print(f"🎯 FINAL RESULTS")
print(f"{'='*60}")
print(f"   Accuracy: {results[1]:.2%}")
print(f"   Top-5 Accuracy: {results[2]:.2%}")
print(f"   Loss: {results[0]:.4f}")
print(f"{'='*60}\n")

# Convert to TFLite
print("📦 Converting to TFLite...")

converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

model_path = os.path.join(OUTPUT_PATH, 'bird_audio_model_quantized.tflite')
with open(model_path, 'wb') as f:
    f.write(tflite_model)
print(f"✅ Saved: {model_path}")

# Test TFLite
print("\n🧪 Testing TFLite model...")
interpreter = tf.lite.Interpreter(model_path=model_path)
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

correct = 0
test_samples = min(100, len(X_val))

for i in range(test_samples):
    interpreter.set_tensor(input_details[0]['index'], X_val[i:i+1])
    interpreter.invoke()
    predictions = interpreter.get_tensor(output_details[0]['index'])
    
    if np.argmax(predictions[0]) == np.argmax(y_val[i]):
        correct += 1

tflite_accuracy = correct / test_samples
print(f"✅ TFLite accuracy: {tflite_accuracy:.2%}")

# Save info
model_info = {
    "model_name": f"Bird Audio Classifier - Quality Birds ({NUM_CLASSES} species)",
    "num_classes": NUM_CLASSES,
    "min_audio_samples": MIN_AUDIO_SAMPLES,
    "accuracy": float(results[1]),
    "top5_accuracy": float(results[2]),
    "tflite_accuracy": float(tflite_accuracy),
    "training_samples": len(X_train),
    "validation_samples": len(X_val),
    "avg_samples_per_species": float(len(X) / NUM_CLASSES),
    "species": species_labels
}

with open(os.path.join(OUTPUT_PATH, 'audio_model_info.json'), 'w') as f:
    json.dump(model_info, f, indent=2)

print("\n" + "="*60)
print("🎉 TRAINING COMPLETE!")
print("="*60)
print(f"✅ Trained on {NUM_CLASSES} high-quality bird species")
print(f"✅ Final accuracy: {results[1]:.2%}")
print(f"✅ Models saved to: {OUTPUT_PATH}")
print()
print("📋 Quality Birds for Demo:")
for i, bird in enumerate(quality_birds[:10], 1):
    print(f"   {i}. {bird['folder']} ({bird['audio_count']} samples)")
print()
print("🚀 Perfect for demo/presentations!")
print("   Use these birds to show audio identification")
print("="*60)