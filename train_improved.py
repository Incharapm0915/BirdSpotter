"""
IMPROVED 10 BIRDS AUDIO MODEL
Better hyperparameters for difficult/small datasets
Designed to work even with tricky data
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import librosa
import numpy as np
import json
import os
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')

# ====== CONFIGURATION ======
DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
OUTPUT_PATH = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'

# 🎯 Your 10 demo birds
DEMO_BIRDS = [
    '011.Rusty_Blackbird',
    '013.Bobolink',
    '014.Indigo_Bunting',
    '015.Lazuli_Bunting',
    '016.Painted_Bunting',
    '017.Cardinal',
    '018.Spotted_Catbird',
    '021.Eastern_Towhee',
    '027.Shiny_Cowbird',
    '028.Brown_Creeper'
]

# Audio settings
SAMPLE_RATE = 22050
DURATION = 5
N_MELS = 128
HOP_LENGTH = 512

# 🔧 IMPROVED Training settings
BATCH_SIZE = 4  # Smaller batch for better convergence
EPOCHS = 300  # More epochs
LEARNING_RATE = 0.00005  # Lower learning rate
MIN_SAMPLES_PER_BIRD = 15  # Skip birds with too few samples

print("="*80)
print("🔧 IMPROVED 10 BIRDS AUDIO MODEL")
print("="*80)
print("⚙️  Optimized for difficult/small datasets")
print("🎯 Better hyperparameters for maximum accuracy")
print("="*80)
print()

os.makedirs(OUTPUT_PATH, exist_ok=True)

# ====== FUNCTIONS ======

def audio_to_melspectrogram(audio_path):
    """Convert audio to mel-spectrogram with validation"""
    try:
        # Load audio
        y, sr = librosa.load(audio_path, sr=SAMPLE_RATE, duration=DURATION)
        
        # Validate audio
        if len(y) == 0:
            return None
        
        if np.max(np.abs(y)) < 0.001:  # Too quiet
            return None
        
        # Pad if too short
        if len(y) < SAMPLE_RATE * DURATION:
            y = np.pad(y, (0, SAMPLE_RATE * DURATION - len(y)), mode='constant')
        
        # Create mel-spectrogram
        mel_spec = librosa.feature.melspectrogram(
            y=y, sr=sr, n_mels=N_MELS, hop_length=HOP_LENGTH, n_fft=2048
        )
        
        # Convert to dB and normalize
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        
        # Robust normalization
        mel_spec_norm = (mel_spec_db - mel_spec_db.min()) / (mel_spec_db.max() - mel_spec_db.min() + 1e-8)
        
        # Resize to 224x224
        mel_spec_resized = tf.image.resize(
            mel_spec_norm[..., np.newaxis], (224, 224)
        ).numpy().squeeze()
        
        # Convert to 3-channel RGB
        mel_spec_rgb = np.stack([mel_spec_resized] * 3, axis=-1)
        
        return mel_spec_rgb
        
    except Exception as e:
        print(f"   ⚠️  Error loading {os.path.basename(audio_path)}: {str(e)[:50]}")
        return None

def load_audio_with_validation():
    """Load audio with quality checks"""
    print("🎵 Loading and validating audio...\n")
    
    X = []
    y = []
    species_labels = []
    samples_counts = []
    skipped_birds = []
    
    class_idx = 0
    
    for bird_folder in DEMO_BIRDS:
        sounds_path = os.path.join(DATASET_PATH, bird_folder, 'sounds')
        
        if not os.path.exists(sounds_path):
            print(f"❌ {bird_folder}: sounds/ folder not found - SKIPPING")
            skipped_birds.append(bird_folder)
            continue
        
        audio_files = [f for f in os.listdir(sounds_path)
                      if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac', '.m4a'))]
        
        if not audio_files:
            print(f"❌ {bird_folder}: No audio files - SKIPPING")
            skipped_birds.append(bird_folder)
            continue
        
        # Get clean name
        clean_name = bird_folder.split('.', 1)[1].replace('_', ' ') if '.' in bird_folder else bird_folder
        
        print(f"📂 {clean_name}: Processing {len(audio_files)} files...")
        
        bird_samples = []
        loaded = 0
        skipped = 0
        
        for audio_file in tqdm(audio_files, desc=f"   ", leave=False):
            audio_path = os.path.join(sounds_path, audio_file)
            spec = audio_to_melspectrogram(audio_path)
            
            if spec is not None:
                bird_samples.append((spec, class_idx))
                loaded += 1
            else:
                skipped += 1
        
        if loaded < MIN_SAMPLES_PER_BIRD:
            print(f"   ⚠️  Only {loaded} valid samples (need {MIN_SAMPLES_PER_BIRD}+) - SKIPPING")
            skipped_birds.append(bird_folder)
            continue
        
        # Bird passed validation
        species_labels.append(clean_name)
        samples_counts.append(loaded)
        
        # Add to dataset
        for spec, label in bird_samples:
            X.append(spec)
            y.append(class_idx)
        
        print(f"   ✅ {loaded} valid samples loaded ({skipped} skipped)")
        class_idx += 1
    
    if skipped_birds:
        print(f"\n⚠️  Skipped {len(skipped_birds)} birds due to quality issues:")
        for bird in skipped_birds:
            print(f"   - {bird}")
    
    return np.array(X), np.array(y), species_labels, samples_counts

# ====== LOAD DATA ======
X, y, species_labels, samples_counts = load_audio_with_validation()

NUM_CLASSES = len(species_labels)

if NUM_CLASSES < 5:
    print(f"\n❌ ERROR: Only {NUM_CLASSES} birds with valid audio")
    print("   Need at least 5 birds for training")
    print("   Check your dataset and audio quality")
    exit()

print(f"\n{'='*80}")
print("✅ DATASET LOADED AND VALIDATED")
print(f"{'='*80}")
print(f"   Classes: {NUM_CLASSES}")
print(f"   Total valid samples: {len(X)}")
print(f"   Avg per class: {len(X)/NUM_CLASSES:.1f}")
print(f"   Shape: {X.shape}")
print(f"{'='*80}\n")

# Show distribution
print("📊 Sample Distribution:")
for i, (bird, count) in enumerate(zip(species_labels, samples_counts), 1):
    print(f"   {i:2d}. {bird:30s}: {count:3d} samples")
print()

# ====== SAVE LABELS ======
audio_labels_data = {
    "labels": species_labels,
    "num_classes": NUM_CLASSES,
    "samples_per_species": samples_counts,
    "total_samples": len(X)
}

with open(os.path.join(OUTPUT_PATH, 'audio_labels.json'), 'w') as f:
    json.dump(audio_labels_data, f, indent=2)

print("✅ Saved: audio_labels.json\n")

# ====== PREPARE DATA ======
print("🔀 Preparing training data...")

y_categorical = keras.utils.to_categorical(y, NUM_CLASSES)

# Stratified split to ensure each class in both train and val
from sklearn.model_selection import train_test_split
X_train, X_val, y_train, y_val = train_test_split(
    X, y_categorical, test_size=0.15, stratify=y, random_state=42
)

print(f"   Training: {len(X_train)}")
print(f"   Validation: {len(X_val)}\n")

# ====== BUILD BETTER MODEL ======
print("🏗️  Building improved model...\n")

# Simpler, more robust architecture
model = keras.Sequential([
    # Block 1
    layers.Conv2D(16, (3, 3), activation='relu', padding='same', input_shape=(224, 224, 3)),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.2),
    
    # Block 2
    layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    # Block 3
    layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.3),
    
    # Block 4
    layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.GlobalAveragePooling2D(),  # Instead of MaxPool + Flatten
    
    # Classifier - simple and robust
    layers.Dense(128, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.5),
    layers.Dense(NUM_CLASSES, activation='softmax')
], name='ImprovedAudioModel')

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=min(5, NUM_CLASSES), name='top_5')]
)

model.summary()

# ====== TRAIN WITH BETTER CALLBACKS ======
print(f"\n🎓 Training on {NUM_CLASSES} birds (this may take 1-2 hours)...\n")

callbacks = [
    keras.callbacks.ModelCheckpoint(
        'best_audio_improved.h5',
        save_best_only=True,
        monitor='val_accuracy',
        mode='max',
        verbose=1
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=20,  # More patient
        min_lr=1e-8,
        verbose=1
    ),
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=50,  # Much more patient
        restore_best_weights=True,
        verbose=1
    ),
    keras.callbacks.CSVLogger('training_log_improved.csv')
]

# Heavy augmentation
datagen = tf.keras.preprocessing.image.ImageDataGenerator(
    rotation_range=30,
    width_shift_range=0.3,
    height_shift_range=0.3,
    horizontal_flip=True,
    vertical_flip=True,
    zoom_range=0.2,
    shear_range=0.15,
    fill_mode='nearest'
)

history = model.fit(
    datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

model.load_weights('best_audio_improved.h5')

# ====== EVALUATE ======
print("\n📊 Final Evaluation...\n")

results = model.evaluate(X_val, y_val, verbose=0)

print(f"\n{'='*80}")
print("🎯 FINAL RESULTS")
print(f"{'='*80}")
print(f"   Validation Accuracy: {results[1]:.2%}")
print(f"   Top-5 Accuracy: {results[2]:.2%}")
print(f"   Loss: {results[0]:.4f}")
print(f"{'='*80}\n")

# Per-class accuracy
print("📊 Per-Bird Accuracy:")
predictions = model.predict(X_val, verbose=0)
y_pred = np.argmax(predictions, axis=1)
y_true = np.argmax(y_val, axis=1)

for i, bird in enumerate(species_labels):
    mask = y_true == i
    if mask.sum() > 0:
        acc = (y_pred[mask] == i).mean()
        status = "✅" if acc >= 0.7 else "⚠️" if acc >= 0.5 else "❌"
        print(f"   {status} {i+1:2d}. {bird:30s}: {acc:.1%}")
print()

# Check if successful
if results[1] >= 0.70:
    print("✅ GREAT! Accuracy > 70%")
elif results[1] >= 0.50:
    print("⚠️  OKAY - Accuracy 50-70%, usable but could be better")
else:
    print("❌ LOW ACCURACY - Check data quality with check_audio_quality.py")

# ====== CONVERT TO TFLITE ======
print("\n📦 Converting to TFLite...\n")

converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]

def representative_dataset():
    for i in range(min(100, len(X_train))):
        yield [X_train[i:i+1].astype(np.float32)]

converter.representative_dataset = representative_dataset
converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type = tf.float32
converter.inference_output_type = tf.float32

tflite_model = converter.convert()

model_path = os.path.join(OUTPUT_PATH, 'bird_audio_model_quantized.tflite')
with open(model_path, 'wb') as f:
    f.write(tflite_model)

model_size = len(tflite_model) / (1024 * 1024)
print(f"✅ Saved: bird_audio_model_quantized.tflite ({model_size:.1f} MB)\n")

# ====== TEST TFLITE ======
print("🧪 Testing TFLite model...\n")

interpreter = tf.lite.Interpreter(model_path=model_path)
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

correct = 0
for i in range(len(X_val)):
    interpreter.set_tensor(input_details[0]['index'], X_val[i:i+1])
    interpreter.invoke()
    pred = interpreter.get_tensor(output_details[0]['index'])
    
    if np.argmax(pred[0]) == np.argmax(y_val[i]):
        correct += 1

tflite_acc = correct / len(X_val)
print(f"✅ TFLite accuracy: {tflite_acc:.2%}\n")

# ====== SAVE INFO ======
model_info = {
    "model_name": f"Improved Audio Model ({NUM_CLASSES} birds)",
    "num_classes": NUM_CLASSES,
    "species": species_labels,
    "samples_per_species": samples_counts,
    "validation_accuracy": float(results[1]),
    "top5_accuracy": float(results[2]),
    "tflite_accuracy": float(tflite_acc),
    "model_size_mb": float(model_size),
    "training_config": {
        "batch_size": BATCH_SIZE,
        "learning_rate": LEARNING_RATE,
        "epochs_trained": len(history.history['loss'])
    }
}

with open(os.path.join(OUTPUT_PATH, 'audio_model_info.json'), 'w') as f:
    json.dump(model_info, f, indent=2)

# ====== SUMMARY ======
print("\n" + "="*80)
print("🎉 TRAINING COMPLETE!")
print("="*80)
print(f"✅ Model accuracy: {results[1]:.2%}")
print(f"✅ TFLite accuracy: {tflite_acc:.2%}")
print(f"✅ Trained on {NUM_CLASSES} birds")
print()

if results[1] >= 0.70:
    print("🎯 SUCCESS! Model is ready for demo!")
    print("   Deploy to Flutter and test")
elif results[1] >= 0.50:
    print("⚠️  USABLE but not great")
    print("   Consider:")
    print("   - Training longer (increase EPOCHS)")
    print("   - Cleaning dataset (remove bad audio)")
    print("   - Training on fewer, higher-quality birds")
else:
    print("❌ LOW ACCURACY - Data quality issues")
    print("   Run: python check_audio_quality.py")
    print("   Clean dataset and try again")

print("="*80)