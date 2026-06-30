"""
Confusion Matrix Analysis for Indian Bird Models
Generates detailed visualization and metrics for both image and audio models
"""

import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix, classification_report
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
import tensorflow as tf
from pathlib import Path
import json
import cv2
import librosa
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATASET_DIR = Path("D:/vinuu/Biids/bird_dataset")
IMAGE_MODEL_PATH = "D:\vinuu\Biids\bird_identifier_pro\assets\models\indian_bird_classifier_quantized.tflite"
AUDIO_MODEL_PATH = "D:/vinuu/Biids/bird_identifier_pro/assets/models/indian_bird_audio_quantized.tflite"

OUTPUT_DIR = Path("confusion_matrix_analysis")
OUTPUT_DIR.mkdir(exist_ok=True)

# Indian bird species (26 species)
INDIAN_BIRDS = [
    "Asian-Green-Bee-Eater",
    "Brown-Headed-Barbet",
    "Cattle-Egret",
    "Common-Kingfisher",
    "Common-Myna",
    "Common-Rosefinch",
    "Common-Tailorbird",
    "Coppersmith-Barbet",
    "Forest-Wagtail",
    "Gray-Wagtail",
    "Hoopoe",
    "House-Crow",
    "Indian-Grey-Hornbill",
    "Indian-Peacock",
    "Indian-Pitta",
    "Indian-Roller",
    "Jungle-Babbler",
    "Northern-Lapwing",
    "Pigeon",
    "Red-Wattled-Lapwing",
    "Ruddy-Shelduck",
    "Rufous-Treepie",
    "Sarus-Crane",
    "White-Breasted-Kingfisher",
    "White-Breasted-Waterhen",
    "White-Wagtail"
]

class ConfusionMatrixAnalyzer:
    def __init__(self, model_path, model_type='image'):
        """
        model_type: 'image' or 'audio'
        """
        self.model_path = model_path
        self.model_type = model_type
        self.labels = INDIAN_BIRDS
        self.num_classes = len(self.labels)
        
        # Load model
        print(f"📦 Loading {model_type} model...")
        self.interpreter = tf.lite.Interpreter(model_path=str(model_path))
        self.interpreter.allocate_tensors()
        
        self.input_details = self.interpreter.get_input_details()
        self.output_details = self.interpreter.get_output_details()
        
        print(f"   Input shape: {self.input_details[0]['shape']}")
        print(f"   Output shape: {self.output_details[0]['shape']}")
    
    def preprocess_image(self, image_path):
        """Preprocess image for model"""
        img = cv2.imread(str(image_path))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = cv2.resize(img, (224, 224))
        img = img.astype(np.float32) / 255.0
        img = np.expand_dims(img, axis=0)
        return img
    
    def preprocess_audio(self, audio_path):
        """Preprocess audio for model"""
        try:
            # Load audio
            audio, sr = librosa.load(audio_path, sr=22050, duration=5.0)
            
            # Create mel spectrogram
            mel_spec = librosa.feature.melspectrogram(
                y=audio, 
                sr=sr,
                n_mels=128,
                fmax=8000
            )
            
            # Convert to dB
            mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
            
            # Resize to 224x224
            mel_spec_resized = cv2.resize(mel_spec_db, (224, 224))
            
            # Normalize
            mel_spec_normalized = (mel_spec_resized - mel_spec_resized.min()) / (
                mel_spec_resized.max() - mel_spec_resized.min()
            )
            
            # Convert to 3 channels (RGB)
            mel_spec_rgb = np.stack([mel_spec_normalized] * 3, axis=-1)
            
            # Add batch dimension
            mel_spec_rgb = np.expand_dims(mel_spec_rgb, axis=0).astype(np.float32)
            
            return mel_spec_rgb
            
        except Exception as e:
            print(f"Error processing audio {audio_path}: {e}")
            return None
    
    def predict(self, data):
        """Run prediction"""
        self.interpreter.set_tensor(self.input_details[0]['index'], data)
        self.interpreter.invoke()
        output = self.interpreter.get_tensor(self.output_details[0]['index'])
        return output[0]
    
    def collect_predictions(self, data_dir):
        """Collect predictions from test/validation data"""
        print(f"\n🔍 Collecting predictions from {data_dir}...")
        
        y_true = []
        y_pred = []
        y_pred_proba = []
        
        # Check for test/valid directories
        possible_dirs = [
            data_dir / "test",
            data_dir / "valid",
            data_dir / "validation"
        ]
        
        test_dir = None
        for d in possible_dirs:
            if d.exists():
                test_dir = d
                break
        
        if not test_dir:
            print(f"⚠️  No test/valid directory found in {data_dir}")
            return None, None, None
        
        print(f"   Using directory: {test_dir}")
        
        # Process each class
        for class_idx, class_name in enumerate(tqdm(self.labels, desc="Processing classes")):
            class_dir = test_dir / class_name
            
            if not class_dir.exists():
                print(f"   ⚠️  Skipping {class_name} (directory not found)")
                continue
            
            # Get files based on model type
            if self.model_type == 'image':
                files = list(class_dir.glob("*.jpg")) + list(class_dir.glob("*.png"))
            else:  # audio
                files = list(class_dir.glob("*.wav")) + list(class_dir.glob("*.mp3"))
                # Also check augmented directory
                aug_dir = test_dir / "augmented" / class_name
                if aug_dir.exists():
                    files += list(aug_dir.glob("*.wav")) + list(aug_dir.glob("*.mp3"))
            
            if not files:
                print(f"   ⚠️  No files found for {class_name}")
                continue
            
            # Process each file
            for file_path in files[:50]:  # Limit to 50 per class for speed
                try:
                    # Preprocess
                    if self.model_type == 'image':
                        data = self.preprocess_image(file_path)
                    else:
                        data = self.preprocess_audio(file_path)
                        if data is None:
                            continue
                    
                    # Predict
                    predictions = self.predict(data)
                    predicted_class = np.argmax(predictions)
                    
                    # Store results
                    y_true.append(class_idx)
                    y_pred.append(predicted_class)
                    y_pred_proba.append(predictions)
                    
                except Exception as e:
                    print(f"   Error processing {file_path.name}: {e}")
                    continue
        
        print(f"\n✅ Collected {len(y_true)} predictions")
        
        return np.array(y_true), np.array(y_pred), np.array(y_pred_proba)
    
    def plot_confusion_matrix(self, cm, title, filename):
        """Plot beautiful confusion matrix"""
        plt.figure(figsize=(20, 18))
        
        # Create labels with shorter names
        short_labels = [label.replace('-', '\n') for label in self.labels]
        
        # Plot heatmap
        sns.heatmap(
            cm, 
            annot=True, 
            fmt='d', 
            cmap='Blues',
            xticklabels=short_labels,
            yticklabels=short_labels,
            cbar_kws={'label': 'Number of Predictions'},
            square=True,
            linewidths=0.5
        )
        
        plt.title(title, fontsize=20, pad=20)
        plt.ylabel('True Label', fontsize=14)
        plt.xlabel('Predicted Label', fontsize=14)
        plt.xticks(rotation=45, ha='right', fontsize=8)
        plt.yticks(rotation=0, fontsize=8)
        plt.tight_layout()
        
        # Save
        plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches='tight')
        print(f"   ✅ Saved: {filename}")
        plt.close()
    
    def plot_normalized_confusion_matrix(self, cm, title, filename):
        """Plot normalized confusion matrix (percentages)"""
        plt.figure(figsize=(20, 18))
        
        # Normalize
        cm_normalized = cm.astype('float') / cm.sum(axis=1)[:, np.newaxis]
        cm_normalized = np.nan_to_num(cm_normalized)  # Handle division by zero
        
        # Create labels
        short_labels = [label.replace('-', '\n') for label in self.labels]
        
        # Plot
        sns.heatmap(
            cm_normalized * 100,  # Convert to percentage
            annot=True,
            fmt='.1f',
            cmap='RdYlGn',
            xticklabels=short_labels,
            yticklabels=short_labels,
            cbar_kws={'label': 'Percentage (%)'},
            square=True,
            linewidths=0.5,
            vmin=0,
            vmax=100
        )
        
        plt.title(title, fontsize=20, pad=20)
        plt.ylabel('True Label', fontsize=14)
        plt.xlabel('Predicted Label', fontsize=14)
        plt.xticks(rotation=45, ha='right', fontsize=8)
        plt.yticks(rotation=0, fontsize=8)
        plt.tight_layout()
        
        # Save
        plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches='tight')
        print(f"   ✅ Saved: {filename}")
        plt.close()
    
    def plot_per_class_accuracy(self, cm, filename):
        """Plot per-class accuracy bar chart"""
        # Calculate per-class accuracy
        per_class_acc = []
        for i in range(len(cm)):
            if cm[i].sum() > 0:
                acc = cm[i, i] / cm[i].sum() * 100
            else:
                acc = 0
            per_class_acc.append(acc)
        
        # Create plot
        fig, ax = plt.subplots(figsize=(16, 10))
        
        colors = ['green' if acc >= 70 else 'orange' if acc >= 50 else 'red' 
                  for acc in per_class_acc]
        
        bars = ax.barh(range(len(self.labels)), per_class_acc, color=colors, alpha=0.7)
        
        # Add value labels
        for i, (bar, acc) in enumerate(zip(bars, per_class_acc)):
            ax.text(acc + 1, i, f'{acc:.1f}%', va='center', fontsize=9)
        
        ax.set_yticks(range(len(self.labels)))
        ax.set_yticklabels([label.replace('-', ' ') for label in self.labels], fontsize=10)
        ax.set_xlabel('Accuracy (%)', fontsize=12)
        ax.set_title('Per-Class Accuracy', fontsize=16, pad=20)
        ax.set_xlim(0, 105)
        ax.grid(axis='x', alpha=0.3)
        
        # Add average line
        avg_acc = np.mean(per_class_acc)
        ax.axvline(avg_acc, color='blue', linestyle='--', linewidth=2, 
                   label=f'Average: {avg_acc:.1f}%')
        ax.legend()
        
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches='tight')
        print(f"   ✅ Saved: {filename}")
        plt.close()
        
        return per_class_acc
    
    def plot_misclassification_matrix(self, cm, filename, top_n=10):
        """Plot top misclassifications"""
        # Find top misclassifications (excluding diagonal)
        misclassifications = []
        for i in range(len(cm)):
            for j in range(len(cm)):
                if i != j and cm[i, j] > 0:
                    misclassifications.append({
                        'true': self.labels[i],
                        'predicted': self.labels[j],
                        'count': cm[i, j]
                    })
        
        # Sort by count
        misclassifications.sort(key=lambda x: x['count'], reverse=True)
        top_misclass = misclassifications[:top_n]
        
        if not top_misclass:
            print("   ℹ️  No misclassifications found")
            return
        
        # Create plot
        fig, ax = plt.subplots(figsize=(14, 8))
        
        labels = [f"{m['true'].replace('-', ' ')}\n→\n{m['predicted'].replace('-', ' ')}" 
                  for m in top_misclass]
        counts = [m['count'] for m in top_misclass]
        
        bars = ax.barh(range(len(labels)), counts, color='crimson', alpha=0.7)
        
        # Add value labels
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count + 0.3, i, str(count), va='center', fontsize=10)
        
        ax.set_yticks(range(len(labels)))
        ax.set_yticklabels(labels, fontsize=9)
        ax.set_xlabel('Number of Misclassifications', fontsize=12)
        ax.set_title(f'Top {top_n} Misclassification Pairs', fontsize=16, pad=20)
        ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches='tight')
        print(f"   ✅ Saved: {filename}")
        plt.close()
    
    def generate_classification_report(self, y_true, y_pred, filename):
        """Generate and save detailed classification report"""
        report = classification_report(
            y_true, 
            y_pred, 
            target_names=self.labels,
            digits=4,
            zero_division=0
        )
        
        # Save to file
        report_path = OUTPUT_DIR / filename
        with open(report_path, 'w') as f:
            f.write(f"Classification Report - {self.model_type.upper()} Model\n")
            f.write("=" * 80 + "\n\n")
            f.write(report)
            f.write("\n\n")
            
            # Add overall metrics
            accuracy = accuracy_score(y_true, y_pred)
            precision, recall, f1, _ = precision_recall_fscore_support(
                y_true, y_pred, average='weighted', zero_division=0
            )
            
            f.write("Overall Metrics:\n")
            f.write("-" * 80 + "\n")
            f.write(f"Accuracy:  {accuracy:.4f}\n")
            f.write(f"Precision: {precision:.4f}\n")
            f.write(f"Recall:    {recall:.4f}\n")
            f.write(f"F1-Score:  {f1:.4f}\n")
        
        print(f"   ✅ Saved: {filename}")
        return accuracy, precision, recall, f1
    
    def create_summary_plot(self, metrics, filename):
        """Create summary visualization with key metrics"""
        fig = plt.figure(figsize=(16, 10))
        gs = fig.add_gridspec(2, 2, hspace=0.3, wspace=0.3)
        
        # 1. Overall metrics (top-left)
        ax1 = fig.add_subplot(gs[0, 0])
        metric_names = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
        metric_values = [
            metrics['accuracy'],
            metrics['precision'],
            metrics['recall'],
            metrics['f1']
        ]
        
        colors_metrics = ['#2ecc71' if v >= 0.7 else '#f39c12' if v >= 0.5 else '#e74c3c' 
                         for v in metric_values]
        bars = ax1.bar(metric_names, metric_values, color=colors_metrics, alpha=0.7)
        
        for bar, val in zip(bars, metric_values):
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                    f'{val:.2%}', ha='center', va='bottom', fontsize=12, fontweight='bold')
        
        ax1.set_ylim(0, 1.1)
        ax1.set_ylabel('Score', fontsize=12)
        ax1.set_title('Overall Performance Metrics', fontsize=14, fontweight='bold')
        ax1.grid(axis='y', alpha=0.3)
        
        # 2. Class distribution (top-right)
        ax2 = fig.add_subplot(gs[0, 1])
        samples_per_class = [metrics['samples_per_class'].get(label, 0) 
                            for label in self.labels]
        
        ax2.barh(range(len(self.labels)), samples_per_class, alpha=0.7, color='steelblue')
        ax2.set_yticks(range(len(self.labels)))
        ax2.set_yticklabels([l.replace('-', ' ') for l in self.labels], fontsize=8)
        ax2.set_xlabel('Number of Samples', fontsize=12)
        ax2.set_title('Test Samples per Class', fontsize=14, fontweight='bold')
        ax2.grid(axis='x', alpha=0.3)
        
        # 3. Per-class accuracy (bottom-left)
        ax3 = fig.add_subplot(gs[1, 0])
        per_class_acc = metrics['per_class_accuracy']
        
        colors_acc = ['green' if acc >= 70 else 'orange' if acc >= 50 else 'red' 
                     for acc in per_class_acc]
        ax3.barh(range(len(self.labels)), per_class_acc, color=colors_acc, alpha=0.7)
        ax3.set_yticks(range(len(self.labels)))
        ax3.set_yticklabels([l.replace('-', ' ') for l in self.labels], fontsize=8)
        ax3.set_xlabel('Accuracy (%)', fontsize=12)
        ax3.set_title('Per-Class Accuracy', fontsize=14, fontweight='bold')
        ax3.set_xlim(0, 105)
        ax3.grid(axis='x', alpha=0.3)
        
        avg_acc = np.mean(per_class_acc)
        ax3.axvline(avg_acc, color='blue', linestyle='--', linewidth=2)
        
        # 4. Model info (bottom-right)
        ax4 = fig.add_subplot(gs[1, 1])
        ax4.axis('off')
        
        info_text = f"""
        MODEL: {self.model_type.upper()}
        
        Total Classes: {self.num_classes}
        Total Test Samples: {metrics['total_samples']}
        
        PERFORMANCE:
        • Overall Accuracy: {metrics['accuracy']:.2%}
        • Average Per-Class: {np.mean(per_class_acc):.1f}%
        
        BEST PERFORMING:
        • {metrics['best_class']} ({metrics['best_accuracy']:.1f}%)
        
        NEEDS IMPROVEMENT:
        • {metrics['worst_class']} ({metrics['worst_accuracy']:.1f}%)
        
        Model Path:
        {Path(self.model_path).name}
        """
        
        ax4.text(0.1, 0.5, info_text, transform=ax4.transAxes,
                fontsize=11, verticalalignment='center',
                bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
                family='monospace')
        
        plt.suptitle(f'{self.model_type.upper()} Model - Confusion Matrix Analysis Summary',
                    fontsize=18, fontweight='bold', y=0.98)
        
        plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches='tight')
        print(f"   ✅ Saved: {filename}")
        plt.close()
    
    def analyze(self, data_dir):
        """Run complete analysis"""
        print(f"\n{'='*80}")
        print(f"🔬 CONFUSION MATRIX ANALYSIS - {self.model_type.upper()} MODEL")
        print(f"{'='*80}")
        
        # Collect predictions
        y_true, y_pred, y_pred_proba = self.collect_predictions(data_dir)
        
        if y_true is None or len(y_true) == 0:
            print("❌ No predictions collected. Cannot generate confusion matrix.")
            return
        
        # Generate confusion matrix
        print("\n📊 Generating confusion matrix...")
        cm = confusion_matrix(y_true, y_pred)
        
        # Calculate metrics
        accuracy, precision, recall, f1 = self.generate_classification_report(
            y_true, y_pred,
            f'{self.model_type}_classification_report.txt'
        )
        
        # Per-class accuracy
        print("\n📈 Calculating per-class metrics...")
        per_class_acc = self.plot_per_class_accuracy(
            cm,
            f'{self.model_type}_per_class_accuracy.png'
        )
        
        # Samples per class
        samples_per_class = {}
        for i, label in enumerate(self.labels):
            count = np.sum(y_true == i)
            samples_per_class[label] = count
        
        # Best and worst performing classes
        best_idx = np.argmax(per_class_acc)
        worst_idx = np.argmin(per_class_acc)
        
        # Compile metrics
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1': f1,
            'per_class_accuracy': per_class_acc,
            'samples_per_class': samples_per_class,
            'total_samples': len(y_true),
            'best_class': self.labels[best_idx],
            'best_accuracy': per_class_acc[best_idx],
            'worst_class': self.labels[worst_idx],
            'worst_accuracy': per_class_acc[worst_idx]
        }
        
        # Generate visualizations
        print("\n🎨 Generating visualizations...")
        
        self.plot_confusion_matrix(
            cm,
            f'{self.model_type.upper()} Model - Confusion Matrix (Counts)',
            f'{self.model_type}_confusion_matrix_counts.png'
        )
        
        self.plot_normalized_confusion_matrix(
            cm,
            f'{self.model_type.upper()} Model - Confusion Matrix (Normalized %)',
            f'{self.model_type}_confusion_matrix_normalized.png'
        )
        
        self.plot_misclassification_matrix(
            cm,
            f'{self.model_type}_top_misclassifications.png',
            top_n=15
        )
        
        self.create_summary_plot(
            metrics,
            f'{self.model_type}_analysis_summary.png'
        )
        
        # Print summary
        print("\n" + "="*80)
        print("📋 ANALYSIS SUMMARY")
        print("="*80)
        print(f"Overall Accuracy:  {accuracy:.2%}")
        print(f"Precision:         {precision:.2%}")
        print(f"Recall:            {recall:.2%}")
        print(f"F1-Score:          {f1:.2%}")
        print(f"Average Per-Class: {np.mean(per_class_acc):.1f}%")
        print(f"\nBest:  {metrics['best_class']} ({metrics['best_accuracy']:.1f}%)")
        print(f"Worst: {metrics['worst_class']} ({metrics['worst_accuracy']:.1f}%)")
        print("="*80)

def main():
    print("\n" + "="*80)
    print("🔬 INDIAN BIRD MODEL - CONFUSION MATRIX ANALYSIS")
    print("="*80)
    
    # Analyze Image Model
    if Path(IMAGE_MODEL_PATH).exists():
        print("\n" + "="*80)
        print("📸 IMAGE MODEL ANALYSIS")
        print("="*80)
        
        analyzer_image = ConfusionMatrixAnalyzer(IMAGE_MODEL_PATH, model_type='image')
        analyzer_image.analyze(DATASET_DIR)
    else:
        print(f"\n⚠️  Image model not found: {IMAGE_MODEL_PATH}")
    
    # Analyze Audio Model
    if Path(AUDIO_MODEL_PATH).exists():
        print("\n" + "="*80)
        print("🎵 AUDIO MODEL ANALYSIS")
        print("="*80)
        
        analyzer_audio = ConfusionMatrixAnalyzer(AUDIO_MODEL_PATH, model_type='audio')
        analyzer_audio.analyze(DATASET_DIR)
    else:
        print(f"\n⚠️  Audio model not found: {AUDIO_MODEL_PATH}")
    
    # Final summary
    print("\n" + "="*80)
    print("✅ ANALYSIS COMPLETE!")
    print("="*80)
    print(f"📁 Output directory: {OUTPUT_DIR.absolute()}")
    print("\nGenerated files:")
    for file in sorted(OUTPUT_DIR.glob("*")):
        print(f"   • {file.name}")
    print("="*80)

if __name__ == "__main__":
    main()