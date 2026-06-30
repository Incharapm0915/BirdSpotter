"""
Train on Most Distinct Birds
These birds were selected to sound DIFFERENT from each other!
Based on acoustic analysis of 114 birds
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import librosa
import numpy as np
import json
import os
from tqdm import tqdm
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

# TOP 10 MOST DISTINCT BIRDS (from acoustic analysis)
# These birds sound MAXIMALLY DIFFERENT from each other!
TOP_10_BIRDS = [
    '143.Caspian_Tern',
    '149.Brown_Thrasher',
    '198.Rock_Wren',
    '026.Bronzed_Cowbird',
    '142.Black_Tern',
    '069.Rufous_Hummingbird',
    '080.Green_Kingfisher',
    '096.Hooded_Oriole',
    '197.Marsh_Wren',
    '062.Herring_Gull',
]

# TOP 15 for more variety
TOP_15_BIRDS = [
    '143.Caspian_Tern',
    '149.Brown_Thrasher',
    '198.Rock_Wren',
    '026.Bronzed_Cowbird',
    '142.Black_Tern',
    '069.Rufous_Hummingbird',
    '080.Green_Kingfisher',
    '096.Hooded_Oriole',
    '197.Marsh_Wren',
    '062.Herring_Gull',
    '028.Brown_Creeper',
    '121.Grasshopper_Sparrow',
    '122.Grasshopper_Sparrow',
    '044.Frigatebird',
    '109.American_Redstart',
]

DEMO_BIRDS = TOP_10_BIRDS  # Change to TOP_15_BIRDS for more variety

DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
OUTPUT_PATH = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'
SAMPLE_RATE = 22050
DURATION = 5
BATCH_SIZE = 8
EPOCHS = 200
LEARNING_RATE = 0.0001

print("="*80)
print(f"🎯 Training on {len(DEMO_BIRDS)} MOST DISTINCT birds")
print("="*80)
print("These birds were scientifically selected to be MAXIMALLY DIFFERENT")
print("Expected accuracy: 75-90%")
print("="*80)
print()

os.makedirs(OUTPUT_PATH, exist_ok=True)

def audio_to_spectrogram(path):
    """Convert audio to mel-spectrogram"""
    try:
        y, sr = librosa.load(path, sr=SAMPLE_RATE, duration=DURATION)
        if len(y) < 1000:
            return None
        
        if len(y) < SAMPLE_RATE * DURATION:
            y = np.pad(y, (0, SAMPLE_RATE * DURATION - len(y)))
        
        mel = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128, hop_length=512)
        mel_db = librosa.power_to_db(mel, ref=np.max)
        mel_norm = (mel_db - mel_db.min()) / (mel_db.max() - mel_db.min() + 1e-8)
        mel_resize = tf.image.resize(mel_norm[..., np.newaxis], (224, 224)).numpy().squeeze()
        
        return np.stack([mel_resize] * 3, axis=-1)
    except Exception as e:
        return None

print("🎵 Loading acoustically distinct birds...\n")
X, y, labels, counts = [], [], [], []

for idx, folder in enumerate(DEMO_BIRDS):
    path = os.path.join(DATASET_PATH, folder, 'sounds')
    
    if not os.path.exists(path):
        print(f"❌ {folder}: Not found - SKIPPING")
        continue
    
    name = folder.split('.', 1)[1].replace('_', ' ') if '.' in folder else folder
    files = [f for f in os.listdir(path) if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))]
    
    print(f"📂 {name}: {len(files)} files")
    loaded = 0
    
    for f in tqdm(files, desc="   ", leave=False):
        spec = audio_to_spectrogram(os.path.join(path, f))
        if spec is not None:
            X.append(spec)
            y.append(idx)
            loaded += 1
    
    if loaded > 0:
        labels.append(name)
        counts.append(loaded)
        print(f"   ✅ {loaded} loaded\n")

X, y = np.array(X), np.array(y)
NUM_CLASSES = len(labels)

print(f"✅ {len(X)} samples from {NUM_CLASSES} distinct birds\n")

# Save labels
labels_data = {
    "labels": labels,
    "num_classes": NUM_CLASSES,
    "samples_per_species": counts,
    "note": "Trained on acoustically distinct birds - selected to be maximally different"
}

with open(os.path.join(OUTPUT_PATH, 'audio_labels.json'), 'w', encoding='utf-8') as f:
    json.dump(labels_data, f, indent=2)

print("✅ Saved audio_labels.json\n")

# Prepare data
y_cat = keras.utils.to_categorical(y, NUM_CLASSES)
X_train, X_val, y_train, y_val = train_test_split(
    X, y_cat, test_size=0.15, stratify=y, random_state=42
)

print(f"Train: {len(X_train)} | Val: {len(X_val)}\n")

# Build model
print("🏗️ Building model optimized for distinct birds...\n")

model = keras.Sequential([
    layers.Conv2D(32, 3, activation='relu', padding='same', input_shape=(224,224,3)),
    layers.BatchNormalization(),
    layers.MaxPooling2D(2),
    layers.Dropout(0.25),
    
    layers.Conv2D(64, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(2),
    layers.Dropout(0.3),
    
    layers.Conv2D(128, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D(2),
    layers.Dropout(0.3),
    
    layers.Conv2D(256, 3, activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.GlobalAveragePooling2D(),
    
    layers.Dense(256, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.5),
    layers.Dense(NUM_CLASSES, activation='softmax')
])

model.compile(
    optimizer=keras.optimizers.Adam(LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=min(5, NUM_CLASSES), name='top5')]
)

model.summary()

print("\n🎓 Training on most distinct birds (this will take 40-60 minutes)...\n")

callbacks = [
    keras.callbacks.ModelCheckpoint(
        'best_distinct.h5',
        save_best_only=True,
        monitor='val_accuracy',
        mode='max',
        verbose=1
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=15,
        min_lr=1e-8,
        verbose=1
    ),
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=40,
        restore_best_weights=True,
        verbose=1
    )
]

datagen = tf.keras.preprocessing.image.ImageDataGenerator(
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    horizontal_flip=True,
    zoom_range=0.15
)

history = model.fit(
    datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

model.load_weights('best_distinct.h5')

# Evaluate
print("\n📊 Final Evaluation...\n")
results = model.evaluate(X_val, y_val, verbose=0)

print(f"\n{'='*80}")
print("🎯 FINAL RESULTS")
print(f"{'='*80}")
print(f"   Validation Accuracy: {results[1]:.2%}")
print(f"   Top-5 Accuracy: {results[2]:.2%}")
print(f"{'='*80}\n")

# Per-bird accuracy
print("📊 Per-Bird Accuracy:")
preds = np.argmax(model.predict(X_val, verbose=0), axis=1)
y_true = np.argmax(y_val, axis=1)

for i, bird in enumerate(labels):
    mask = y_true == i
    if mask.sum() > 0:
        acc = (preds[mask] == i).mean()
        status = '✅' if acc >= 0.7 else '⚠️' if acc >= 0.5 else '❌'
        print(f"   {status} {bird:40s}: {acc:.1%}")

print()

# Check overall success
if results[1] >= 0.75:
    print("🎉 EXCELLENT! Accuracy > 75%")
    print("   Model is ready for demo!")
elif results[1] >= 0.60:
    print("✅ GOOD! Accuracy 60-75%")
    print("   Usable for demo, could be better with more training")
else:
    print("⚠️ MODERATE accuracy 50-60%")
    print("   Try training longer or using TOP_15_BIRDS")

# Save TFLite
print("\n📦 Converting to TFLite...\n")

converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]

def rep_data():
    for i in range(min(100, len(X_train))):
        yield [X_train[i:i+1].astype(np.float32)]

converter.representative_dataset = rep_data
converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type = tf.float32
converter.inference_output_type = tf.float32

tflite = converter.convert()
model_path = os.path.join(OUTPUT_PATH, 'bird_audio_model_quantized.tflite')

with open(model_path, 'wb') as f:
    f.write(tflite)

model_size = len(tflite) / (1024 * 1024)
print(f"✅ Saved: bird_audio_model_quantized.tflite ({model_size:.1f} MB)")

# Save info
info = {
    "model_name": f"Distinct Birds Audio Model ({NUM_CLASSES} species)",
    "num_classes": NUM_CLASSES,
    "species": labels,
    "samples_per_species": counts,
    "validation_accuracy": float(results[1]),
    "top5_accuracy": float(results[2]),
    "model_size_mb": float(model_size),
    "note": "Trained on acoustically distinct birds"
}

with open(os.path.join(OUTPUT_PATH, 'audio_model_info.json'), 'w', encoding='utf-8') as f:
    json.dump(info, f, indent=2)

print(f"\n{'='*80}")
print("🎉 TRAINING COMPLETE!")
print(f"{'='*80}")
print(f"✅ Model accuracy: {results[1]:.2%}")
print(f"✅ Trained on {NUM_CLASSES} acoustically distinct birds")
print()
print("🎯 These birds were selected to be MAXIMALLY DIFFERENT")
print("   This should give MUCH better results than random selection!")
print()
print("📱 Next: Deploy to Flutter")
print(f"   1. Copy bird_audio_model_quantized.tflite to assets/models/")
print(f"   2. Copy audio_labels.json to assets/models/")
print(f"   3. Test with these {NUM_CLASSES} birds!")
print(f"{'='*80}")