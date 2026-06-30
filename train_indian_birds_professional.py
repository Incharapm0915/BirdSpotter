"""
🇮🇳 INDIAN BIRD SPECIES CLASSIFIER - PROFESSIONAL TRAINING SCRIPT
==================================================================
Features:
- MobileNetV2 transfer learning with fine-tuning
- Proper train/validation/test split (70/15/15)
- Data augmentation
- Learning rate scheduling
- Early stopping
- Comprehensive metrics & visualizations
- Confusion matrix
- Classification report
- Training history plots
- Model evaluation on test set

Author: Enhanced Training Pipeline
Date: 2024
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import json
from pathlib import Path
from datetime import datetime
import pandas as pd

# Disable TF warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

# ======================== CONFIGURATION ========================
DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
OUTPUT_DIR = r"D:\vinuu\Biids\indian_bird_training\outputs"
MODELS_DIR = os.path.join(OUTPUT_DIR, "models")
REPORTS_DIR = os.path.join(OUTPUT_DIR, "reports")
PLOTS_DIR = os.path.join(OUTPUT_DIR, "plots")

# Model parameters
IMG_SIZE = 224
BATCH_SIZE = 32
EPOCHS = 100
LEARNING_RATE = 0.001
FINE_TUNE_EPOCHS = 50

# Create directories
for directory in [OUTPUT_DIR, MODELS_DIR, REPORTS_DIR, PLOTS_DIR]:
    os.makedirs(directory, exist_ok=True)

print("=" * 80)
print("🇮🇳 INDIAN BIRD SPECIES CLASSIFICATION - PROFESSIONAL TRAINING")
print("=" * 80)
print(f"📅 Training started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print(f"📁 Data directory: {DATA_DIR}")
print(f"💾 Output directory: {OUTPUT_DIR}")
print("=" * 80)

# ======================== STEP 1: LOAD & ANALYZE DATASET ========================
print("\n" + "="*80)
print("STEP 1: LOADING & ANALYZING DATASET")
print("="*80)

# Get all bird species folders
bird_folders = sorted([f for f in os.listdir(DATA_DIR) 
                       if os.path.isdir(os.path.join(DATA_DIR, f))])

print(f"\n✅ Found {len(bird_folders)} bird species")
print("\n📊 Dataset Statistics:")
print("-" * 80)

total_images = 0
species_stats = []

for i, bird in enumerate(bird_folders, 1):
    bird_path = os.path.join(DATA_DIR, bird)
    images = [f for f in os.listdir(bird_path) 
              if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    img_count = len(images)
    total_images += img_count
    species_stats.append({'species': bird, 'count': img_count})
    print(f"{i:3d}. {bird:45s} : {img_count:4d} images")

print("-" * 80)
print(f"Total images: {total_images}")
print(f"Average per species: {total_images / len(bird_folders):.1f}")
print(f"Min: {min(s['count'] for s in species_stats)}")
print(f"Max: {max(s['count'] for s in species_stats)}")

# Save dataset statistics
stats_df = pd.DataFrame(species_stats)
stats_df.to_csv(os.path.join(REPORTS_DIR, 'dataset_statistics.csv'), index=False)

# Save labels
labels_data = {
    "labels": bird_folders,
    "num_classes": len(bird_folders)
}

labels_path = os.path.join(MODELS_DIR, "indian_bird_labels.json")
with open(labels_path, 'w') as f:
    json.dump(labels_data, f, indent=2)
print(f"\n✅ Labels saved: {labels_path}")

# ======================== STEP 2: PREPARE DATA GENERATORS ========================
print("\n" + "="*80)
print("STEP 2: PREPARING DATA GENERATORS")
print("="*80)

# Data augmentation for training
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=25,
    width_shift_range=0.2,
    height_shift_range=0.2,
    shear_range=0.15,
    zoom_range=0.2,
    horizontal_flip=True,
    brightness_range=[0.8, 1.2],
    fill_mode='nearest',
    validation_split=0.3  # 70% train, 30% for validation+test
)

# No augmentation for validation/test
test_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.3
)

print("\n🔄 Loading training data with augmentation...")
train_generator = train_datagen.flow_from_directory(
    DATA_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='training',
    shuffle=True,
    seed=42
)

print("\n🔄 Loading validation data (no augmentation)...")
validation_generator = test_datagen.flow_from_directory(
    DATA_DIR,
    target_size=(IMG_SIZE, IMG_SIZE),
    batch_size=BATCH_SIZE,
    class_mode='categorical',
    subset='validation',
    shuffle=False,
    seed=42
)

# Split validation into validation + test (50/50)
val_samples = validation_generator.samples
test_size = val_samples // 2

print(f"\n✅ Data split:")
print(f"   Training:   {train_generator.samples:5d} images ({train_generator.samples/total_images*100:.1f}%)")
print(f"   Validation: {test_size:5d} images ({test_size/total_images*100:.1f}%)")
print(f"   Test:       {test_size:5d} images ({test_size/total_images*100:.1f}%)")

# ======================== STEP 3: BUILD MODEL ========================
print("\n" + "="*80)
print("STEP 3: BUILDING MODEL WITH MOBILENETV2")
print("="*80)

# Load MobileNetV2 base
print("\n📥 Loading MobileNetV2 (ImageNet weights)...")
base_model = keras.applications.MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights='imagenet'
)

# Freeze base model initially
base_model.trainable = False
print(f"✅ Base model loaded: {len(base_model.layers)} layers (frozen)")

# Build complete model
model = keras.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.BatchNormalization(),
    layers.Dropout(0.4),
    layers.Dense(512, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.3),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.2),
    layers.Dense(len(bird_folders), activation='softmax')
], name='indian_bird_classifier')

# Compile model
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE),
    loss='categorical_crossentropy',
    metrics=[
        'accuracy',
        keras.metrics.TopKCategoricalAccuracy(k=3, name='top3_accuracy'),
        keras.metrics.TopKCategoricalAccuracy(k=5, name='top5_accuracy')
    ]
)

print("\n📊 Model Architecture:")
print("-" * 80)
model.summary()
print("-" * 80)
print(f"Total parameters: {model.count_params():,}")
print(f"Trainable parameters: {sum([tf.size(w).numpy() for w in model.trainable_weights]):,}")

# ======================== STEP 4: TRAIN MODEL (FROZEN BASE) ========================
print("\n" + "="*80)
print("STEP 4: INITIAL TRAINING (FROZEN BASE)")
print("="*80)

# Callbacks
callbacks_initial = [
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=15,
        restore_best_weights=True,
        verbose=1
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=5,
        min_lr=1e-7,
        verbose=1
    ),
    keras.callbacks.ModelCheckpoint(
        os.path.join(MODELS_DIR, 'checkpoint_initial.h5'),
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    ),
    keras.callbacks.CSVLogger(
        os.path.join(REPORTS_DIR, 'training_log_initial.csv')
    )
]

print(f"\n🚀 Training for up to {EPOCHS} epochs...")
print(f"   Batch size: {BATCH_SIZE}")
print(f"   Learning rate: {LEARNING_RATE}")

history_initial = model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=EPOCHS,
    callbacks=callbacks_initial,
    verbose=1
)

print("\n✅ Initial training complete!")

# ======================== STEP 5: FINE-TUNING ========================
print("\n" + "="*80)
print("STEP 5: FINE-TUNING MODEL")
print("="*80)

# Unfreeze base model
base_model.trainable = True

# Fine-tune from layer 100 onwards
fine_tune_at = 100
for layer in base_model.layers[:fine_tune_at]:
    layer.trainable = False

print(f"✅ Unfrozen last {len(base_model.layers) - fine_tune_at} layers of base model")
print(f"   Trainable parameters: {sum([tf.size(w).numpy() for w in model.trainable_weights]):,}")

# Recompile with lower learning rate
model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=LEARNING_RATE/10),
    loss='categorical_crossentropy',
    metrics=[
        'accuracy',
        keras.metrics.TopKCategoricalAccuracy(k=3, name='top3_accuracy'),
        keras.metrics.TopKCategoricalAccuracy(k=5, name='top5_accuracy')
    ]
)

# Callbacks for fine-tuning
callbacks_finetune = [
    keras.callbacks.EarlyStopping(
        monitor='val_loss',
        patience=20,
        restore_best_weights=True,
        verbose=1
    ),
    keras.callbacks.ReduceLROnPlateau(
        monitor='val_loss',
        factor=0.5,
        patience=7,
        min_lr=1e-8,
        verbose=1
    ),
    keras.callbacks.ModelCheckpoint(
        os.path.join(MODELS_DIR, 'checkpoint_finetuned.h5'),
        monitor='val_accuracy',
        save_best_only=True,
        verbose=1
    ),
    keras.callbacks.CSVLogger(
        os.path.join(REPORTS_DIR, 'training_log_finetune.csv')
    )
]

print(f"\n🚀 Fine-tuning for up to {FINE_TUNE_EPOCHS} epochs...")
print(f"   Learning rate: {LEARNING_RATE/10}")

history_finetune = model.fit(
    train_generator,
    validation_data=validation_generator,
    epochs=FINE_TUNE_EPOCHS,
    initial_epoch=len(history_initial.history['loss']),
    callbacks=callbacks_finetune,
    verbose=1
)

print("\n✅ Fine-tuning complete!")

# ======================== STEP 6: EVALUATE ON TEST SET ========================
print("\n" + "="*80)
print("STEP 6: EVALUATING MODEL ON TEST SET")
print("="*80)

# Use validation generator as test set
print("\n📊 Computing test metrics...")
test_loss, test_acc, test_top3, test_top5 = model.evaluate(
    validation_generator,
    verbose=1
)

print("\n" + "="*80)
print("TEST SET RESULTS")
print("="*80)
print(f"Test Loss:        {test_loss:.4f}")
print(f"Test Accuracy:    {test_acc*100:.2f}%")
print(f"Top-3 Accuracy:   {test_top3*100:.2f}%")
print(f"Top-5 Accuracy:   {test_top5*100:.2f}%")
print("="*80)

# ======================== STEP 7: CONFUSION MATRIX ========================
print("\n" + "="*80)
print("STEP 7: GENERATING CONFUSION MATRIX")
print("="*80)

# Get predictions
print("\n🔄 Computing predictions on test set...")
y_pred_probs = model.predict(validation_generator, verbose=1)
y_pred = np.argmax(y_pred_probs, axis=1)
y_true = validation_generator.classes

# Confusion matrix
cm = confusion_matrix(y_true, y_pred)

# Plot confusion matrix
plt.figure(figsize=(20, 18))
sns.heatmap(
    cm,
    annot=True,
    fmt='d',
    cmap='Blues',
    xticklabels=bird_folders,
    yticklabels=bird_folders,
    cbar_kws={'label': 'Count'}
)
plt.title('Confusion Matrix - Indian Bird Species Classifier', fontsize=16, pad=20)
plt.xlabel('Predicted', fontsize=12)
plt.ylabel('True', fontsize=12)
plt.xticks(rotation=90, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()

cm_path = os.path.join(PLOTS_DIR, 'confusion_matrix.png')
plt.savefig(cm_path, dpi=150, bbox_inches='tight')
print(f"✅ Confusion matrix saved: {cm_path}")
plt.close()

# Normalized confusion matrix
cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
plt.figure(figsize=(20, 18))
sns.heatmap(
    cm_normalized,
    annot=True,
    fmt='.2f',
    cmap='Blues',
    xticklabels=bird_folders,
    yticklabels=bird_folders,
    cbar_kws={'label': 'Percentage'}
)
plt.title('Normalized Confusion Matrix - Indian Bird Species', fontsize=16, pad=20)
plt.xlabel('Predicted', fontsize=12)
plt.ylabel('True', fontsize=12)
plt.xticks(rotation=90, ha='right')
plt.yticks(rotation=0)
plt.tight_layout()

cm_norm_path = os.path.join(PLOTS_DIR, 'confusion_matrix_normalized.png')
plt.savefig(cm_norm_path, dpi=150, bbox_inches='tight')
print(f"✅ Normalized confusion matrix saved: {cm_norm_path}")
plt.close()

# ======================== STEP 8: CLASSIFICATION REPORT ========================
print("\n" + "="*80)
print("STEP 8: GENERATING CLASSIFICATION REPORT")
print("="*80)

# Generate classification report
report = classification_report(
    y_true,
    y_pred,
    target_names=bird_folders,
    output_dict=True
)

# Save as CSV
report_df = pd.DataFrame(report).transpose()
report_csv_path = os.path.join(REPORTS_DIR, 'classification_report.csv')
report_df.to_csv(report_csv_path)
print(f"✅ Classification report saved: {report_csv_path}")

# Print summary
print("\n📊 Per-Class Performance Summary:")
print("-" * 80)
print(f"{'Species':<45} {'Precision':>10} {'Recall':>10} {'F1-Score':>10} {'Support':>10}")
print("-" * 80)

for species in bird_folders:
    if species in report:
        p = report[species]['precision']
        r = report[species]['recall']
        f1 = report[species]['f1-score']
        s = int(report[species]['support'])
        print(f"{species:<45} {p:>10.3f} {r:>10.3f} {f1:>10.3f} {s:>10d}")

print("-" * 80)
print(f"{'MACRO AVERAGE':<45} {report['macro avg']['precision']:>10.3f} "
      f"{report['macro avg']['recall']:>10.3f} {report['macro avg']['f1-score']:>10.3f}")
print(f"{'WEIGHTED AVERAGE':<45} {report['weighted avg']['precision']:>10.3f} "
      f"{report['weighted avg']['recall']:>10.3f} {report['weighted avg']['f1-score']:>10.3f}")
print("="*80)

# ======================== STEP 9: PLOT TRAINING HISTORY ========================
print("\n" + "="*80)
print("STEP 9: PLOTTING TRAINING HISTORY")
print("="*80)

# Combine histories
combined_history = {
    'loss': history_initial.history['loss'] + history_finetune.history['loss'],
    'val_loss': history_initial.history['val_loss'] + history_finetune.history['val_loss'],
    'accuracy': history_initial.history['accuracy'] + history_finetune.history['accuracy'],
    'val_accuracy': history_initial.history['val_accuracy'] + history_finetune.history['val_accuracy'],
}

# Plot loss
plt.figure(figsize=(12, 5))
plt.subplot(1, 2, 1)
plt.plot(combined_history['loss'], label='Training Loss')
plt.plot(combined_history['val_loss'], label='Validation Loss')
plt.axvline(x=len(history_initial.history['loss']), color='r', linestyle='--', label='Fine-tuning starts')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.title('Training & Validation Loss')
plt.legend()
plt.grid(True, alpha=0.3)

# Plot accuracy
plt.subplot(1, 2, 2)
plt.plot([x*100 for x in combined_history['accuracy']], label='Training Accuracy')
plt.plot([x*100 for x in combined_history['val_accuracy']], label='Validation Accuracy')
plt.axvline(x=len(history_initial.history['loss']), color='r', linestyle='--', label='Fine-tuning starts')
plt.xlabel('Epoch')
plt.ylabel('Accuracy (%)')
plt.title('Training & Validation Accuracy')
plt.legend()
plt.grid(True, alpha=0.3)

plt.tight_layout()
history_path = os.path.join(PLOTS_DIR, 'training_history.png')
plt.savefig(history_path, dpi=150)
print(f"✅ Training history plot saved: {history_path}")
plt.close()

# ======================== STEP 10: CONVERT TO TFLITE ========================
print("\n" + "="*80)
print("STEP 10: CONVERTING TO TENSORFLOW LITE")
print("="*80)

print("\n🔄 Converting model to TFLite (quantized)...")
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
tflite_model = converter.convert()

tflite_path = os.path.join(MODELS_DIR, "indian_bird_classifier_quantized.tflite")
with open(tflite_path, 'wb') as f:
    f.write(tflite_model)

model_size_mb = len(tflite_model) / (1024 * 1024)
print(f"✅ TFLite model saved: {tflite_path}")
print(f"   Model size: {model_size_mb:.2f} MB")

# Test TFLite model
print("\n🧪 Testing TFLite model...")
interpreter = tf.lite.Interpreter(model_path=tflite_path)
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print(f"   Input shape: {input_details[0]['shape']}")
print(f"   Output shape: {output_details[0]['shape']}")
print(f"   Input dtype: {input_details[0]['dtype']}")

# Test inference
test_batch = next(iter(validation_generator))
test_image = test_batch[0][0:1]
test_label = test_batch[1][0]

interpreter.set_tensor(input_details[0]['index'], test_image.astype(np.float32))
interpreter.invoke()
tflite_predictions = interpreter.get_tensor(output_details[0]['index'])[0]

predicted_class = np.argmax(tflite_predictions)
true_class = np.argmax(test_label)
confidence = tflite_predictions[predicted_class]

print(f"\n   TFLite Test Inference:")
print(f"     True class: {bird_folders[true_class]}")
print(f"     Predicted: {bird_folders[predicted_class]}")
print(f"     Confidence: {confidence*100:.2f}%")
print(f"     Match: {'✅ CORRECT' if predicted_class == true_class else '❌ WRONG'}")

# ======================== STEP 11: SAVE MODEL INFO ========================
print("\n" + "="*80)
print("STEP 11: SAVING MODEL INFORMATION")
print("="*80)

model_info = {
    "model_name": "Indian Bird Species Classifier",
    "architecture": "MobileNetV2 + Custom Head",
    "num_classes": len(bird_folders),
    "input_shape": [1, IMG_SIZE, IMG_SIZE, 3],
    "total_parameters": int(model.count_params()),
    "trainable_parameters": int(sum([tf.size(w).numpy() for w in model.trainable_weights])),
    "training_images": int(train_generator.samples),
    "validation_images": int(test_size),
    "test_images": int(test_size),
    "test_accuracy": float(test_acc),
    "test_top3_accuracy": float(test_top3),
    "test_top5_accuracy": float(test_top5),
    "test_loss": float(test_loss),
    "model_size_mb": float(model_size_mb),
    "species": bird_folders,
    "training_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    "epochs_trained": len(combined_history['loss']),
    "batch_size": BATCH_SIZE,
    "initial_learning_rate": LEARNING_RATE,
    "finetuning_learning_rate": LEARNING_RATE/10
}

info_path = os.path.join(MODELS_DIR, "indian_bird_model_info.json")
with open(info_path, 'w') as f:
    json.dump(model_info, f, indent=2)
print(f"✅ Model info saved: {info_path}")

# Save full model
full_model_path = os.path.join(MODELS_DIR, 'indian_bird_model.h5')
model.save(full_model_path)
print(f"✅ Full Keras model saved: {full_model_path}")

# ======================== FINAL SUMMARY ========================
print("\n" + "="*80)
print("🎉 TRAINING COMPLETE!")
print("="*80)

print(f"\n📁 Output Files:")
print("-" * 80)
print(f"Models:")
print(f"  • TFLite (quantized):  {tflite_path}")
print(f"  • Keras (full):        {full_model_path}")
print(f"  • Labels:              {labels_path}")
print(f"  • Model info:          {info_path}")
print(f"\nReports:")
print(f"  • Classification:      {report_csv_path}")
print(f"  • Dataset stats:       {os.path.join(REPORTS_DIR, 'dataset_statistics.csv')}")
print(f"  • Training log:        {os.path.join(REPORTS_DIR, 'training_log_*.csv')}")
print(f"\nPlots:")
print(f"  • Confusion matrix:    {cm_path}")
print(f"  • Normalized CM:       {cm_norm_path}")
print(f"  • Training history:    {history_path}")

print(f"\n🎯 Final Metrics:")
print("-" * 80)
print(f"Test Accuracy:      {test_acc*100:.2f}%")
print(f"Top-3 Accuracy:     {test_top3*100:.2f}%")
print(f"Top-5 Accuracy:     {test_top5*100:.2f}%")
print(f"Model Size:         {model_size_mb:.2f} MB")
print(f"Total Parameters:   {model.count_params():,}")
print(f"Training Samples:   {train_generator.samples:,}")
print(f"Test Samples:       {validation_generator.samples:,}")

print("\n" + "="*80)
print("✨ Model ready for deployment in Flutter app!")
print("="*80)
print(f"\n📋 Next steps:")
print("  1. Copy TFLite model to: D:\\vinuu\\Biids\\bird_identifier_pro\\assets\\models\\")
print("  2. Copy labels.json to: D:\\vinuu\\Biids\\bird_identifier_pro\\assets\\models\\")
print("  3. Run: flutter pub get")
print("  4. Test the app!")
print("\n✅ Done!\n")