"""
Find Most DISTINCT Birds - FIXED VERSION
Lower threshold + better error handling
"""

import os
import librosa
import numpy as np
from tqdm import tqdm
from sklearn.metrics.pairwise import cosine_similarity
import json

DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
MIN_SAMPLES = 10  # ← LOWERED from 15 to 10

print("="*80)
print("🔍 FINDING MOST DISTINCT BIRDS - FIXED VERSION")
print("="*80)
print(f"📁 Dataset: {DATASET_PATH}")
print(f"📊 Minimum samples: {MIN_SAMPLES}")
print("="*80)
print()

# Check if dataset exists
if not os.path.exists(DATASET_PATH):
    print(f"❌ ERROR: Dataset path not found!")
    print(f"   Path: {DATASET_PATH}")
    print()
    print("💡 FIX: Update DATASET_PATH in this script to your actual path")
    exit()

def extract_simple_features(audio_path):
    """Extract simple but effective audio features"""
    try:
        y, sr = librosa.load(audio_path, sr=22050, duration=5)
        
        if len(y) < 1000:  # Too short
            return None
        
        # Simple but effective features
        features = []
        
        # 1. Spectral features (captures pitch/tone)
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        features.extend([np.mean(spectral_centroids), np.std(spectral_centroids)])
        
        # 2. Zero crossing rate (captures rhythm)
        zcr = librosa.feature.zero_crossing_rate(y)[0]
        features.extend([np.mean(zcr), np.std(zcr)])
        
        # 3. MFCC (captures timbre)
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        for mfcc in mfccs[:5]:  # Just first 5
            features.append(np.mean(mfcc))
        
        # 4. Energy
        rms = librosa.feature.rms(y=y)[0]
        features.extend([np.mean(rms), np.std(rms)])
        
        return np.array(features)
        
    except Exception as e:
        return None

def analyze_bird_simple(sounds_path, bird_name):
    """Simple analysis of bird audio"""
    if not os.path.exists(sounds_path):
        return None
    
    audio_files = [f for f in os.listdir(sounds_path)
                   if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac', '.m4a'))]
    
    if len(audio_files) < MIN_SAMPLES:
        return None
    
    # Extract features from up to 5 samples
    features_list = []
    
    for audio_file in audio_files[:5]:
        audio_path = os.path.join(sounds_path, audio_file)
        features = extract_simple_features(audio_path)
        
        if features is not None:
            features_list.append(features)
    
    if len(features_list) == 0:
        return None
    
    # Average features
    avg_features = np.mean(features_list, axis=0)
    
    return {
        'name': bird_name,
        'features': avg_features,
        'num_samples': len(audio_files)
    }

# ====== ANALYZE ALL BIRDS ======
print("📊 Scanning dataset...\n")

bird_folders = sorted([f for f in os.listdir(DATASET_PATH)
                      if os.path.isdir(os.path.join(DATASET_PATH, f))])

print(f"Found {len(bird_folders)} folders")
print()

birds_data = []

for folder in tqdm(bird_folders, desc="Analyzing"):
    folder_path = os.path.join(DATASET_PATH, folder)
    sounds_path = os.path.join(folder_path, 'sounds')
    
    # Clean name
    if '.' in folder:
        clean_name = folder.split('.', 1)[1].replace('_', ' ')
    else:
        clean_name = folder.replace('_', ' ')
    
    bird_info = analyze_bird_simple(sounds_path, clean_name)
    
    if bird_info:
        bird_info['folder_name'] = folder
        birds_data.append(bird_info)

print(f"\n✅ Found {len(birds_data)} birds with {MIN_SAMPLES}+ audio samples")
print()

if len(birds_data) < 5:
    print(f"❌ ERROR: Only found {len(birds_data)} birds with {MIN_SAMPLES}+ samples")
    print()
    print("💡 SOLUTIONS:")
    print("   1. Lower MIN_SAMPLES (edit line 13 in this script)")
    print("   2. Check folder structure - should be:")
    print("      dataset/XXX.Bird_Name/sounds/*.wav")
    print("   3. Download more audio (see guide below)")
    print()
    print("🌐 WHERE TO FIND BIRD AUDIO:")
    print("   • Xeno-canto (xeno-canto.org) - FREE, 700k+ recordings")
    print("   • Macaulay Library (macaulaylibrary.org) - Cornell Lab")
    print("   • BirdNet (birdnet.cornell.edu)")
    exit()

# ====== CALCULATE DISTINCTNESS ======
print("🔬 Calculating acoustic similarity...\n")

feature_matrix = np.array([bird['features'] for bird in birds_data])
similarity_matrix = cosine_similarity(feature_matrix)

for i, bird in enumerate(birds_data):
    other_similarities = [similarity_matrix[i][j] 
                         for j in range(len(birds_data)) if j != i]
    bird['avg_similarity'] = np.mean(other_similarities)

# Sort by lowest similarity (most unique)
birds_data.sort(key=lambda x: x['avg_similarity'])

# ====== SHOW RESULTS ======
print("="*80)
print("🏆 MOST DISTINCT BIRDS (Ranked by Uniqueness)")
print("="*80)
print()

num_to_show = min(30, len(birds_data))

for i, bird in enumerate(birds_data[:num_to_show], 1):
    name = bird['name']
    samples = bird['num_samples']
    uniqueness = (1 - bird['avg_similarity']) * 100
    
    if uniqueness >= 30:
        rating = "⭐⭐⭐"
    elif uniqueness >= 20:
        rating = "⭐⭐"
    else:
        rating = "⭐"
    
    print(f"{i:2d}. {name:45s} ({samples:3d} samples) Uniqueness: {uniqueness:5.1f}% {rating}")

# ====== RECOMMENDATIONS ======
print(f"\n{'='*80}")
print("💡 RECOMMENDED TRAINING SETS")
print(f"{'='*80}\n")

top_10 = birds_data[:10]
top_15 = birds_data[:15]
top_20 = birds_data[:20]

print("🎯 TOP 10 (Best for high accuracy):")
print("-" * 80)
for bird in top_10:
    print(f"   '{bird['folder_name']}',")

print("\n🎯 TOP 15 (Good balance):")
print("-" * 80)
for bird in top_15:
    print(f"   '{bird['folder_name']}',")

print("\n🎯 TOP 20 (Maximum variety):")
print("-" * 80)
for bird in top_20:
    print(f"   '{bird['folder_name']}',")

# ====== CREATE TRAINING SCRIPT ======
print(f"\n{'='*80}")
print("📝 CREATING TRAINING SCRIPT")
print(f"{'='*80}\n")

top_10_list = [f"'{bird['folder_name']}'" for bird in top_10]
top_15_list = [f"'{bird['folder_name']}'" for bird in top_15]

script = f'''"""
Train on Most Distinct Birds
Auto-generated - these birds are selected to sound DIFFERENT
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
import librosa, numpy as np, json, os
from tqdm import tqdm
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

# Most distinct birds (ranked by acoustic uniqueness)
TOP_10_BIRDS = [
{chr(10).join('    ' + b + ',' for b in top_10_list)}
]

TOP_15_BIRDS = [
{chr(10).join('    ' + b + ',' for b in top_15_list)}
]

DEMO_BIRDS = TOP_10_BIRDS  # ← Change to TOP_15_BIRDS for more variety

DATASET_PATH = r'{DATASET_PATH}'
OUTPUT_PATH = r'D:\\vinuu\\Biids\\bird_identifier_pro\\assets\\models'
SAMPLE_RATE = 22050
DURATION = 5
BATCH_SIZE = 8
EPOCHS = 200
LEARNING_RATE = 0.0001

print("="*80)
print(f"🎯 Training on {{len(DEMO_BIRDS)}} MOST DISTINCT birds")
print("="*80)

os.makedirs(OUTPUT_PATH, exist_ok=True)

def audio_to_spectrogram(path):
    try:
        y, sr = librosa.load(path, sr=SAMPLE_RATE, duration=DURATION)
        if len(y) < 1000: return None
        if len(y) < SAMPLE_RATE * DURATION:
            y = np.pad(y, (0, SAMPLE_RATE * DURATION - len(y)))
        mel = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128, hop_length=512)
        mel_db = librosa.power_to_db(mel, ref=np.max)
        mel_norm = (mel_db - mel_db.min()) / (mel_db.max() - mel_db.min() + 1e-8)
        mel_resize = tf.image.resize(mel_norm[..., np.newaxis], (224, 224)).numpy().squeeze()
        return np.stack([mel_resize] * 3, axis=-1)
    except:
        return None

print("🎵 Loading distinct birds...\\n")
X, y, labels, counts = [], [], [], []

for idx, folder in enumerate(DEMO_BIRDS):
    path = os.path.join(DATASET_PATH, folder, 'sounds')
    if not os.path.exists(path): continue
    
    name = folder.split('.', 1)[1].replace('_', ' ') if '.' in folder else folder
    files = [f for f in os.listdir(path) if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))]
    
    print(f"📂 {{name}}: {{len(files)}} files")
    loaded = 0
    for f in tqdm(files, leave=False):
        spec = audio_to_spectrogram(os.path.join(path, f))
        if spec is not None:
            X.append(spec)
            y.append(idx)
            loaded += 1
    
    if loaded > 0:
        labels.append(name)
        counts.append(loaded)
        print(f"   ✅ {{loaded}} loaded\\n")

X, y = np.array(X), np.array(y)
NUM_CLASSES = len(labels)

print(f"✅ {{len(X)}} samples from {{NUM_CLASSES}} birds\\n")

# Save labels
with open(os.path.join(OUTPUT_PATH, 'audio_labels.json'), 'w') as f:
    json.dump({{"labels": labels, "num_classes": NUM_CLASSES, "samples_per_species": counts}}, f, indent=2)

# Prepare data
y_cat = keras.utils.to_categorical(y, NUM_CLASSES)
X_train, X_val, y_train, y_val = train_test_split(X, y_cat, test_size=0.15, stratify=y, random_state=42)

print(f"Train: {{len(X_train)}} | Val: {{len(X_val)}}\\n")

# Model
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

print("🎓 Training...\\n")

callbacks = [
    keras.callbacks.ModelCheckpoint('best_distinct.h5', save_best_only=True, monitor='val_accuracy'),
    keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=15),
    keras.callbacks.EarlyStopping(monitor='val_loss', patience=40, restore_best_weights=True)
]

datagen = tf.keras.preprocessing.image.ImageDataGenerator(
    rotation_range=20, width_shift_range=0.2, height_shift_range=0.2,
    horizontal_flip=True, zoom_range=0.15
)

model.fit(
    datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

model.load_weights('best_distinct.h5')

# Evaluate
results = model.evaluate(X_val, y_val, verbose=0)
print(f"\\n🎯 RESULTS: Accuracy={{results[1]:.1%}}, Top-5={{results[2]:.1%}}\\n")

# Per-bird
preds = np.argmax(model.predict(X_val, verbose=0), axis=1)
y_true = np.argmax(y_val, axis=1)

for i, bird in enumerate(labels):
    mask = y_true == i
    if mask.sum() > 0:
        acc = (preds[mask] == i).mean()
        print(f"   {{'✅' if acc >= 0.7 else '⚠️'}} {{bird:40s}}: {{acc:.1%}}")

# Save TFLite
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
with open(os.path.join(OUTPUT_PATH, 'bird_audio_model_quantized.tflite'), 'wb') as f:
    f.write(tflite)

print(f"\\n✅ Done! Model saved to {{OUTPUT_PATH}}")
'''

with open('train_distinct_birds.py', 'w') as f:
    f.write(script)

print("✅ Created: train_distinct_birds.py")

# Save results
with open('distinct_birds_analysis.json', 'w') as f:
    json.dump({
        'total_analyzed': len(birds_data),
        'top_10': [{'name': b['name'], 'folder': b['folder_name'], 
                   'samples': b['num_samples'], 
                   'uniqueness': float((1-b['avg_similarity'])*100)} 
                  for b in top_10]
    }, f, indent=2)

print("✅ Saved: distinct_birds_analysis.json")

print(f"\n{'='*80}")
print("🎉 ANALYSIS COMPLETE!")
print(f"{'='*80}")
print(f"✅ Found {{len(birds_data)}} birds with audio")
print(f"✅ Identified top {{min(20, len(birds_data))}} most distinct")
print()
print("📋 NEXT STEP:")
print("   python train_distinct_birds.py")
print()
print("🎯 Expected accuracy: 75-90% (these birds sound DIFFERENT!)")
print(f"{'='*80}")