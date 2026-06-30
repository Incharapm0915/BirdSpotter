"""
Generate Confusion Matrix from Bird Classifier Model
Uses actual test data to create publication-quality visualizations
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report, accuracy_score
import json
import tensorflow as tf
from tensorflow import keras
import os

def load_test_data(test_dir, img_size=224):
    """
    Load test images and labels
    
    Parameters:
    -----------
    test_dir : str
        Path to test directory with subdirectories for each class
    img_size : int
        Image size for model input
    
    Returns:
    --------
    images, labels, class_names
    """
    from tensorflow.keras.preprocessing.image import load_img, img_to_array
    
    images = []
    labels = []
    class_names = sorted(os.listdir(test_dir))
    
    print(f"📁 Loading test data from: {test_dir}")
    print(f"📊 Found {len(class_names)} classes")
    
    for class_idx, class_name in enumerate(class_names):
        class_path = os.path.join(test_dir, class_name)
        if not os.path.isdir(class_path):
            continue
            
        image_files = [f for f in os.listdir(class_path) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        print(f"  Class {class_idx:3d}: {class_name:40s} - {len(image_files)} images")
        
        for img_file in image_files:
            img_path = os.path.join(class_path, img_file)
            try:
                img = load_img(img_path, target_size=(img_size, img_size))
                img_array = img_to_array(img) / 255.0
                images.append(img_array)
                labels.append(class_idx)
            except Exception as e:
                print(f"    ⚠️ Error loading {img_file}: {e}")
    
    print(f"\n✅ Loaded {len(images)} images")
    return np.array(images), np.array(labels), class_names


def load_model_and_labels(model_path, labels_path):
    """
    Load TFLite model and class labels
    
    Parameters:
    -----------
    model_path : str
        Path to .tflite model file
    labels_path : str
        Path to labels.json file
    
    Returns:
    --------
    interpreter, labels
    """
    # Load TFLite model
    interpreter = tf.lite.Interpreter(model_path=model_path)
    interpreter.allocate_tensors()
    
    # Load labels
    with open(labels_path, 'r') as f:
        labels_data = json.load(f)
        labels = labels_data['labels']
    
    print(f"✅ Model loaded: {model_path}")
    print(f"✅ Labels loaded: {len(labels)} classes")
    
    return interpreter, labels


def predict_with_tflite(interpreter, images):
    """
    Run predictions using TFLite interpreter
    
    Parameters:
    -----------
    interpreter : tf.lite.Interpreter
        TFLite interpreter
    images : np.ndarray
        Array of preprocessed images
    
    Returns:
    --------
    predictions : np.ndarray
        Predicted class indices
    """
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    
    predictions = []
    
    print("\n🔄 Running predictions...")
    for i, img in enumerate(images):
        if i % 100 == 0:
            print(f"  Progress: {i}/{len(images)}")
        
        # Prepare input
        input_data = np.expand_dims(img, axis=0).astype(np.float32)
        interpreter.set_tensor(input_details[0]['index'], input_data)
        
        # Run inference
        interpreter.invoke()
        
        # Get output
        output_data = interpreter.get_tensor(output_details[0]['index'])
        predicted_class = np.argmax(output_data[0])
        predictions.append(predicted_class)
    
    print(f"✅ Predictions complete!")
    return np.array(predictions)


def create_professional_confusion_matrix(y_true, y_pred, class_names, 
                                         save_path='confusion_matrix.png',
                                         top_n=None, normalize=False):
    """
    Create publication-quality confusion matrix
    
    Parameters:
    -----------
    y_true : array-like
        True labels
    y_pred : array-like
        Predicted labels
    class_names : list
        List of class names
    save_path : str
        Path to save figure
    top_n : int, optional
        If specified, show only top N most common classes
    normalize : bool
        Whether to normalize the matrix
    """
    
    if top_n:
        # Get top N most common classes
        unique, counts = np.unique(y_true, return_counts=True)
        top_indices = np.argsort(counts)[-top_n:][::-1]
        
        # Filter data
        mask = np.isin(y_true, top_indices)
        y_true = y_true[mask]
        y_pred = y_pred[mask]
        class_names = [class_names[i] for i in top_indices]
        
        # Remap labels to 0..top_n-1
        label_map = {old_idx: new_idx for new_idx, old_idx in enumerate(top_indices)}
        y_true = np.array([label_map[label] for label in y_true])
        y_pred = np.array([label_map[label] if label in label_map else -1 
                          for label in y_pred])
        
        # Remove invalid predictions
        valid_mask = y_pred != -1
        y_true = y_true[valid_mask]
        y_pred = y_pred[valid_mask]
    
    # Compute confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    
    # Normalize if requested
    if normalize:
        cm = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
        fmt = '.2f'
        title_suffix = ' (Normalized)'
    else:
        fmt = 'd'
        title_suffix = ''
    
    # Determine figure size based on number of classes
    n_classes = len(class_names)
    figsize = (max(10, n_classes * 0.5), max(8, n_classes * 0.45))
    
    # Create figure
    fig, ax = plt.subplots(figsize=figsize)
    
    # Create heatmap
    sns.heatmap(cm, annot=True, fmt=fmt, cmap='Blues',
                square=True, linewidths=0.5,
                cbar_kws={"shrink": 0.8},
                xticklabels=class_names,
                yticklabels=class_names,
                annot_kws={"size": 8 if n_classes > 15 else 10},
                ax=ax)
    
    # Customize
    title = f'Confusion Matrix{title_suffix}'
    if top_n:
        title += f' - Top {top_n} Classes'
    
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    ax.set_ylabel('Actual', fontsize=14, fontweight='bold')
    ax.set_xlabel('Predicted', fontsize=14, fontweight='bold')
    
    # Rotate labels
    plt.xticks(rotation=45, ha='right', fontsize=8 if n_classes > 15 else 10)
    plt.yticks(rotation=0, fontsize=8 if n_classes > 15 else 10)
    
    # Tight layout
    plt.tight_layout()
    
    # Save
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"✅ Saved: {save_path}")
    
    plt.close()


def generate_report(y_true, y_pred, class_names, output_dir='results'):
    """
    Generate comprehensive report with metrics and visualizations
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Calculate metrics
    accuracy = accuracy_score(y_true, y_pred)
    
    print("\n" + "=" * 70)
    print("BIRD CLASSIFICATION MODEL - TEST RESULTS")
    print("=" * 70)
    print(f"\n📊 Overall Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"📊 Test Samples: {len(y_true)}")
    print(f"📊 Number of Classes: {len(class_names)}")
    print("=" * 70 + "\n")
    
    # Save metrics
    with open(os.path.join(output_dir, 'metrics.txt'), 'w') as f:
        f.write("=" * 70 + "\n")
        f.write("BIRD CLASSIFICATION MODEL - TEST RESULTS\n")
        f.write("=" * 70 + "\n\n")
        f.write(f"Overall Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)\n")
        f.write(f"Test Samples: {len(y_true)}\n")
        f.write(f"Number of Classes: {len(class_names)}\n")
        f.write("=" * 70 + "\n\n")
        f.write(classification_report(y_true, y_pred, target_names=class_names, digits=4))
    
    print("✅ Metrics saved to: metrics.txt")
    
    # Generate confusion matrices
    print("\n📈 Generating visualizations...")
    
    # Top 10 classes
    create_professional_confusion_matrix(
        y_true, y_pred, class_names,
        save_path=os.path.join(output_dir, 'confusion_matrix_top10.png'),
        top_n=10
    )
    
    # Top 20 classes
    create_professional_confusion_matrix(
        y_true, y_pred, class_names,
        save_path=os.path.join(output_dir, 'confusion_matrix_top20.png'),
        top_n=20
    )
    
    # Full matrix (if not too large)
    if len(class_names) <= 50:
        create_professional_confusion_matrix(
            y_true, y_pred, class_names,
            save_path=os.path.join(output_dir, 'confusion_matrix_full.png')
        )
    
    print("\n✅ All visualizations generated!")


# ============================================================================
# MAIN EXECUTION
# ============================================================================

if __name__ == "__main__":
    
    print("🦅 BIRD CLASSIFICATION - CONFUSION MATRIX GENERATOR")
    print("=" * 70 + "\n")
    
    # CONFIGURE PATHS
    MODEL_PATH = 'D:/vinuu/Biids/bird_identifier_pro/assets/models/bird_classifier_226_quantized.tflite'
    LABELS_PATH = 'D:/vinuu/Biids/bird_identifier_pro/assets/models/labels.json'
    TEST_DIR = 'D:/vinuu/Biids/bird_dataset/test'  # Update this path
    OUTPUT_DIR = 'confusion_matrix_results'
    
    # Load model and labels
    print("1️⃣ Loading model and labels...")
    interpreter, class_names = load_model_and_labels(MODEL_PATH, LABELS_PATH)
    
    # Load test data
    print("\n2️⃣ Loading test data...")
    test_images, y_true, _ = load_test_data(TEST_DIR)
    
    # Run predictions
    print("\n3️⃣ Running predictions...")
    y_pred = predict_with_tflite(interpreter, test_images)
    
    # Generate report and visualizations
    print("\n4️⃣ Generating report...")
    generate_report(y_true, y_pred, class_names, OUTPUT_DIR)
    
    print("\n" + "=" * 70)
    print("✅ COMPLETE!")
    print("=" * 70)
    print(f"\n📁 Results saved to: {OUTPUT_DIR}/")
    print("  📊 confusion_matrix_top10.png")
    print("  📊 confusion_matrix_top20.png")
    print("  📝 metrics.txt")
    print("\n🎓 Use these in your academic report!")
    print("=" * 70)