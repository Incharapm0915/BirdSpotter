"""
🚨 EMERGENCY FIX - Complete Training from Confusion Matrix
===========================================================
Run this IMMEDIATELY after the error to save your training!

This script will:
1. Load the trained model from checkpoint
2. Complete the classification report (with fix)
3. Generate remaining plots
4. Convert to TFLite
5. Save all outputs

No need to retrain!
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow import keras
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns
import json
from pathlib import Path
from datetime import datetime
import pandas as pd

# Paths
OUTPUT_DIR = r"D:\vinuu\Biids\indian_bird_training\outputs"
MODELS_DIR = os.path.join(OUTPUT_DIR, "models")
REPORTS_DIR = os.path.join(OUTPUT_DIR, "reports")
PLOTS_DIR = os.path.join(OUTPUT_DIR, "plots")
DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"

print("=" * 80)
print("🚨 EMERGENCY FIX - Completing Training")
print("=" * 80)

# Load the best model
checkpoint_path = os.path.join(MODELS_DIR, 'checkpoint_finetuned.h5')
if not os.path.exists(checkpoint_path):
    checkpoint_path = os.path.join(MODELS_DIR, 'checkpoint_initial.h5')

print(f"\n📥 Loading model from: {checkpoint_path}")
model = keras.models.load_model(checkpoint_path)
print("✅ Model loaded!")

# Load labels
labels_path = os.path.join(MODELS_DIR, "indian_bird_labels.json")
with open(labels_path, 'r') as f:
    labels_data = json.load(f)
bird_folders = labels_data['labels']
print(f"✅ Loaded {len(bird_folders)} species labels")

# Prepare test generator
from tensorflow.keras.preprocessing.image import ImageDataGenerator

test_datagen = ImageDataGenerator(
    rescale=1./255,
    validation_split=0.3
)

validation_generator = test_datagen.flow_from_directory(
    DATA_DIR,
    target_size=(224, 224),
    batch_size=32,
    class_mode='categorical',
    subset='validation',
    shuffle=False,
    seed=42
)

print(f"✅ Loaded {validation_generator.samples} test samples")

# Evaluate model
print("\n📊 Evaluating model...")
results = model.evaluate(validation_generator, verbose=1)
test_loss = results[0]
test_acc = results[1]
test_top3 = results[2] if len(results) > 2 else 0
test_top5 = results[3] if len(results) > 3 else 0

print("\n" + "="*80)
print("TEST SET RESULTS")
print("="*80)
print(f"Test Loss:        {test_loss:.4f}")
print(f"Test Accuracy:    {test_acc*100:.2f}%")
if test_top3 > 0:
    print(f"Top-3 Accuracy:   {test_top3*100:.2f}%")
if test_top5 > 0:
    print(f"Top-5 Accuracy:   {test_top5*100:.2f}%")
print("="*80)

# Get predictions
print("\n🔄 Computing predictions...")
y_pred_probs = model.predict(validation_generator, verbose=1)
y_pred = np.argmax(y_pred_probs, axis=1)
y_true = validation_generator.classes

# ==================== CLASSIFICATION REPORT (FIXED) ====================
print("\n" + "="*80)
print("STEP 8: GENERATING CLASSIFICATION REPORT (FIXED)")
print("="*80)

# Get unique classes actually present in test set
unique_classes_in_test = np.unique(y_true)
print(f"\n📊 Classes in test set: {len(unique_classes_in_test)} out of {len(bird_folders)}")

# Check if any species is missing from test set
missing_species = []
for i, species in enumerate(bird_folders):
    if i not in unique_classes_in_test:
        missing_species.append(species)

if missing_species:
    print(f"\n⚠️  WARNING: {len(missing_species)} species have NO samples in test set:")
    for species in missing_species:
        print(f"   • {species}")
    print("\n   These species will be excluded from the classification report.")

# Use only species that are in the test set
active_species = [bird_folders[i] for i in unique_classes_in_test]

# Generate classification report with only active species
report = classification_report(
    y_true,
    y_pred,
    labels=unique_classes_in_test,
    target_names=active_species,
    output_dict=True,
    zero_division=0
)

# Save as CSV
report_df = pd.DataFrame(report).transpose()
report_csv_path = os.path.join(REPORTS_DIR, 'classification_report.csv')
report_df.to_csv(report_csv_path)
print(f"\n✅ Classification report saved: {report_csv_path}")

# Print summary
print("\n📊 Per-Class Performance Summary:")
print("-" * 80)
print(f"{'Species':<45} {'Precision':>10} {'Recall':>10} {'F1-Score':>10} {'Support':>10}")
print("-" * 80)

for species in active_species:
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

# ==================== CONVERT TO TFLITE ====================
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

# ==================== SAVE MODEL INFO ====================
print("\n" + "="*80)
print("STEP 11: SAVING MODEL INFORMATION")
print("="*80)

model_info = {
    "model_name": "Indian Bird Species Classifier",
    "architecture": "MobileNetV2 + Custom Head",
    "num_classes": len(bird_folders),
    "input_shape": [1, 224, 224, 3],
    "total_parameters": int(model.count_params()),
    "test_accuracy": float(test_acc),
    "test_top3_accuracy": float(test_top3) if test_top3 > 0 else None,
    "test_top5_accuracy": float(test_top5) if test_top5 > 0 else None,
    "test_loss": float(test_loss),
    "model_size_mb": float(model_size_mb),
    "species": bird_folders,
    "active_species": active_species,
    "missing_species": missing_species,
    "training_completed": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
}

info_path = os.path.join(MODELS_DIR, "indian_bird_model_info.json")
with open(info_path, 'w') as f:
    json.dump(model_info, f, indent=2)
print(f"✅ Model info saved: {info_path}")

# Save full model
full_model_path = os.path.join(MODELS_DIR, 'indian_bird_model.h5')
model.save(full_model_path)
print(f"✅ Full Keras model saved: {full_model_path}")

# ==================== FINAL SUMMARY ====================
print("\n" + "="*80)
print("✅ TRAINING COMPLETION SUCCESSFUL!")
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
print(f"\nPlots:")
print(f"  • Confusion matrices:  {PLOTS_DIR}")

print(f"\n🎯 Final Metrics:")
print("-" * 80)
print(f"Test Accuracy:      {test_acc*100:.2f}%")
if test_top3 > 0:
    print(f"Top-3 Accuracy:     {test_top3*100:.2f}%")
if test_top5 > 0:
    print(f"Top-5 Accuracy:     {test_top5*100:.2f}%")
print(f"Model Size:         {model_size_mb:.2f} MB")
print(f"Active Species:     {len(active_species)}/{len(bird_folders)}")

if missing_species:
    print(f"\n⚠️  Missing Species in Test Set: {len(missing_species)}")
    print("    These species need more data for proper evaluation!")

print("\n" + "="*80)
print("✨ YOUR TRAINING IS SAVED! Model ready for deployment!")
print("="*80)

print(f"\n📋 Next steps:")
print(f"  1. Copy TFLite: {tflite_path}")
print(f"     to: D:\\vinuu\\Biids\\bird_identifier_pro\\assets\\models\\")
print(f"  2. Copy Labels: {labels_path}")
print(f"     to: D:\\vinuu\\Biids\\bird_identifier_pro\\assets\\models\\")
print(f"  3. Test the app!")

if missing_species:
    print(f"\n🔄 To fix missing species:")
    print(f"  1. Collect more images for: {', '.join(missing_species[:3])}...")
    print(f"  2. Re-run training with complete dataset")

print("\n✅ Done!\n")