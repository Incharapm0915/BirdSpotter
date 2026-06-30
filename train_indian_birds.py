"""
Train Indian Bird Species Image Classification Model
Creates a TensorFlow Lite model for 25 Indian bird species
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
import json
from pathlib import Path

# Configuration
DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
OUTPUT_DIR = r"D:\vinuu\Biids\bird_identifier_pro\assets\models"
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 50
LEARNING_RATE = 0.001

print("=" * 60)
print("🦅 Indian Bird Species Image Classification Training")
print("=" * 60)

# Create output directory
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Step 1: Load and explore dataset
print("\n📁 Step 1: Loading dataset from:", DATA_DIR)
bird_folders = sorted([f for f in os.listdir(DATA_DIR) 
                       if os.path.isdir(os.path.join(DATA_DIR, f))])

print(f"\n✅ Found {len(bird_folders)} bird species:")
for i, bird in enumerate(bird_folders, 1):
    img_count = len([f for f in os.listdir(os.path.join(DATA_DIR, bird)) 
                     if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    print(f"   {i:2d}. {bird:40s} - {img_count:3d} images")

# Save labels
labels_data = {
    "labels": bird_folders,
    "num_classes": len(bird_folders)
}

labels_path = os.path.join(OUTPUT_DIR, "indian_bird_labels.json")
with open(labels_path, 'w') as f:
    json.dump(labels_data, f, indent=2)
print(f"\n✅ Saved labels to: {labels_path}")

# Step 2: Data Augmentation
print("\n🔄 Step 2: Setting up data augmentation...")
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=20,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.2,
    zoom_range=0.2,
    horizontal_flip=True,
    validation_split=0.2,
    fill_mode='nearest'
)

# Load training data
train_generator = train_datagen.flow_from_directory(
    DATA_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='training',
    shuffle=True
)

# Load validation data
validation_generator = train_datagen.flow_from_directory(
    DATA_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='validation',
    shuffle=False
)

print(f"   Training samples: {train_generator.samples}")
print(f"   Validation samples: {validation_generator.samples}")

# Step 3: Build Model (Transfer Learning with MobileNetV2)
print("\n🏗️  Step 3: Building model with MobileNetV2...")

base_model = keras.applications.MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights='imagenet'
)

# Freeze base model
base_model.trainable = False

model = keras.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dropout(0.3),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.3),
    layers.Dense(len(bird_folders), activation='softmax')
])

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=5, name='top5_accuracy')]
)

print("\n📊 Model Summary:")
model.summary()

# Step 4: Train Model
print(f"\n🚀 Step 4: Training model for {EPOCHS} epochs...")

callbacks = [
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=10,
        restore_best_weights=True
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=5,
        min_lr=1e-7
    ),
    keras.callbacks.ModelCheckpoint(
        os.path.join(OUTPUT_DIR, 'best_model.h5'),
        monitor='val_accuracy',
        save_best_only=True
    )
]

history = model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=EPOCHS,
    callbacks=callbacks,
    verbose=1
)

# Step 5: Fine-tune model
print("\n🔧 Step 5: Fine-tuning model...")
base_model.trainable = True

# Fine-tune from this layer onwards
fine_tune_at = len(base_model.layers) - 30

for layer in base_model.layers[:fine_tune_at]:
    layer.trainable = False

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE/10),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=5, name='top5_accuracy')]
)

fine_tune_epochs = 20
history_fine = model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=fine_tune_epochs,
    initial_epoch=len(history.history['loss']),
    callbacks=callbacks,
    verbose=1
)

# Step 6: Evaluate Model
print("\n📈 Step 6: Evaluating model...")
val_loss, val_accuracy, val_top5 = model.evaluate(validation_generator)
print(f"\n   Validation Accuracy: {val_accuracy*100:.2f}%")
print(f"   Top-5 Accuracy: {val_top5*100:.2f}%")
print(f"   Validation Loss: {val_loss:.4f}")

# Step 7: Convert to TensorFlow Lite
print("\n🔄 Step 7: Converting to TensorFlow Lite...")

# Convert with quantization
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

# Save TFLite model
tflite_path = os.path.join(OUTPUT_DIR, "indian_bird_classifier_quantized.tflite")
with open(tflite_path, 'wb') as f:
    f.write(tflite_model)

print(f"✅ TFLite model saved: {tflite_path}")
print(f"   Model size: {len(tflite_model) / (1024*1024):.2f} MB")

# Step 8: Test TFLite Model
print("\n🧪 Step 8: Testing TFLite model...")
interpreter = tf.lite.Interpreter(model_path=tflite_path)
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print(f"   Input shape: {input_details[0]['shape']}")
print(f"   Output shape: {output_details[0]['shape']}")

# Test inference
test_batch = next(iter(validation_generator))
test_image = test_batch[0][0:1]  # Take first image
test_label = test_batch[1][0]

interpreter.set_tensor(input_details[0]['index'], test_image.astype(np.float32))
interpreter.invoke()
predictions = interpreter.get_tensor(output_details[0]['index'])[0]

predicted_class = np.argmax(predictions)
true_class = np.argmax(test_label)
confidence = predictions[predicted_class]

print(f"\n   Test Prediction:")
print(f"     True: {bird_folders[true_class]}")
print(f"     Predicted: {bird_folders[predicted_class]}")
print(f"     Confidence: {confidence*100:.2f}%")

# Step 9: Save Model Info
print("\n💾 Step 9: Saving model information...")
model_info = {
    "model_name": "Indian Bird Species Classifier",
    "num_classes": len(bird_folders),
    "input_shape": [1, IMG_SIZE, IMG_SIZE, 3],
    "validation_accuracy": float(val_accuracy),
    "top5_accuracy": float(val_top5),
    "model_size_mb": len(tflite_model) / (1024*1024),
    "species": bird_folders,
    "training_date": str(np.datetime64('today'))
}

info_path = os.path.join(OUTPUT_DIR, "indian_bird_model_info.json")
with open(info_path, 'w') as f:
    json.dump(model_info, f, indent=2)

print(f"✅ Model info saved: {info_path}")

print("\n" + "=" * 60)
print("✅ TRAINING COMPLETE!")
print("=" * 60)
print(f"\n📁 Output files:")
print(f"   1. Model: {tflite_path}")
print(f"   2. Labels: {labels_path}")
print(f"   3. Info: {info_path}")
print(f"\n🎯 Final Metrics:")
print(f"   Validation Accuracy: {val_accuracy*100:.2f}%")
print(f"   Top-5 Accuracy: {val_top5*100:.2f}%")
print(f"   Model Size: {len(tflite_model) / (1024*1024):.2f} MB")
print("\n✨ Ready to use in Flutter app!")