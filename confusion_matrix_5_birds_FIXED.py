"""
Simple Confusion Matrix for 5 Bird Species
For Academic Report - Quick Accuracy Calculation
FIXED VERSION - Uses birds that exist in your dataset
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, accuracy_score, classification_report
import json
import os

# ============================================================================
# CONFIGURATION - Select your 5 bird species
# ============================================================================

# ✅ FIXED: These birds exist in your labels.json!
SELECTED_BIRDS = [
    "American Goldfinch",      # Index 46
    "Blue Jay",                # Index 72
    "Cardinal",                # Index 16 (NOT "Northern Cardinal")
    "House Sparrow",           # Index 117
    "American Crow"            # Index 28 (replaces American Robin)
]

# Paths
MODEL_PATH = 'D:/vinuu/Biids/bird_identifier_pro/assets/models/bird_classifier_226_quantized.tflite'
LABELS_PATH = 'D:/vinuu/Biids/bird_identifier_pro/assets/models/labels.json'
TEST_DIR = 'D:/vinuu/Biids/bird_dataset/test'

# ============================================================================
# FUNCTIONS
# ============================================================================

def load_labels(labels_path):
    """Load all bird labels from JSON"""
    with open(labels_path, 'r') as f:
        data = json.load(f)
        return data['labels']


def find_bird_indices(all_labels, selected_birds):
    """Find indices of selected birds in the full label list"""
    indices = {}
    for bird in selected_birds:
        for i, label in enumerate(all_labels):
            # Normalize both strings for comparison
            bird_normalized = bird.lower().replace(' ', '_').replace('-', '_')
            label_normalized = label.lower().replace('-', '_').replace(' ', '_')
            
            if bird_normalized == label_normalized or bird_normalized in label_normalized:
                indices[bird] = i
                print(f"✅ Found: {bird:25s} at index {i:3d} ({label})")
                break
    return indices


def load_test_images_for_selected_birds(test_dir, all_labels, selected_birds, bird_indices, max_per_class=50):
    """
    Load test images only for selected 5 bird species
    
    Parameters:
    -----------
    test_dir : str
        Path to test directory
    all_labels : list
        All bird labels
    selected_birds : list
        List of 5 selected bird names
    bird_indices : dict
        Mapping of bird names to their indices
    max_per_class : int
        Maximum images to load per class
    
    Returns:
    --------
    images, labels (as numpy arrays)
    """
    from tensorflow.keras.preprocessing.image import load_img, img_to_array
    
    images = []
    labels = []
    
    print("\n📁 Loading test images for 5 selected birds...")
    
    for bird_name in selected_birds:
        if bird_name not in bird_indices:
            print(f"⚠️ Skipping {bird_name} - not found in labels")
            continue
        
        class_idx = bird_indices[bird_name]
        class_label = all_labels[class_idx]
        
        # Find directory for this bird
        class_dir = None
        for dir_name in os.listdir(test_dir):
            dir_path = os.path.join(test_dir, dir_name)
            if os.path.isdir(dir_path):
                # Normalize directory name for comparison
                dir_normalized = dir_name.lower().replace('-', '_').replace(' ', '_')
                label_normalized = class_label.lower().replace('-', '_').replace(' ', '_')
                
                if label_normalized in dir_normalized or dir_normalized in label_normalized:
                    class_dir = dir_path
                    break
        
        if not class_dir:
            print(f"⚠️ Directory not found for: {bird_name}")
            continue
        
        # Load images
        image_files = [f for f in os.listdir(class_dir) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))][:max_per_class]
        
        print(f"  📸 {bird_name:25s}: Loading {len(image_files):3d} images from {os.path.basename(class_dir)}")
        
        for img_file in image_files:
            img_path = os.path.join(class_dir, img_file)
            try:
                img = load_img(img_path, target_size=(224, 224))
                img_array = img_to_array(img) / 255.0
                images.append(img_array)
                labels.append(selected_birds.index(bird_name))  # Use 0-4 labels
            except Exception as e:
                print(f"    ⚠️ Error loading {img_file}: {e}")
    
    print(f"\n✅ Loaded {len(images)} total images")
    return np.array(images), np.array(labels)


def predict_with_tflite(model_path, images, bird_indices, selected_birds):
    """
    Run predictions using TFLite model
    
    Returns predictions mapped to 0-4 for the 5 selected birds
    """
    import tensorflow as tf
    
    interpreter = tf.lite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    predictions = []
    
    print("\n🔄 Running predictions...")
    for i, img in enumerate(images):
        if i % 50 == 0:
            print(f"  Progress: {i}/{len(images)}")
        
        # Prepare input
        input_data = np.expand_dims(img, axis=0).astype(np.float32)
        interpreter.set_tensor(input_details[0]['index'], input_data)
        
        # Run inference
        interpreter.invoke()
        
        # Get output
        output_data = interpreter.get_tensor(output_details[0]['index'])
        predicted_class_idx = np.argmax(output_data[0])
        
        # Map prediction to 0-4 if it's one of our 5 birds, else -1
        predicted_label = -1
        for bird_name, orig_idx in bird_indices.items():
            if predicted_class_idx == orig_idx:
                predicted_label = selected_birds.index(bird_name)
                break
        
        predictions.append(predicted_label)
    
    print("✅ Predictions complete!")
    return np.array(predictions)


def create_confusion_matrix(y_true, y_pred, class_names, save_path='confusion_matrix_5birds.png'):
    """
    Create professional confusion matrix for 5 birds
    """
    # Filter out predictions that aren't in our 5 classes
    valid_mask = y_pred != -1
    y_true_filtered = y_true[valid_mask]
    y_pred_filtered = y_pred[valid_mask]
    
    # Compute confusion matrix
    cm = confusion_matrix(y_true_filtered, y_pred_filtered)
    
    # Calculate accuracy
    accuracy = accuracy_score(y_true_filtered, y_pred_filtered)
    
    # Create figure
    plt.figure(figsize=(10, 8))
    
    # Create heatmap
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                square=True, linewidths=0.5,
                cbar_kws={"shrink": 0.8},
                xticklabels=class_names,
                yticklabels=class_names,
                annot_kws={"size": 14, "weight": "bold"})
    
    # Customize
    plt.title(f'Confusion Matrix - 5 Bird Species\nAccuracy: {accuracy*100:.2f}%', 
              fontsize=16, fontweight='bold', pad=20)
    plt.ylabel('Actual', fontsize=14, fontweight='bold')
    plt.xlabel('Prediction', fontsize=14, fontweight='bold')
    
    # Rotate labels
    plt.xticks(rotation=45, ha='right', fontsize=12)
    plt.yticks(rotation=0, fontsize=12)
    
    # Tight layout
    plt.tight_layout()
    
    # Save
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"\n✅ Confusion matrix saved: {save_path}")
    
    plt.show()
    
    return cm, accuracy


def print_detailed_metrics(y_true, y_pred, class_names):
    """Print detailed metrics for each class"""
    # Filter valid predictions
    valid_mask = y_pred != -1
    y_true_filtered = y_true[valid_mask]
    y_pred_filtered = y_pred[valid_mask]
    
    print("\n" + "=" * 70)
    print("DETAILED METRICS - 5 BIRD SPECIES")
    print("=" * 70)
    
    # Overall accuracy
    accuracy = accuracy_score(y_true_filtered, y_pred_filtered)
    print(f"\n📊 Overall Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"📊 Total Test Samples: {len(y_true_filtered)}")
    print(f"📊 Correct Predictions: {np.sum(y_true_filtered == y_pred_filtered)}")
    print(f"📊 Incorrect Predictions: {np.sum(y_true_filtered != y_pred_filtered)}")
    
    # Per-class metrics
    print("\n" + "-" * 70)
    print(f"{'Class':<25s} {'Precision':<12s} {'Recall':<12s} {'F1-Score':<12s} {'Support':<10s}")
    print("-" * 70)
    
    from sklearn.metrics import precision_recall_fscore_support
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true_filtered, y_pred_filtered, average=None, zero_division=0
    )
    
    for i, class_name in enumerate(class_names):
        print(f"{class_name:<25s} {precision[i]:<12.4f} {recall[i]:<12.4f} {f1[i]:<12.4f} {support[i]:<10d}")
    
    print("-" * 70)
    print(f"{'AVERAGE':<25s} {np.mean(precision):<12.4f} {np.mean(recall):<12.4f} {np.mean(f1):<12.4f} {np.sum(support):<10d}")
    print("=" * 70 + "\n")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    
    print("🦅 CONFUSION MATRIX FOR 5 BIRD SPECIES")
    print("=" * 70)
    print("\nSelected Birds:")
    for i, bird in enumerate(SELECTED_BIRDS, 1):
        print(f"  {i}. {bird}")
    print("=" * 70 + "\n")
    
    # Step 1: Load labels
    print("1️⃣ Loading labels...")
    all_labels = load_labels(LABELS_PATH)
    print(f"✅ Loaded {len(all_labels)} total bird species")
    
    # Step 2: Find indices of selected birds
    print("\n2️⃣ Finding selected birds in label list...")
    bird_indices = find_bird_indices(all_labels, SELECTED_BIRDS)
    
    if len(bird_indices) != 5:
        print(f"\n⚠️ Warning: Only found {len(bird_indices)} out of 5 birds!")
        print("Please check the bird names and labels.json file.")
        print("\nFound birds:")
        for bird, idx in bird_indices.items():
            print(f"  - {bird} (index {idx})")
        exit(1)
    
    # Step 3: Load test images
    print("\n3️⃣ Loading test images...")
    test_images, y_true = load_test_images_for_selected_birds(
        TEST_DIR, all_labels, SELECTED_BIRDS, bird_indices, max_per_class=50
    )
    
    if len(test_images) == 0:
        print("\n❌ No test images found! Please check your test directory.")
        exit(1)
    
    # Step 4: Run predictions
    print("\n4️⃣ Running predictions...")
    y_pred = predict_with_tflite(MODEL_PATH, test_images, bird_indices, SELECTED_BIRDS)
    
    # Step 5: Create confusion matrix
    print("\n5️⃣ Generating confusion matrix...")
    cm, accuracy = create_confusion_matrix(y_true, y_pred, SELECTED_BIRDS)
    
    # Step 6: Print detailed metrics
    print_detailed_metrics(y_true, y_pred, SELECTED_BIRDS)
    
    print("\n" + "=" * 70)
    print("✅ COMPLETE!")
    print("=" * 70)
    print(f"\n📊 Final Accuracy: {accuracy*100:.2f}%")
    print("📁 Confusion matrix saved: confusion_matrix_5birds.png")
    print("\n🎓 Use this in your academic report!")
    print("=" * 70)