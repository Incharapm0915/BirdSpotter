"""
Analyze Audio Dataset - Find birds with most audio
"""

import os
from pathlib import Path

DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'

def count_audio_per_species():
    """Count audio files for each species"""
    audio_counts = []
    
    for folder in sorted(os.listdir(DATASET_PATH)):
        if not os.path.isdir(os.path.join(DATASET_PATH, folder)):
            continue
        
        sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
        
        if not os.path.exists(sounds_path):
            continue
        
        audio_files = [f for f in os.listdir(sounds_path) 
                      if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))]
        
        if audio_files:
            audio_counts.append({
                'folder': folder,
                'name': folder.split('.', 1)[1].replace('_', ' ') if '.' in folder else folder,
                'count': len(audio_files)
            })
    
    # Sort by count (descending)
    audio_counts.sort(key=lambda x: x['count'], reverse=True)
    
    return audio_counts

print("="*70)
print("🎵 AUDIO DATASET ANALYSIS")
print("="*70)
print()

# Analyze
birds = count_audio_per_species()

print(f"✅ Total species with audio: {len(birds)}")
print(f"✅ Total audio files: {sum(b['count'] for b in birds)}")
print(f"✅ Average per species: {sum(b['count'] for b in birds) / len(birds):.1f}")
print()

# Show top 30
print("="*70)
print("TOP 30 BIRDS WITH MOST AUDIO (Best for Demo)")
print("="*70)
print(f"{'#':<4} {'Species':<40} {'Audio Files':<15}")
print("-"*70)

for i, bird in enumerate(birds[:30], 1):
    print(f"{i:<4} {bird['name']:<40} {bird['count']:<15}")

print()
print("="*70)
print("RECOMMENDATION FOR DEMO:")
print("="*70)

# Calculate if we train on top N
top_20 = birds[:20]
top_20_total = sum(b['count'] for b in top_20)
top_20_avg = top_20_total / 20

print(f"✅ Train on TOP 20 birds:")
print(f"   - Total audio: {top_20_total}")
print(f"   - Average per bird: {top_20_avg:.1f}")
print(f"   - Expected accuracy: 60-75%")
print()

top_30 = birds[:30]
top_30_total = sum(b['count'] for b in top_30)
top_30_avg = top_30_total / 30

print(f"✅ Train on TOP 30 birds:")
print(f"   - Total audio: {top_30_total}")
print(f"   - Average per bird: {top_30_avg:.1f}")
print(f"   - Expected accuracy: 50-65%")
print()

# Save list for training
print("💾 Saving top 20 birds list for training...")
with open('top_20_birds.txt', 'w') as f:
    for bird in top_20:
        f.write(f"{bird['folder']}\n")
print("✅ Saved to: top_20_birds.txt")
print()

print("🎯 NEXT STEP:")
print("   Run: python train_audio_demo.py")
print("   This will train audio model on TOP 20 birds only!")
print()