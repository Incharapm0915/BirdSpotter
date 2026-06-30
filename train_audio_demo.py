"""
Train Audio Model for DEMO
Trains ONLY on top 20-30 birds with most audio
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

# Configuration
DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
OUTPUT_PATH = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'
SAMPLE_RATE = 22050
DURATION = 5
N_MELS = 128
HOP_LENGTH = 512
BATCH_SIZE = 16  # Smaller batch for small dataset
EPOCHS = 100  # More epochs since dataset is smaller

# Choose how many top birds to train on
TOP_N_BIRDS = 20  # Change to 30 if you want more variety

print("="*70)
print("🎯 TRAINING AUDIO MODEL FOR DEMO")
print("="*70)
print(f"📊 Training on TOP {TOP_N_BIRDS} birds with most audio")
print(f"🎯 Target: 60-75% accuracy")
print()

os.makedirs(OUTPUT_PATH, exist_ok=True)

def audio_to_melspectrogram(audio_path):
    """Convert audio to mel-spectrogram"""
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
            mel_spec_norm[..., np.newaxis], (224, 224)
        ).numpy().squeeze()
        
        mel_spec_rgb = np.stack([mel_spec_resized] * 3, axis=-1)
        return mel_spec_rgb
    except:
        return None

def get_top_birds_with_audio():
    """Get top N birds with most audio"""
    audio_counts = []
    
    for folder in sorted(os.listdir(DATASET_PATH)):
        if not os.path.isdir(os.path.join(DATASET_PATH, folder)):
            continue
        
        sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
        if not os.path.exists(sounds_path):
            continue
        
        audio_files = [f for f in os.listdir(sounds_path) 
                      if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))]
        
        if audio_files:
            audio_counts.append({
                'folder': folder,
                'count': len(audio_files)
            })
    
    # Sort by count and take top N
    audio_counts.sort(key=lambda x: x['count'], reverse=True)
    return [b['folder'] for b in audio_counts[:TOP_N_BIRDS]]

def load_demo_audio_dataset():
    """Load audio only from top N birds"""
    top_birds = get_top_birds_with_audio()
    
    print(f"📋 Selected {len(top_birds)} birds for training:")
    for i, bird in enumerate(top_birds, 1):
        name = bird.split('.', 1)[1].replace('_', ' ') if '.' in bird else bird
        print(f"   {i}. {name}")
    print()
    
    X = []
    y = []
    species_labels = []
    
    for class_idx, folder in enumerate(tqdm(top_birds, desc="Processing audio")):
        sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
        
        # Get clean name
        clean_name = folder.split('.', 1)[1].replace('_', ' ') if '.' in folder else folder
        species_labels.append(clean_name)
        
        # Get all audio files
        audio_files = [f for f in os.listdir(sounds_path) 
                      if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))]
        
        print(f"   {clean_name}: {len(audio_files)} audio files")
        
        # Process ALL audio files (no limit since we have fewer birds)
        for audio_file in audio_files:
            audio_path = os.path.join(sounds_path, audio_file)
            spec = audio_to_melspectrogram(audio_path)
            
            if spec is not None:
                X.append(spec)
                y.append(class_idx)
    
    return np.array(X), np.array(y), species_labels

# Load dataset
print("🎵 Loading audio dataset...")
X, y, species_labels = load_demo_audio_dataset()

NUM_CLASSES = len(species_labels)

print(f"\n✅ Dataset loaded:")
print(f"   Species: {NUM_CLASSES}")
print(f"   Total samples: {len(X)}")
print(f"   Avg per species: {len(X)/NUM_CLASSES:.1f}")
print(f"   Shape: {X.shape}")

# Save labels
audio_labels_data = {"labels": species_labels}
with open(os.path.join(OUTPUT_PATH, 'audio_labels.json'), 'w') as f:
    json.dump(audio_labels_data, f, indent=2)
print(f"✅ Saved audio_labels.json")

# Convert to categorical
y_categorical = keras.utils.to_categorical(y, NUM_CLASSES)

# Split dataset (80/20)
split_idx = int(0.8 * len(X))
indices = np.random.permutation(len(X))
X_train, X_val = X[indices[:split_idx]], X[indices[split_idx:]]
y_train, y_val = y_categorical[indices[:split_idx]], y_categorical[indices[split_idx:]]

print(f"✅ Training: {len(X_train)} | Validation: {len(X_val)}")

# Build model (simpler for small dataset)
print("\n🏗️ Building model...")

model = keras.Sequential([
    layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
    layers.MaxPooling2D((2, 2)),
    layers.BatchNormalization(),
    
    layers.Conv2D(64, (3, 3), activation='relu'),
    layers.MaxPooling2D((2, 2)),
    layers.BatchNormalization(),
    
    layers.Conv2D(128, (3, 3), activation='relu'),
    layers.MaxPooling2D((2, 2)),
    layers.BatchNormalization(),
    
    layers.Flatten(),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.5),
    layers.Dense(NUM_CLASSES, activation='softmax')
])

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=min(5, NUM_CLASSES), name='top_5_accuracy')]
)

model.summary()

# Train
print(f"\n🎓 Training on {NUM_CLASSES} birds...")

callbacks = [
    keras.callbacks.ModelCheckpoint('best_demo_audio.h5', save_best_only=True, monitor='val_accuracy'),
    keras.callbacks.ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=1e-7),
    keras.callbacks.EarlyStopping(monitor='val_loss', patience=15, restore_best_weights=True)
]

# Heavy data augmentation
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

model.load_weights('best_demo_audio.h5')

# Evaluate
print("\n📊 Evaluating...")
results = model.evaluate(X_val, y_val)

print(f"\n🎯 FINAL RESULTS:")
print(f"   Accuracy: {results[1]:.2%}")
print(f"   Top-5 Accuracy: {results[2]:.2%}")

# Convert to TFLite
print("\n📦 Converting to TFLite...")

converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

model_path = os.path.join(OUTPUT_PATH, 'bird_audio_model_quantized.tflite')
with open(model_path, 'wb') as f:
    f.write(tflite_model)

print(f"✅ Saved: bird_audio_model_quantized.tflite")

# Test TFLite
print("\n🧪 Testing TFLite model...")
interpreter = tf.lite.Interpreter(model_path=model_path)
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

correct = 0
for i in range(min(50, len(X_val))):
    interpreter.set_tensor(input_details[0]['index'], X_val[i:i+1])
    interpreter.invoke()
    pred = interpreter.get_tensor(output_details[0]['index'])
    if np.argmax(pred[0]) == np.argmax(y_val[i]):
        correct += 1

tflite_acc = correct / min(50, len(X_val))
print(f"✅ TFLite Accuracy: {tflite_acc:.2%}")

# Save info
info = {
    "model_name": f"Demo Audio Model ({NUM_CLASSES} birds)",
    "num_classes": NUM_CLASSES,
    "species": species_labels,
    "accuracy": float(results[1]),
    "top5_accuracy": float(results[2]),
    "tflite_accuracy": float(tflite_acc),
    "training_samples": len(X_train)
}

with open(os.path.join(OUTPUT_PATH, 'audio_model_info.json'), 'w') as f:
    json.dump(info, f, indent=2)

print("\n" + "="*70)
print("🎉 DEMO AUDIO MODEL COMPLETE!")
print("="*70)
print(f"✅ Trained on: {NUM_CLASSES} birds")
print(f"✅ Accuracy: {results[1]:.2%}")
print(f"✅ Top-5 Accuracy: {results[2]:.2%}")
print()
print("🎯 FOR YOUR DEMO:")
print(f"   Only test with these {NUM_CLASSES} birds!")
print("   They are the ones with most audio files")
print()
print("📱 Next: Run your Flutter app and test audio with these birds!")
print("="*70)