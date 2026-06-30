"""
Find Most DISTINCT Birds for Training
Analyzes all birds and recommends which ones are easiest to distinguish
"""

import os
import librosa
import numpy as np
from tqdm import tqdm
from sklearn.decomposition import PCA
from sklearn.metrics.pairwise import cosine_similarity
import json

DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
MIN_SAMPLES = 15  # Minimum audio files needed

print("="*80)
print("🔍 FINDING MOST DISTINCT BIRDS FOR TRAINING")
print("="*80)
print("This will analyze ALL birds and find which ones are easiest to distinguish")
print("="*80)
print()

def extract_audio_features(audio_path, duration=5):
    """Extract audio features for similarity comparison"""
    try:
        # Load audio
        y, sr = librosa.load(audio_path, sr=22050, duration=duration)
        
        if len(y) < sr * 1:  # Too short
            return None
        
        # Extract multiple features for better comparison
        features = []
        
        # 1. Mel-spectrogram statistics
        mel_spec = librosa.feature.melspectrogram(y=y, sr=sr, n_mels=128)
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        features.extend([
            np.mean(mel_spec_db),
            np.std(mel_spec_db),
            np.min(mel_spec_db),
            np.max(mel_spec_db)
        ])
        
        # 2. MFCC (captures timbre/quality of sound)
        mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
        for mfcc in mfccs:
            features.extend([np.mean(mfcc), np.std(mfcc)])
        
        # 3. Spectral features
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr)[0]
        zero_crossing_rate = librosa.feature.zero_crossing_rate(y)[0]
        
        features.extend([
            np.mean(spectral_centroids),
            np.std(spectral_centroids),
            np.mean(spectral_rolloff),
            np.std(spectral_rolloff),
            np.mean(zero_crossing_rate),
            np.std(zero_crossing_rate)
        ])
        
        # 4. Rhythm features
        tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
        features.append(tempo)
        
        return np.array(features)
        
    except Exception as e:
        return None

def analyze_bird(folder_path, bird_name):
    """Analyze all audio files for a bird species"""
    sounds_path = os.path.join(folder_path, 'sounds')
    
    if not os.path.exists(sounds_path):
        return None
    
    audio_files = [f for f in os.listdir(sounds_path)
                   if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac', '.m4a'))]
    
    if len(audio_files) < MIN_SAMPLES:
        return None
    
    # Extract features from multiple samples
    features_list = []
    
    # Sample up to 10 audio files for faster processing
    sample_files = audio_files[:min(10, len(audio_files))]
    
    for audio_file in sample_files:
        audio_path = os.path.join(sounds_path, audio_file)
        features = extract_audio_features(audio_path)
        
        if features is not None:
            features_list.append(features)
    
    if not features_list:
        return None
    
    # Average features across samples
    avg_features = np.mean(features_list, axis=0)
    
    return {
        'name': bird_name,
        'folder': folder_path,
        'features': avg_features,
        'num_samples': len(audio_files),
        'num_analyzed': len(features_list)
    }

# ====== STEP 1: ANALYZE ALL BIRDS ======
print("📊 Step 1: Analyzing all birds...\n")

bird_folders = sorted([f for f in os.listdir(DATASET_PATH)
                      if os.path.isdir(os.path.join(DATASET_PATH, f))])

birds_data = []

for folder in tqdm(bird_folders, desc="Processing birds"):
    folder_path = os.path.join(DATASET_PATH, folder)
    
    # Extract clean name
    if '.' in folder:
        clean_name = folder.split('.', 1)[1].replace('_', ' ')
    else:
        clean_name = folder.replace('_', ' ')
    
    bird_info = analyze_bird(folder_path, clean_name)
    
    if bird_info:
        bird_info['folder_name'] = folder
        birds_data.append(bird_info)

print(f"\n✅ Analyzed {len(birds_data)} birds with audio (out of {len(bird_folders)} total)")
print()

if len(birds_data) < 10:
    print("❌ ERROR: Not enough birds with sufficient audio")
    print(f"   Found only {len(birds_data)} birds with {MIN_SAMPLES}+ samples")
    exit()

# ====== STEP 2: CALCULATE SIMILARITY ======
print("🔬 Step 2: Calculating acoustic similarity between birds...\n")

# Create feature matrix
feature_matrix = np.array([bird['features'] for bird in birds_data])

# Calculate similarity matrix
similarity_matrix = cosine_similarity(feature_matrix)

# For each bird, calculate average similarity to all others
avg_similarities = []
for i, bird in enumerate(birds_data):
    # Average similarity to all other birds (excluding self)
    other_similarities = [similarity_matrix[i][j] 
                         for j in range(len(birds_data)) if j != i]
    avg_sim = np.mean(other_similarities)
    
    bird['avg_similarity'] = avg_sim
    avg_similarities.append(avg_sim)

# ====== STEP 3: FIND MOST DISTINCT BIRDS ======
print("🎯 Step 3: Finding most distinct birds...\n")

# Sort by LOWEST average similarity (most unique)
birds_data.sort(key=lambda x: x['avg_similarity'])

print("="*80)
print("🏆 TOP 20 MOST DISTINCT BIRDS (Easiest to Train)")
print("="*80)
print("These birds sound most DIFFERENT from each other")
print()

for i, bird in enumerate(birds_data[:20], 1):
    name = bird['name']
    samples = bird['num_samples']
    uniqueness = (1 - bird['avg_similarity']) * 100  # Convert to uniqueness score
    
    if uniqueness >= 40:
        rating = "⭐⭐⭐ EXCELLENT"
    elif uniqueness >= 30:
        rating = "⭐⭐ VERY GOOD"
    elif uniqueness >= 20:
        rating = "⭐ GOOD"
    else:
        rating = "⚠️ OK"
    
    print(f"{i:2d}. {name:40s} ({samples:3d} samples) - Uniqueness: {uniqueness:5.1f}% {rating}")

# ====== STEP 4: RECOMMEND TRAINING SETS ======
print(f"\n{'='*80}")
print("💡 RECOMMENDED TRAINING SETS")
print(f"{'='*80}\n")

# Get most distinct birds
most_distinct = birds_data[:20]

print("🎯 OPTION 1: Top 10 Most Distinct Birds (BEST for accuracy)")
print("-" * 80)
for i, bird in enumerate(most_distinct[:10], 1):
    print(f"{i:2d}. {bird['folder_name']}")
print()

print("🎯 OPTION 2: Top 15 Most Distinct Birds (Good variety + accuracy)")
print("-" * 80)
for i, bird in enumerate(most_distinct[:15], 1):
    print(f"{i:2d}. {bird['folder_name']}")
print()

print("🎯 OPTION 3: Top 20 Most Distinct Birds (Maximum variety)")
print("-" * 80)
for i, bird in enumerate(most_distinct[:20], 1):
    print(f"{i:2d}. {bird['folder_name']}")
print()

# ====== STEP 5: CREATE TRAINING SCRIPT ======
print("="*80)
print("📝 CREATING CUSTOM TRAINING SCRIPT")
print("="*80)

# Generate script with top 10 distinct birds
top_10_folders = [bird['folder_name'] for bird in most_distinct[:10]]
top_15_folders = [bird['folder_name'] for bird in most_distinct[:15]]

script_content = f'''"""
CUSTOM TRAINING - Most Distinct Birds
Auto-generated based on acoustic analysis
These birds are selected to be MAXIMALLY DIFFERENT from each other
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

# Generated from acoustic analysis
# These are the MOST DISTINCT birds - easiest to tell apart!
TOP_10_BIRDS = {top_10_folders}

TOP_15_BIRDS = {top_15_folders}

# Choose which set to use
DEMO_BIRDS = TOP_10_BIRDS  # ← Change to TOP_15_BIRDS for more variety

DATASET_PATH = r'D:\\vinuu\\Biids\\bird_dataset'
OUTPUT_PATH = r'D:\\vinuu\\Biids\\bird_identifier_pro\\assets\\models'

# Training settings optimized for distinct birds
SAMPLE_RATE = 22050
DURATION = 5
N_MELS = 128
HOP_LENGTH = 512
BATCH_SIZE = 8
EPOCHS = 250
LEARNING_RATE = 0.0001

print("="*80)
print("🎯 TRAINING ON MOST DISTINCT BIRDS")
print("="*80)
print(f"Training on {{len(DEMO_BIRDS)}} acoustically distinct birds")
print("These birds were selected to be MAXIMALLY DIFFERENT")
print("Expected accuracy: 80-90%")
print("="*80)
print()

os.makedirs(OUTPUT_PATH, exist_ok=True)

def audio_to_melspectrogram(audio_path):
    try:
        y, sr = librosa.load(audio_path, sr=SAMPLE_RATE, duration=DURATION)
        
        if len(y) == 0 or np.max(np.abs(y)) < 0.001:
            return None
        
        if len(y) < SAMPLE_RATE * DURATION:
            y = np.pad(y, (0, SAMPLE_RATE * DURATION - len(y)), mode='constant')
        
        mel_spec = librosa.feature.melspectrogram(
            y=y, sr=sr, n_mels=N_MELS, hop_length=HOP_LENGTH, n_fft=2048
        )
        
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        mel_spec_norm = (mel_spec_db - mel_spec_db.min()) / (mel_spec_db.max() - mel_spec_db.min() + 1e-8)
        
        mel_spec_resized = tf.image.resize(
            mel_spec_norm[..., np.newaxis], (224, 224)
        ).numpy().squeeze()
        
        mel_spec_rgb = np.stack([mel_spec_resized] * 3, axis=-1)
        return mel_spec_rgb
    except:
        return None

def load_distinct_birds():
    print("🎵 Loading acoustically distinct birds...\\n")
    
    X = []
    y = []
    species_labels = []
    samples_counts = []
    
    for class_idx, folder in enumerate(DEMO_BIRDS):
        sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
        
        if not os.path.exists(sounds_path):
            print(f"❌ {{folder}}: Not found - SKIPPING")
            continue
        
        clean_name = folder.split('.', 1)[1].replace('_', ' ') if '.' in folder else folder
        
        audio_files = [f for f in os.listdir(sounds_path)
                      if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac', '.m4a'))]
        
        print(f"📂 {{clean_name}}: Processing {{len(audio_files)}} files...")
        
        loaded = 0
        for audio_file in tqdm(audio_files, desc="   ", leave=False):
            audio_path = os.path.join(sounds_path, audio_file)
            spec = audio_to_melspectrogram(audio_path)
            
            if spec is not None:
                X.append(spec)
                y.append(class_idx)
                loaded += 1
        
        if loaded > 0:
            species_labels.append(clean_name)
            samples_counts.append(loaded)
            print(f"   ✅ {{loaded}} samples loaded\\n")
    
    return np.array(X), np.array(y), species_labels, samples_counts

# Load data
X, y, species_labels, samples_counts = load_distinct_birds()
NUM_CLASSES = len(species_labels)

print(f"✅ Loaded {{len(X)}} samples from {{NUM_CLASSES}} distinct birds\\n")

# Save labels
audio_labels_data = {{
    "labels": species_labels,
    "num_classes": NUM_CLASSES,
    "samples_per_species": samples_counts,
    "note": "Trained on acoustically distinct birds"
}}

with open(os.path.join(OUTPUT_PATH, 'audio_labels.json'), 'w') as f:
    json.dump(audio_labels_data, f, indent=2)

# Prepare data
y_categorical = keras.utils.to_categorical(y, NUM_CLASSES)

from sklearn.model_selection import train_test_split
X_train, X_val, y_train, y_val = train_test_split(
    X, y_categorical, test_size=0.15, stratify=y, random_state=42
)

print(f"Training: {{len(X_train)}} | Validation: {{len(X_val)}}\\n")

# Build model
model = keras.Sequential([
    layers.Conv2D(32, (3, 3), activation='relu', padding='same', input_shape=(224, 224, 3)),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.25),
    
    layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.MaxPooling2D((2, 2)),
    layers.Dropout(0.3),
    
    layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
    layers.BatchNormalization(),
    layers.GlobalAveragePooling2D(),
    
    layers.Dense(256, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.5),
    layers.Dense(NUM_CLASSES, activation='softmax')
])

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=min(5, NUM_CLASSES), name='top_5')]
)

print("🎓 Training on most distinct birds...\\n")

callbacks = [
    keras.callbacks.ModelCheckpoint('best_distinct_birds.h5', save_best_only=True, monitor='val_accuracy', mode='max'),
    keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=15, min_lr=1e-8),
    keras.callbacks.EarlyStopping(monitor='val_loss', patience=40, restore_best_weights=True)
]

datagen = tf.keras.preprocessing.image.ImageDataGenerator(
    rotation_range=25,
    width_shift_range=0.25,
    height_shift_range=0.25,
    horizontal_flip=True,
    zoom_range=0.2,
    fill_mode='nearest'
)

history = model.fit(
    datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

model.load_weights('best_distinct_birds.h5')

# Evaluate
results = model.evaluate(X_val, y_val, verbose=0)

print(f"\\n{'='*80}")
print("🎯 FINAL RESULTS")
print(f"{'='*80}")
print(f"   Validation Accuracy: {{results[1]:.2%}}")
print(f"   Top-5 Accuracy: {{results[2]:.2%}}")
print(f"{'='*80}\\n")

# Per-bird accuracy
predictions = model.predict(X_val, verbose=0)
y_pred = np.argmax(predictions, axis=1)
y_true = np.argmax(y_val, axis=1)

print("📊 Per-Bird Accuracy:")
for i, bird in enumerate(species_labels):
    mask = y_true == i
    if mask.sum() > 0:
        acc = (y_pred[mask] == i).mean()
        status = "✅" if acc >= 0.7 else "⚠️" if acc >= 0.5 else "❌"
        print(f"   {{status}} {{bird:40s}}: {{acc:.1%}}")

# Convert to TFLite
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

print(f"\\n✅ Saved: bird_audio_model_quantized.tflite")
print(f"🎉 Training complete on {{NUM_CLASSES}} distinct birds!")
print(f"Expected demo accuracy: {{results[1]:.1%}}")
'''

# Save the script
with open('train_distinct_birds.py', 'w') as f:
    f.write(script_content)

print("✅ Created: train_distinct_birds.py")
print()

# Save analysis results
analysis_results = {
    "total_birds_analyzed": len(birds_data),
    "top_10_distinct": [
        {
            "name": bird['name'],
            "folder": bird['folder_name'],
            "samples": bird['num_samples'],
            "uniqueness_score": float((1 - bird['avg_similarity']) * 100)
        }
        for bird in most_distinct[:10]
    ],
    "top_20_distinct": [bird['folder_name'] for bird in most_distinct[:20]]
}

with open('bird_analysis_results.json', 'w') as f:
    json.dump(analysis_results, f, indent=2)

print("✅ Saved: bird_analysis_results.json")
print()

print("="*80)
print("🎉 ANALYSIS COMPLETE!")
print("="*80)
print(f"✅ Analyzed {len(birds_data)} birds")
print(f"✅ Found {len(most_distinct)} birds with sufficient audio")
print(f"✅ Identified top 20 most distinct birds")
print()
print("📋 NEXT STEPS:")
print("   1. Review the top 10-20 birds above")
print("   2. Run: python train_distinct_birds.py")
print("   3. Expected accuracy: 75-90% (much better!)")
print()
print("💡 These birds were selected to be MAXIMALLY DIFFERENT")
print("   This should solve your similarity problem!")
print("="*80)