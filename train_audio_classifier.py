"""
Bird Audio Classifier Training Script
Trains a CNN model on bird audio spectrograms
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
SAMPLE_RATE = 22050
DURATION = 5  # seconds
N_MELS = 128
HOP_LENGTH = 512
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 50
NUM_CLASSES = 200

print("🚀 Starting Bird Audio Classifier Training...")
print(f"📁 Dataset: {DATASET_PATH}")
print(f"📦 Output: {OUTPUT_PATH}")

os.makedirs(OUTPUT_PATH, exist_ok=True)

# Step 1: Extract Audio Features
print("\n📊 Step 1: Processing audio files...")

def audio_to_melspectrogram(audio_path, target_shape=(224, 224)):
    """Convert audio file to mel-spectrogram image"""
    try:
        # Load audio
        y, sr = librosa.load(audio_path, sr=SAMPLE_RATE, duration=DURATION)
        
        # Pad if too short
        if len(y) < SAMPLE_RATE * DURATION:
            y = np.pad(y, (0, SAMPLE_RATE * DURATION - len(y)), mode='constant')
        
        # Create mel-spectrogram
        mel_spec = librosa.feature.melspectrogram(
            y=y, 
            sr=sr, 
            n_mels=N_MELS,
            hop_length=HOP_LENGTH,
            n_fft=2048
        )
        
        # Convert to dB scale
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        
        # Normalize to [0, 1]
        mel_spec_norm = (mel_spec_db - mel_spec_db.min()) / (mel_spec_db.max() - mel_spec_db.min() + 1e-8)
        
        # Resize to target shape
        mel_spec_resized = tf.image.resize(
            mel_spec_norm[..., np.newaxis],
            target_shape
        ).numpy().squeeze()
        
        # Convert to 3-channel image (grayscale replicated)
        mel_spec_rgb = np.stack([mel_spec_resized] * 3, axis=-1)
        
        return mel_spec_rgb
        
    except Exception as e:
        print(f"Error processing {audio_path}: {e}")
        return None

def load_audio_dataset():
    """Load and process all audio files"""
    X = []
    y = []
    bird_folders = sorted([f for f in os.listdir(DATASET_PATH) 
                          if os.path.isdir(os.path.join(DATASET_PATH, f))])
    
    print(f"Found {len(bird_folders)} bird species")
    
    for class_idx, folder in enumerate(tqdm(bird_folders, desc="Processing audio")):
        sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
        
        if not os.path.exists(sounds_path):
            print(f"⚠️ No sounds folder for {folder}")
            continue
        
        audio_files = [f for f in os.listdir(sounds_path) 
                      if f.endswith(('.wav', '.mp3', '.ogg', '.flac'))]
        
        if not audio_files:
            print(f"⚠️ No audio files for {folder}")
            continue
        
        # Process each audio file
        for audio_file in audio_files[:20]:  # Limit to 20 per species for speed
            audio_path = os.path.join(sounds_path, audio_file)
            spec = audio_to_melspectrogram(audio_path)
            
            if spec is not None:
                X.append(spec)
                y.append(class_idx)
    
    return np.array(X), np.array(y), bird_folders

# Load dataset
X, y, bird_names = load_audio_dataset()

# Extract bird names (remove numbers)
bird_names_clean = [name.split('.', 1)[1].replace('_', ' ') if '.' in name else name.replace('_', ' ') 
                   for name in bird_names]

print(f"\n✅ Loaded {len(X)} audio samples")
print(f"✅ Shape: {X.shape}")

# Convert labels to categorical
y_categorical = keras.utils.to_categorical(y, NUM_CLASSES)

# Split dataset
split_idx = int(0.8 * len(X))
X_train, X_val = X[:split_idx], X[split_idx:]
y_train, y_val = y_categorical[:split_idx], y_categorical[split_idx:]

print(f"✅ Training samples: {len(X_train)}")
print(f"✅ Validation samples: {len(X_val)}")

# Step 2: Build Model
print("\n🏗️ Step 2: Building audio model...")

def create_audio_model():
    """Create CNN model for audio classification"""
    model = keras.Sequential([
        # Conv Block 1
        layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
        layers.MaxPooling2D((2, 2)),
        layers.BatchNormalization(),
        
        # Conv Block 2
        layers.Conv2D(64, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.BatchNormalization(),
        
        # Conv Block 3
        layers.Conv2D(128, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.BatchNormalization(),
        
        # Conv Block 4
        layers.Conv2D(256, (3, 3), activation='relu'),
        layers.MaxPooling2D((2, 2)),
        layers.BatchNormalization(),
        
        # Dense layers
        layers.Flatten(),
        layers.Dense(512, activation='relu'),
        layers.Dropout(0.5),
        layers.Dense(256, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(NUM_CLASSES, activation='softmax')
    ])
    
    return model

model = create_audio_model()
model.summary()

# Step 3: Compile
print("\n⚙️ Step 3: Compiling model...")

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=5, name='top_5_accuracy')]
)

# Step 4: Train
print("\n🎓 Step 4: Training audio model...")

callbacks = [
    keras.callbacks.ModelCheckpoint(
        'best_audio_model.h5',
        save_best_only=True,
        monitor='val_accuracy'
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=5,
        min_lr=1e-7
    ),
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=10,
        restore_best_weights=True
    )
]

# Data augmentation
datagen = tf.keras.preprocessing.image.ImageDataGenerator(
    rotation_range=10,
    width_shift_range=0.1,
    height_shift_range=0.1,
    horizontal_flip=True
)

history = model.fit(
    datagen.flow(X_train, y_train, batch_size=BATCH_SIZE),
    validation_data=(X_val, y_val),
    epochs=EPOCHS,
    callbacks=callbacks
)

# Load best weights
model.load_weights('best_audio_model.h5')

# Step 5: Evaluate
print("\n📊 Step 5: Evaluating model...")
results = model.evaluate(X_val, y_val)
print(f"\n🎯 FINAL RESULTS:")
print(f"   Accuracy: {results[1]:.2%}")
print(f"   Top-5 Accuracy: {results[2]:.2%}")
print(f"   Loss: {results[0]:.4f}")

# Step 6: Convert to TFLite
print("\n📦 Step 6: Converting to TFLite...")

# Float32 model
converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

with open(os.path.join(OUTPUT_PATH, 'bird_audio_model_200_float32.tflite'), 'wb') as f:
    f.write(tflite_model)
print("✅ Saved float32 audio model")

# Quantized model
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]

def representative_dataset():
    for i in range(100):
        data = X_train[i:i+1].astype(np.float32)
        yield [data]

converter.representative_dataset = representative_dataset
converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type = tf.float32
converter.inference_output_type = tf.float32

tflite_quantized = converter.convert()

with open(os.path.join(OUTPUT_PATH, 'bird_audio_model_200_quantized.tflite'), 'wb') as f:
    f.write(tflite_quantized)
print("✅ Saved quantized audio model")

# Step 7: Test TFLite Model
print("\n🧪 Step 7: Testing converted model...")

def test_tflite_model(model_path):
    interpreter = tf.lite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    correct = 0
    for i in range(min(100, len(X_val))):
        interpreter.set_tensor(input_details[0]['index'], X_val[i:i+1])
        interpreter.invoke()
        predictions = interpreter.get_tensor(output_details[0]['index'])
        
        if np.argmax(predictions[0]) == np.argmax(y_val[i]):
            correct += 1
    
    return correct / min(100, len(X_val))

quantized_accuracy = test_tflite_model(
    os.path.join(OUTPUT_PATH, 'bird_audio_model_200_quantized.tflite')
)
print(f"✅ Quantized audio model accuracy: {quantized_accuracy:.2%}")

# Step 8: Save info
print("\n💾 Step 8: Saving model info...")

audio_model_info = {
    "model_name": "Bird Audio Classifier 200",
    "num_classes": NUM_CLASSES,
    "input_shape": [1, 224, 224, 3],
    "output_shape": [1, NUM_CLASSES],
    "accuracy": float(results[1]),
    "top5_accuracy": float(results[2]),
    "quantized_accuracy": float(quantized_accuracy),
    "training_samples": len(X_train),
    "validation_samples": len(X_val),
    "sample_rate": SAMPLE_RATE,
    "duration": DURATION,
    "n_mels": N_MELS
}

with open(os.path.join(OUTPUT_PATH, 'audio_model_info.json'), 'w') as f:
    json.dump(audio_model_info, f, indent=2)

print("\n🎉 AUDIO TRAINING COMPLETE!")
print(f"✅ Models saved to: {OUTPUT_PATH}")
print(f"✅ bird_audio_model_200_quantized.tflite")
print(f"\n📊 Final Stats:")
print(f"   Training Accuracy: {results[1]:.2%}")
print(f"   Top-5 Accuracy: {results[2]:.2%}")
print(f"   Quantized Accuracy: {quantized_accuracy:.2%}")
print(f"\n🚀 Ready to use in your Flutter app!")