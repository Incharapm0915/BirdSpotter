"""
🔍 INDIAN BIRD MODEL ANALYSIS SCRIPT
====================================
Analyzes the trained model's confusion matrix to identify:
- Most confused species pairs
- Species with lowest accuracy
- Common misclassification patterns
- Recommendations for improvement

Run this AFTER training to analyze results
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import json
from pathlib import Path

# Paths
OUTPUT_DIR = r"D:\vinuu\Biids\indian_bird_training\outputs"
REPORTS_DIR = Path(OUTPUT_DIR) / "reports"
PLOTS_DIR = Path(OUTPUT_DIR) / "plots"
MODELS_DIR = Path(OUTPUT_DIR) / "models"

print("=" * 80)
print("🔍 INDIAN BIRD MODEL - POST-TRAINING ANALYSIS")
print("=" * 80)

# Load classification report
report_path = REPORTS_DIR / "classification_report.csv"
if not report_path.exists():
    print(f"❌ Classification report not found: {report_path}")
    print("   Please run training script first!")
    exit(1)

report_df = pd.read_csv(report_path, index_col=0)
print(f"✅ Loaded classification report")

# Load labels
labels_path = MODELS_DIR / "indian_bird_labels.json"
with open(labels_path, 'r') as f:
    labels_data = json.load(f)
bird_species = labels_data['labels']
print(f"✅ Loaded {len(bird_species)} species labels")

# ==================== SPECIES PERFORMANCE ANALYSIS ====================
print("\n" + "="*80)
print("SPECIES PERFORMANCE ANALYSIS")
print("="*80)

# Get per-species metrics (exclude avg rows)
species_df = report_df.loc[bird_species].copy()
species_df = species_df.astype(float)

# Sort by F1-score
species_df_sorted = species_df.sort_values('f1-score')

print("\n🏆 TOP 10 BEST PERFORMING SPECIES (by F1-score):")
print("-" * 80)
print(f"{'Rank':<6} {'Species':<45} {'Precision':>10} {'Recall':>10} {'F1-Score':>10}")
print("-" * 80)
for i, (species, row) in enumerate(species_df_sorted.tail(10).iloc[::-1].iterrows(), 1):
    print(f"{i:<6} {species:<45} {row['precision']:>10.3f} {row['recall']:>10.3f} {row['f1-score']:>10.3f}")

print("\n⚠️  BOTTOM 10 WORST PERFORMING SPECIES (by F1-score):")
print("-" * 80)
print(f"{'Rank':<6} {'Species':<45} {'Precision':>10} {'Recall':>10} {'F1-Score':>10}")
print("-" * 80)
for i, (species, row) in enumerate(species_df_sorted.head(10).iterrows(), 1):
    print(f"{i:<6} {species:<45} {row['precision']:>10.3f} {row['recall']:>10.3f} {row['f1-score']:>10.3f}")

# Identify problem species (F1 < 0.7)
problem_species = species_df_sorted[species_df_sorted['f1-score'] < 0.7]
if len(problem_species) > 0:
    print(f"\n🚨 SPECIES NEEDING IMPROVEMENT (F1 < 0.70): {len(problem_species)}")
    print("-" * 80)
    for species, row in problem_species.iterrows():
        print(f"   • {species:<45} F1: {row['f1-score']:.3f}")
else:
    print(f"\n✅ All species have F1-score >= 0.70!")

# ==================== ACCURACY DISTRIBUTION ====================
print("\n" + "="*80)
print("ACCURACY DISTRIBUTION")
print("="*80)

f1_scores = species_df['f1-score'].values
print(f"\nF1-Score Statistics:")
print(f"   Mean:   {np.mean(f1_scores):.3f}")
print(f"   Median: {np.median(f1_scores):.3f}")
print(f"   Std:    {np.std(f1_scores):.3f}")
print(f"   Min:    {np.min(f1_scores):.3f}")
print(f"   Max:    {np.max(f1_scores):.3f}")

# Plot F1-score distribution
plt.figure(figsize=(12, 6))
plt.subplot(1, 2, 1)
plt.hist(f1_scores, bins=20, edgecolor='black', alpha=0.7)
plt.axvline(np.mean(f1_scores), color='red', linestyle='--', label=f'Mean: {np.mean(f1_scores):.3f}')
plt.axvline(np.median(f1_scores), color='green', linestyle='--', label=f'Median: {np.median(f1_scores):.3f}')
plt.xlabel('F1-Score')
plt.ylabel('Number of Species')
plt.title('F1-Score Distribution')
plt.legend()
plt.grid(True, alpha=0.3)

plt.subplot(1, 2, 2)
plt.boxplot([species_df['precision'], species_df['recall'], species_df['f1-score']], 
            labels=['Precision', 'Recall', 'F1-Score'])
plt.ylabel('Score')
plt.title('Metrics Distribution')
plt.grid(True, alpha=0.3)

plt.tight_layout()
dist_path = PLOTS_DIR / 'performance_distribution.png'
plt.savefig(dist_path, dpi=150)
print(f"\n✅ Distribution plot saved: {dist_path}")
plt.close()

# ==================== PER-SPECIES PERFORMANCE PLOT ====================
plt.figure(figsize=(16, 10))
species_df_sorted_full = species_df.sort_values('f1-score')
y_pos = np.arange(len(species_df_sorted_full))

plt.barh(y_pos, species_df_sorted_full['f1-score'], alpha=0.8, color='steelblue')
plt.yticks(y_pos, species_df_sorted_full.index, fontsize=8)
plt.xlabel('F1-Score')
plt.title('F1-Score by Species (sorted)', fontsize=14)
plt.axvline(x=0.7, color='red', linestyle='--', label='Target: 0.70')
plt.axvline(x=np.mean(f1_scores), color='green', linestyle='--', label=f'Mean: {np.mean(f1_scores):.3f}')
plt.legend()
plt.grid(True, alpha=0.3, axis='x')
plt.tight_layout()

species_plot_path = PLOTS_DIR / 'species_f1scores.png'
plt.savefig(species_plot_path, dpi=150, bbox_inches='tight')
print(f"✅ Species performance plot saved: {species_plot_path}")
plt.close()

# ==================== CONFUSION PATTERNS ====================
print("\n" + "="*80)
print("CONFUSION PATTERNS ANALYSIS")
print("="*80)

# Note: We can't analyze confusion matrix here without the actual CM
# This would require loading the confusion matrix from training
print("\nℹ️  Detailed confusion analysis available in:")
print(f"   • {PLOTS_DIR / 'confusion_matrix.png'}")
print(f"   • {PLOTS_DIR / 'confusion_matrix_normalized.png'}")

# ==================== RECOMMENDATIONS ====================
print("\n" + "="*80)
print("📋 RECOMMENDATIONS FOR IMPROVEMENT")
print("="*80)

if len(problem_species) > 0:
    print("\n1. DATA COLLECTION:")
    print("   Collect more images for species with low F1-scores:")
    for species, row in problem_species.head(5).iterrows():
        print(f"      • {species} (current F1: {row['f1-score']:.3f})")
    
    print("\n2. DATA AUGMENTATION:")
    print("   Apply targeted augmentation for problem species:")
    print("      • Increase rotation/zoom range")
    print("      • Add more brightness variation")
    print("      • Try different camera angles")
    
    print("\n3. MODEL TUNING:")
    print("   • Increase training epochs for better convergence")
    print("   • Try different learning rate schedules")
    print("   • Add class weights to handle imbalanced classes")
    
    print("\n4. ARCHITECTURE:")
    print("   • Try EfficientNet instead of MobileNetV2")
    print("   • Increase model capacity (more layers/neurons)")
    print("   • Experiment with different optimizers (AdamW, SGD)")

else:
    print("\n✅ MODEL PERFORMANCE IS EXCELLENT!")
    print("\nOptional improvements:")
    print("   • Further fine-tuning for marginal gains")
    print("   • Collect more diverse images for robustness")
    print("   • Test on real-world field conditions")

# ==================== SUMMARY REPORT ====================
print("\n" + "="*80)
print("📊 ANALYSIS SUMMARY")
print("="*80)

summary = {
    "total_species": len(bird_species),
    "mean_f1_score": float(np.mean(f1_scores)),
    "median_f1_score": float(np.median(f1_scores)),
    "min_f1_score": float(np.min(f1_scores)),
    "max_f1_score": float(np.max(f1_scores)),
    "species_above_70": int(sum(f1_scores >= 0.7)),
    "species_above_80": int(sum(f1_scores >= 0.8)),
    "species_above_90": int(sum(f1_scores >= 0.9)),
    "problem_species_count": len(problem_species),
    "problem_species": [
        {
            "name": species,
            "f1_score": float(row['f1-score']),
            "precision": float(row['precision']),
            "recall": float(row['recall'])
        }
        for species, row in problem_species.iterrows()
    ],
    "top_performers": [
        {
            "name": species,
            "f1_score": float(row['f1-score']),
            "precision": float(row['precision']),
            "recall": float(row['recall'])
        }
        for species, row in species_df_sorted.tail(5).iloc[::-1].iterrows()
    ]
}

summary_path = REPORTS_DIR / 'analysis_summary.json'
with open(summary_path, 'w') as f:
    json.dump(summary, f, indent=2)
print(f"\n✅ Analysis summary saved: {summary_path}")

print(f"\nOverall Performance:")
print(f"   Mean F1-Score:        {summary['mean_f1_score']:.3f}")
print(f"   Species ≥ 70% F1:     {summary['species_above_70']}/{len(bird_species)}")
print(f"   Species ≥ 80% F1:     {summary['species_above_80']}/{len(bird_species)}")
print(f"   Species ≥ 90% F1:     {summary['species_above_90']}/{len(bird_species)}")
print(f"   Problem Species:      {summary['problem_species_count']}")

print("\n" + "="*80)
print("✅ ANALYSIS COMPLETE!")
print("="*80)
print(f"\nGenerated files:")
print(f"   • {dist_path}")
print(f"   • {species_plot_path}")
print(f"   • {summary_path}")
print("\n")