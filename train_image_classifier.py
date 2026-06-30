"""
Bird Image Classifier Training Script
Trains a MobileNetV2 model on 200 bird species
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.preprocessing.image import ImageDataGenerator
import json
import os
from pathlib import Path
import numpy as np

# Configuration
DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
OUTPUT_PATH = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'
IMAGE_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 50
# NUM_CLASSES will be auto-detected from dataset
NUM_CLASSES = None

print("🚀 Starting Bird Image Classifier Training...")
print(f"📁 Dataset: {DATASET_PATH}")
print(f"📦 Output: {OUTPUT_PATH}")

# Create output directory
os.makedirs(OUTPUT_PATH, exist_ok=True)

# Step 1: Prepare Dataset
print("\n📊 Step 1: Preparing dataset...")

def create_image_dataset():
    """Create dataset from folder structure"""
    train_datagen = ImageDataGenerator(
        rescale=1./255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2,
        validation_split=0.2  # 80% train, 20% validation
    )
    
    # Training data
    train_generator = train_datagen.flow_from_directory(
        DATASET_PATH,
        target_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='training',
        classes=[f"{str(i).zfill(3)}.{name}" for i, name in enumerate(get_bird_names(), 1)]
    )
    
    # Validation data
    val_generator = train_datagen.flow_from_directory(
        DATASET_PATH,
        target_size=IMAGE_SIZE,
        batch_size=BATCH_SIZE,
        class_mode='categorical',
        subset='validation',
        classes=[f"{str(i).zfill(3)}.{name}" for i, name in enumerate(get_bird_names(), 1)]
    )
    
    return train_generator, val_generator

def get_bird_names():
    """Get bird names from folder structure"""
    bird_names = []
    for folder in sorted(os.listdir(DATASET_PATH)):
        if os.path.isdir(os.path.join(DATASET_PATH, folder)):
            # Extract name after number (e.g., "001.Black_footed_Albatross" -> "Black_footed_Albatross")
            name = folder.split('.', 1)[1] if '.' in folder else folder
            bird_names.append(name.replace('_', ' '))
    return bird_names

# Get bird names for labels
bird_names = get_bird_names()
NUM_CLASSES = len(bird_names)  # Auto-detect number of classes
print(f"✅ Found {NUM_CLASSES} bird species")

# Save labels.json
labels_data = {"labels": bird_names}
with open(os.path.join(OUTPUT_PATH, 'labels.json'), 'w') as f:
    json.dump(labels_data, f, indent=2)
print(f"✅ Saved labels.json with {NUM_CLASSES} species")

# Create datasets
print("📸 Loading images...")
train_gen, val_gen = create_image_dataset()
print(f"✅ Training samples: {train_gen.samples}")
print(f"✅ Validation samples: {val_gen.samples}")

# Step 2: Build Model
print("\n🏗️ Step 2: Building model...")

def create_model():
    """Create MobileNetV2-based model"""
    # Load pre-trained MobileNetV2 (without top layer)
    base_model = MobileNetV2(
        input_shape=(224, 224, 3),
        include_top=False,
        weights='imagenet'
    )
    
    # Freeze base model initially
    base_model.trainable = False
    
    # Add custom classification head
    model = keras.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dropout(0.2),
        layers.Dense(512, activation='relu'),
        layers.Dropout(0.2),
        layers.Dense(NUM_CLASSES, activation='softmax')
    ])
    
    return model, base_model

model, base_model = create_model()
model.summary()

# Step 3: Compile Model
print("\n⚙️ Step 3: Compiling model...")

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=5, name='top_5_accuracy')]
)

# Step 4: Train Model (Phase 1 - Frozen base)
print("\n🎓 Step 4: Training model (Phase 1 - Transfer Learning)...")

callbacks = [
    keras.callbacks.ModelCheckpoint(
        'best_model.h5',
        save_best_only=True,
        monitor='val_accuracy',
        mode='max'
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=3,
        min_lr=1e-7
    ),
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=7,
        restore_best_weights=True
    )
]

history = model.fit(
    train_gen,
    validation_data=val_gen,
    epochs=20,
    callbacks=callbacks
)

print(f"✅ Phase 1 complete! Best accuracy: {max(history.history['val_accuracy']):.2%}")

# Step 5: Fine-tuning (Phase 2 - Unfreeze some layers)
print("\n🎓 Step 5: Fine-tuning model (Phase 2)...")

# Unfreeze last 50 layers of base model
base_model.trainable = True
for layer in base_model.layers[:-50]:
    layer.trainable = False

# Recompile with lower learning rate
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.0001),
    loss='categorical_crossentropy',
    metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=5, name='top_5_accuracy')]
)

history_fine = model.fit(
    train_gen,
    validation_data=val_gen,
    epochs=30,
    callbacks=callbacks,
    initial_epoch=20
)

# Load best weights
#model.load_weights('best_model.h5')

# Step 6: Evaluate
print("\n📊 Step 6: Evaluating model...")
results = model.evaluate(val_gen)
print(f"\n🎯 FINAL RESULTS:")
print(f"   Accuracy: {results[1]:.2%}")
print(f"   Top-5 Accuracy: {results[2]:.2%}")
print(f"   Loss: {results[0]:.4f}")

# Step 7: Convert to TFLite
print("\n📦 Step 7: Converting to TFLite...")

# Convert to TFLite (Float32)
converter = tf.lite.TFLiteConverter.from_keras_model(model)
tflite_model = converter.convert()

with open(os.path.join(OUTPUT_PATH, 'bird_classifier_200_float32.tflite'), 'wb') as f:
    f.write(tflite_model)
print("✅ Saved float32 model")

# Convert to TFLite (Quantized INT8)
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]

def representative_dataset():
    for _ in range(100):
        data = next(iter(train_gen))[0]
        yield [data.astype(np.float32)]

converter.representative_dataset = representative_dataset
converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type = tf.float32
converter.inference_output_type = tf.float32

tflite_quantized = converter.convert()

with open(os.path.join(OUTPUT_PATH, 'bird_classifier_200_quantized.tflite'), 'wb') as f:
    f.write(tflite_quantized)
print("✅ Saved quantized model")

# Step 8: Test Model
print("\n🧪 Step 8: Testing converted model...")

def test_tflite_model(model_path):
    """Test TFLite model accuracy"""
    interpreter = tf.lite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    correct = 0
    total = 0
    
    for images, labels in val_gen:
        for i in range(len(images)):
            interpreter.set_tensor(input_details[0]['index'], images[i:i+1])
            interpreter.invoke()
            predictions = interpreter.get_tensor(output_details[0]['index'])
            
            pred_class = np.argmax(predictions[0])
            true_class = np.argmax(labels[i])
            
            if pred_class == true_class:
                correct += 1
            total += 1
            
            if total >= 100:  # Test on 100 samples
                break
        if total >= 100:
            break
    
    accuracy = correct / total
    return accuracy

quantized_accuracy = test_tflite_model(
    os.path.join(OUTPUT_PATH, 'bird_classifier_200_quantized.tflite')
)
print(f"✅ Quantized model accuracy on test set: {quantized_accuracy:.2%}")

# Step 9: Save model info
print("\n💾 Step 9: Saving model info...")

model_info = {
    "model_name": "Bird Classifier 200",
    "num_classes": NUM_CLASSES,
    "input_shape": [1, 224, 224, 3],
    "output_shape": [1, NUM_CLASSES],
    "accuracy": float(results[1]),
    "top5_accuracy": float(results[2]),
    "quantized_accuracy": float(quantized_accuracy),
    "training_samples": train_gen.samples,
    "validation_samples": val_gen.samples,
    "epochs": EPOCHS
}

with open(os.path.join(OUTPUT_PATH, 'model_info.json'), 'w') as f:
    json.dump(model_info, f, indent=2)

print("\n🎉 TRAINING COMPLETE!")
print(f"✅ Models saved to: {OUTPUT_PATH}")
print(f"✅ bird_classifier_200_quantized.tflite")
print(f"✅ labels.json")
print(f"\n📊 Final Stats:")
print(f"   Training Accuracy: {results[1]:.2%}")
print(f"   Top-5 Accuracy: {results[2]:.2%}")
print(f"   Quantized Accuracy: {quantized_accuracy:.2%}")
print(f"\n🚀 Ready to use in your Flutter app!")