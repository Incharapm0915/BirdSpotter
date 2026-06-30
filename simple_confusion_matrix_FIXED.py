"""
SUPER SIMPLE Confusion Matrix for Images
UPDATED: Helps you find the test folder!
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, accuracy_score
import json
import os
from tensorflow.keras.preprocessing.image import load_img, img_to_array
import tensorflow as tf

# ============================================================================
# STEP 0: Find your test folder
# ============================================================================

print("🔍 Finding your test folder...\n")

# Try different possible locations
possible_test_paths = [
    'D:/vinuu/Biids/bird_dataset/test',
    'D:/vinuu/bird_dataset/test',
    'D:/bird_dataset/test',
    '../bird_dataset/test',
    'test',
]

TEST_FOLDER = None
for path in possible_test_paths:
    if os.path.exists(path):
        TEST_FOLDER = path
        print(f"✅ Found test folder: {path}\n")
        break

if not TEST_FOLDER:
    print("❌ Could not find test folder automatically!")
    print("\n💡 Please enter the full path to your test folder:")
    print("   Example: D:/vinuu/Biids/bird_dataset/test")
    TEST_FOLDER = input("\nTest folder path: ").strip().strip('"').strip("'")
    
    if not os.path.exists(TEST_FOLDER):
        print(f"\n❌ ERROR: Folder not found: {TEST_FOLDER}")
        print("\n📝 To fix this:")
        print("   1. Find your 'test' folder in File Explorer")
        print("   2. Copy the full path")
        print("   3. Paste it in the script where it says TEST_FOLDER = '...'")
        exit(1)

# ============================================================================
# SIMPLE CONFIGURATION
# ============================================================================

# Pick 5 birds (these exist in your dataset)
BIRDS = [
    "American Goldfinch",
    "Blue Jay",
    "Cardinal",
    "House Sparrow",
    "American Crow"
]

# Your paths
MODEL = 'D:/vinuu/Biids/bird_identifier_pro/assets/models/bird_classifier_226_quantized.tflite'
LABELS = 'D:/vinuu/Biids/bird_identifier_pro/assets/models/labels.json'

# How many images per bird (keep it small for speed)
IMAGES_PER_BIRD = 30

# ============================================================================
# STEP 1: Load the model
# ============================================================================

print("🔧 Loading model...")
if not os.path.exists(MODEL):
    print(f"❌ Model not found: {MODEL}")
    exit(1)

interpreter = tf.lite.Interpreter(model_path=MODEL)
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()
print("✅ Model loaded!\n")

# ============================================================================
# STEP 2: Load labels
# ============================================================================

print("📋 Loading labels...")
if not os.path.exists(LABELS):
    print(f"❌ Labels not found: {LABELS}")
    exit(1)

with open(LABELS, 'r') as f:
    all_labels = json.load(f)['labels']

# Find our 5 birds in the label list
bird_to_index = {}
for bird in BIRDS:
    for i, label in enumerate(all_labels):
        if bird.lower().replace(' ', '') in label.lower().replace('-', '').replace('_', '').replace(' ', ''):
            bird_to_index[bird] = i
            print(f"  ✅ {bird:25s} → Index {i}")
            break

print()

# ============================================================================
# STEP 3: Load test images
# ============================================================================

print(f"📸 Loading {IMAGES_PER_BIRD} test images per bird from:")
print(f"   {TEST_FOLDER}\n")

actual_labels = []      # What the bird actually is (0-4)
predicted_labels = []   # What the model predicted (0-4)
image_count = 0

for bird_idx, bird_name in enumerate(BIRDS):
    print(f"  Loading {bird_name}...")
    
    # Find the folder for this bird
    model_index = bird_to_index[bird_name]
    folder_name = all_labels[model_index]
    
    # Find matching directory
    test_dir = None
    for dir_name in os.listdir(TEST_FOLDER):
        dir_path = os.path.join(TEST_FOLDER, dir_name)
        if not os.path.isdir(dir_path):
            continue
        if folder_name.lower().replace(' ', '') in dir_name.lower().replace('-', '').replace('_', ''):
            test_dir = dir_path
            break
    
    if not test_dir:
        print(f"    ⚠️ Folder not found for {bird_name}!")
        print(f"       Looking for: {folder_name}")
        continue
    
    # Load images
    image_files = [f for f in os.listdir(test_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    loaded_count = 0
    for img_file in image_files[:IMAGES_PER_BIRD]:
        img_path = os.path.join(test_dir, img_file)
        
        try:
            # Load and preprocess image
            img = load_img(img_path, target_size=(224, 224))
            img_array = img_to_array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0).astype(np.float32)
            
            # Predict
            interpreter.set_tensor(input_details[0]['index'], img_array)
            interpreter.invoke()
            output = interpreter.get_tensor(output_details[0]['index'])
            predicted_class = np.argmax(output[0])
            
            # Store results
            actual_labels.append(bird_idx)  # 0-4
            
            # Check if prediction is one of our 5 birds
            predicted_bird_idx = -1
            for check_bird, check_index in bird_to_index.items():
                if predicted_class == check_index:
                    predicted_bird_idx = BIRDS.index(check_bird)
                    break
            
            predicted_labels.append(predicted_bird_idx)
            image_count += 1
            loaded_count += 1
            
        except Exception as e:
            print(f"    ⚠️ Error loading {img_file}: {e}")
    
    print(f"    ✅ Loaded {loaded_count} images")

print(f"\n✅ Total images processed: {image_count}\n")

if image_count == 0:
    print("❌ No images were loaded! Please check your test folder.")
    exit(1)

# ============================================================================
# STEP 4: Calculate accuracy
# ============================================================================

# Convert to numpy arrays
actual_labels = np.array(actual_labels)
predicted_labels = np.array(predicted_labels)

# Filter: only count predictions that are in our 5 birds
valid_predictions = predicted_labels != -1
actual_filtered = actual_labels[valid_predictions]
predicted_filtered = predicted_labels[valid_predictions]

# Calculate accuracy
correct = np.sum(actual_filtered == predicted_filtered)
total = len(actual_filtered)
accuracy = correct / total if total > 0 else 0

print("=" * 60)
print("📊 RESULTS")
print("=" * 60)
print(f"Total images tested:      {image_count}")
print(f"Valid predictions:        {total}")
print(f"Correct predictions:      {correct}")
print(f"Wrong predictions:        {total - correct}")
print(f"\n🎯 ACCURACY: {accuracy*100:.2f}%")
print("=" * 60 + "\n")

# ============================================================================
# STEP 5: Create confusion matrix
# ============================================================================

print("📊 Creating confusion matrix...\n")

# Compute confusion matrix
cm = confusion_matrix(actual_filtered, predicted_filtered)

# Create plot
plt.figure(figsize=(10, 8))

sns.heatmap(cm, 
            annot=True,           # Show numbers
            fmt='d',              # Integer format
            cmap='Blues',         # Blue colors
            square=True,          # Square cells
            xticklabels=BIRDS,
            yticklabels=BIRDS,
            cbar_kws={"shrink": 0.8},
            annot_kws={"size": 14, "weight": "bold"})

plt.title(f'Confusion Matrix - Image Classification\nAccuracy: {accuracy*100:.2f}%', 
          fontsize=16, fontweight='bold', pad=20)
plt.ylabel('Actual Bird', fontsize=14, fontweight='bold')
plt.xlabel('Predicted Bird', fontsize=14, fontweight='bold')
plt.xticks(rotation=45, ha='right')
plt.yticks(rotation=0)

plt.tight_layout()
plt.savefig('confusion_matrix_images.png', dpi=300, bbox_inches='tight')

print("✅ Confusion matrix saved: confusion_matrix_images.png")
plt.show()

# ============================================================================
# STEP 6: Show per-bird accuracy
# ============================================================================

print("\n" + "=" * 60)
print("📊 PER-BIRD ACCURACY")
print("=" * 60)

for i, bird in enumerate(BIRDS):
    # How many of this bird were in the test set?
    bird_mask = actual_filtered == i
    bird_total = np.sum(bird_mask)
    
    # How many were correctly predicted?
    bird_correct = np.sum((actual_filtered == i) & (predicted_filtered == i))
    
    # Calculate accuracy for this bird
    bird_accuracy = bird_correct / bird_total if bird_total > 0 else 0
    
    print(f"{bird:25s}: {bird_correct:3d}/{bird_total:3d} correct = {bird_accuracy*100:5.1f}%")

print("=" * 60)

print("\n✅ DONE! Check 'confusion_matrix_images.png'")
print(f"\n📁 Test folder used: {TEST_FOLDER}")