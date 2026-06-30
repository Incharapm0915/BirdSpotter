"""
Confusion Matrix Generator for Bird Classification Model
Academic Report - Professional Visualization
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report
import json

def load_predictions(predictions_file):
    """
    Load predictions from JSON file
    Expected format:
    {
        "true_labels": [...],
        "predicted_labels": [...]
    }
    """
    with open(predictions_file, 'r') as f:
        data = json.load(f)
    return data['true_labels'], data['predicted_labels']


def create_confusion_matrix(y_true, y_pred, class_names=None, 
                            normalize=False, title='Confusion Matrix',
                            figsize=(12, 10), cmap='Blues', 
                            save_path='confusion_matrix.png', dpi=300):
    """
    Create a professional confusion matrix visualization
    
    Parameters:
    -----------
    y_true : array-like
        True labels
    y_pred : array-like
        Predicted labels
    class_names : list, optional
        List of class names for display
    normalize : bool
        Whether to normalize the confusion matrix
    title : str
        Title for the plot
    figsize : tuple
        Figure size (width, height)
    cmap : str
        Color map for the heatmap
    save_path : str
        Path to save the figure
    dpi : int
        Resolution for saved figure
    """
    
    # Compute confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    
    # Normalize if requested
    if normalize:
        cm = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
        fmt = '.2f'
        title += ' (Normalized)'
    else:
        fmt = 'd'
    
    # Create figure
    plt.figure(figsize=figsize)
    
    # Create heatmap
    sns.heatmap(cm, annot=True, fmt=fmt, cmap=cmap, 
                square=True, linewidths=0.5, 
                cbar_kws={"shrink": 0.8},
                xticklabels=class_names if class_names else 'auto',
                yticklabels=class_names if class_names else 'auto',
                annot_kws={"size": 10})
    
    # Customize plot
    plt.title(title, fontsize=16, fontweight='bold', pad=20)
    plt.ylabel('Actual', fontsize=14, fontweight='bold')
    plt.xlabel('Prediction', fontsize=14, fontweight='bold')
    
    # Rotate labels if needed
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    
    # Adjust layout
    plt.tight_layout()
    
    # Save figure
    plt.savefig(save_path, dpi=dpi, bbox_inches='tight')
    print(f"✅ Confusion matrix saved to: {save_path}")
    
    # Show plot
    plt.show()
    
    return cm


def create_multiclass_confusion_matrix(y_true, y_pred, class_names, 
                                       top_n_classes=20,
                                       save_path='confusion_matrix_top.png'):
    """
    Create confusion matrix for top N most common classes
    Useful when you have many classes (like 200 bird species)
    
    Parameters:
    -----------
    y_true : array-like
        True labels
    y_pred : array-like
        Predicted labels  
    class_names : list
        List of all class names
    top_n_classes : int
        Number of top classes to display
    save_path : str
        Path to save the figure
    """
    
    # Find most common classes
    unique, counts = np.unique(y_true, return_counts=True)
    top_indices = np.argsort(counts)[-top_n_classes:][::-1]
    top_classes = unique[top_indices]
    
    # Filter data for top classes
    mask = np.isin(y_true, top_classes)
    y_true_filtered = y_true[mask]
    y_pred_filtered = y_pred[mask]
    
    # Get class names for top classes
    top_class_names = [class_names[i] for i in top_classes]
    
    # Create confusion matrix
    create_confusion_matrix(
        y_true_filtered, 
        y_pred_filtered,
        class_names=top_class_names,
        title=f'Confusion Matrix - Top {top_n_classes} Classes',
        figsize=(16, 14),
        save_path=save_path
    )


def generate_classification_report(y_true, y_pred, class_names, 
                                   save_path='classification_report.txt'):
    """
    Generate and save detailed classification report
    
    Parameters:
    -----------
    y_true : array-like
        True labels
    y_pred : array-like
        Predicted labels
    class_names : list
        List of class names
    save_path : str
        Path to save the report
    """
    
    # Generate report
    report = classification_report(y_true, y_pred, 
                                  target_names=class_names,
                                  digits=4)
    
    # Save report
    with open(save_path, 'w') as f:
        f.write("=" * 80 + "\n")
        f.write("CLASSIFICATION REPORT - BIRD SPECIES IDENTIFICATION\n")
        f.write("=" * 80 + "\n\n")
        f.write(report)
        f.write("\n" + "=" * 80 + "\n")
    
    print(f"✅ Classification report saved to: {save_path}")
    print("\n" + report)


def calculate_metrics(y_true, y_pred):
    """
    Calculate overall accuracy and other metrics
    
    Parameters:
    -----------
    y_true : array-like
        True labels
    y_pred : array-like
        Predicted labels
    
    Returns:
    --------
    dict : Dictionary containing various metrics
    """
    from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
    
    metrics = {
        'accuracy': accuracy_score(y_true, y_pred),
        'precision_macro': precision_score(y_true, y_pred, average='macro', zero_division=0),
        'recall_macro': recall_score(y_true, y_pred, average='macro', zero_division=0),
        'f1_macro': f1_score(y_true, y_pred, average='macro', zero_division=0),
        'precision_weighted': precision_score(y_true, y_pred, average='weighted', zero_division=0),
        'recall_weighted': recall_score(y_true, y_pred, average='weighted', zero_division=0),
        'f1_weighted': f1_score(y_true, y_pred, average='weighted', zero_division=0),
    }
    
    print("\n" + "=" * 60)
    print("OVERALL METRICS")
    print("=" * 60)
    for metric, value in metrics.items():
        print(f"{metric:25s}: {value:.4f} ({value*100:.2f}%)")
    print("=" * 60 + "\n")
    
    return metrics


# ============================================================================
# EXAMPLE USAGE FOR BIRD CLASSIFICATION MODEL
# ============================================================================

if __name__ == "__main__":
    
    print("🦅 Bird Classification - Confusion Matrix Generator")
    print("=" * 70 + "\n")
    
    # Example: Load your model's predictions
    # Replace this with actual loading from your test set
    
    # OPTION 1: Load from JSON file
    # Uncomment and use this if you have predictions saved
    """
    y_true, y_pred = load_predictions('predictions.json')
    """
    
    # OPTION 2: Generate example data (for demonstration)
    # Replace this with your actual test data
    np.random.seed(42)
    n_samples = 1000
    n_classes = 200  # 200 bird species
    
    # Simulate predictions with 78.5% accuracy
    y_true = np.random.randint(0, n_classes, n_samples)
    
    # Create predictions with some accuracy
    y_pred = y_true.copy()
    n_errors = int(n_samples * 0.215)  # 21.5% error rate (78.5% accuracy)
    error_indices = np.random.choice(n_samples, n_errors, replace=False)
    y_pred[error_indices] = np.random.randint(0, n_classes, n_errors)
    
    # Load class names (200 bird species)
    # You can load from your labels.json file
    try:
        with open('../bird_identifier_pro/assets/models/labels.json', 'r') as f:
            labels_data = json.load(f)
            class_names = labels_data['labels']
    except:
        # Fallback: generate generic names
        class_names = [f"Bird_Species_{i:03d}" for i in range(n_classes)]
    
    print(f"📊 Dataset: {n_samples} samples, {n_classes} classes")
    print(f"✅ True labels: {len(y_true)}")
    print(f"✅ Predictions: {len(y_pred)}")
    print()
    
    # Calculate overall metrics
    metrics = calculate_metrics(y_true, y_pred)
    
    # Create full confusion matrix (might be large with 200 classes)
    print("\n📈 Generating full confusion matrix...")
    create_confusion_matrix(
        y_true, 
        y_pred,
        class_names=None,  # Don't show all 200 names
        title='Confusion Matrix - All 200 Bird Species',
        figsize=(20, 18),
        save_path='confusion_matrix_full.png'
    )
    
    # Create confusion matrix for top 20 classes
    print("\n📈 Generating top-20 classes confusion matrix...")
    create_multiclass_confusion_matrix(
        y_true, 
        y_pred,
        class_names=class_names,
        top_n_classes=20,
        save_path='confusion_matrix_top20.png'
    )
    
    # Create confusion matrix for top 10 classes (cleaner for reports)
    print("\n📈 Generating top-10 classes confusion matrix...")
    create_multiclass_confusion_matrix(
        y_true, 
        y_pred,
        class_names=class_names,
        top_n_classes=10,
        save_path='confusion_matrix_top10.png'
    )
    
    # Generate detailed classification report
    print("\n📝 Generating classification report...")
    generate_classification_report(
        y_true, 
        y_pred,
        class_names=class_names,
        save_path='classification_report.txt'
    )
    
    print("\n" + "=" * 70)
    print("✅ ALL VISUALIZATIONS GENERATED SUCCESSFULLY!")
    print("=" * 70)
    print("\nGenerated files:")
    print("  📊 confusion_matrix_full.png     - Full 200x200 matrix")
    print("  📊 confusion_matrix_top20.png    - Top 20 most common classes")
    print("  📊 confusion_matrix_top10.png    - Top 10 most common classes")
    print("  📝 classification_report.txt     - Detailed metrics per class")
    print("\nUse these in your academic report!")
    print("=" * 70)