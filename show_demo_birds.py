"""
Show which birds are available for audio demo
"""

import os
import json

DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
MODEL_PATH = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'
MIN_SAMPLES = 15

def count_audio(sounds_path):
    if not os.path.exists(sounds_path):
        return 0
    return len([f for f in os.listdir(sounds_path) 
               if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))])

print("="*70)
print("🎵 BIRDS AVAILABLE FOR AUDIO DEMO")
print("="*70)
print()

# Get birds with good audio
bird_folders = sorted([f for f in os.listdir(DATASET_PATH) 
                      if os.path.isdir(os.path.join(DATASET_PATH, f))])

demo_birds = []
for folder in bird_folders:
    sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
    count = count_audio(sounds_path)
    
    if count >= MIN_SAMPLES:
        clean_name = folder.split('.', 1)[1].replace('_', ' ') if '.' in folder else folder.replace('_', ' ')
        demo_birds.append({
            'folder': folder,
            'name': clean_name,
            'count': count
        })

demo_birds.sort(key=lambda x: x['count'], reverse=True)

print(f"Found {len(demo_birds)} birds with {MIN_SAMPLES}+ audio samples\n")
print("TOP BIRDS FOR DEMO (Most Audio):")
print("-" * 70)

for i, bird in enumerate(demo_birds, 1):
    stars = "⭐" * min(5, bird['count'] // 10)
    print(f"{i:3d}. {bird['name']:40s} ({bird['count']:3d} samples) {stars}")

print("\n" + "="*70)
print("💡 RECOMMENDATION FOR DEMO:")
print("="*70)
print("\nUse birds from the TOP of this list for your presentation:")
print("They have the most audio samples = best accuracy!\n")

# Try to load existing audio_labels.json
audio_labels_path = os.path.join(MODEL_PATH, 'audio_labels.json')
if os.path.exists(audio_labels_path):
    with open(audio_labels_path, 'r') as f:
        data = json.load(f)
    
    print("✅ Your current audio model includes these birds:")
    print("-" * 70)
    for i, label in enumerate(data['labels'], 1):
        print(f"{i:3d}. {label}")
    print(f"\nTotal: {len(data['labels'])} species in audio model")
else:
    print("⚠️ No audio_labels.json found. Train the model first!")

print("\n" + "="*70)