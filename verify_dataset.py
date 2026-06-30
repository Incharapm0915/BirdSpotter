"""
Dataset Verification Script
Run this BEFORE training to verify your dataset is ready
"""

import os
import json

DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'

print("=" * 80)
print("🔍 BIRD AUDIO DATASET VERIFICATION")
print("=" * 80)
print(f"📁 Checking: {DATASET_PATH}\n")

if not os.path.exists(DATASET_PATH):
    print("❌ ERROR: Dataset path does not exist!")
    print(f"   Path: {DATASET_PATH}")
    print("\n💡 Fix: Update DATASET_PATH in this script to your actual path")
    exit()

print("✅ Dataset folder found\n")

# Check structure
bird_folders = sorted([f for f in os.listdir(DATASET_PATH) 
                      if os.path.isdir(os.path.join(DATASET_PATH, f))])

print(f"📊 Found {len(bird_folders)} bird folders\n")

# Analyze audio availability
birds_with_audio = []
birds_without_audio = []

print("🔍 Checking for audio files...\n")

for folder in bird_folders:
    sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
    
    if not os.path.exists(sounds_path):
        birds_without_audio.append({'folder': folder, 'reason': 'No sounds folder'})
        continue
    
    audio_files = [f for f in os.listdir(sounds_path) 
                  if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac', '.m4a'))]
    
    if not audio_files:
        birds_without_audio.append({'folder': folder, 'reason': 'Sounds folder empty'})
    else:
        # Get clean name
        if '.' in folder:
            clean_name = folder.split('.', 1)[1].replace('_', ' ')
        else:
            clean_name = folder.replace('_', ' ')
        
        birds_with_audio.append({
            'folder': folder,
            'name': clean_name,
            'count': len(audio_files)
        })

# Sort by count
birds_with_audio.sort(key=lambda x: x['count'], reverse=True)

print("=" * 80)
print("📊 AUDIO AVAILABILITY SUMMARY")
print("=" * 80)
print(f"✅ Birds WITH audio: {len(birds_with_audio)}")
print(f"❌ Birds WITHOUT audio: {len(birds_without_audio)}")
print(f"📈 Coverage: {len(birds_with_audio)/len(bird_folders)*100:.1f}%")
print("=" * 80)

# Top birds with most audio
print("\n🏆 TOP 20 BIRDS WITH MOST AUDIO:\n")
for i, bird in enumerate(birds_with_audio[:20], 1):
    name = bird['name']
    count = bird['count']
    
    if count >= 30:
        rating = "⭐⭐⭐ EXCELLENT"
    elif count >= 20:
        rating = "⭐⭐ GOOD"
    elif count >= 10:
        rating = "⭐ OK"
    else:
        rating = "⚠️ LOW"
    
    print(f"   {i:2d}. {name:40s} ({count:3d} samples) {rating}")

# Quality categories
excellent = [b for b in birds_with_audio if b['count'] >= 30]
good = [b for b in birds_with_audio if 20 <= b['count'] < 30]
ok = [b for b in birds_with_audio if 10 <= b['count'] < 20]
low = [b for b in birds_with_audio if b['count'] < 10]

print(f"\n📊 QUALITY BREAKDOWN:")
print(f"   ⭐⭐⭐ Excellent (30+ samples): {len(excellent)}")
print(f"   ⭐⭐ Good (20-29 samples): {len(good)}")
print(f"   ⭐ OK (10-19 samples): {len(ok)}")
print(f"   ⚠️ Low (<10 samples): {len(low)}")

# Recommendations
print(f"\n💡 RECOMMENDATIONS:\n")

if len(excellent) >= 10:
    print(f"✅ You have {len(excellent)} birds with EXCELLENT audio (30+ samples)")
    print(f"   → Perfect for training a high-accuracy demo model!")
    print(f"   → Recommended: Use train_exact_10_birds.py or train_perfect_demo_audio.py")
    print(f"   → Expected accuracy: 85-95%")
elif len(birds_with_audio) >= 20:
    print(f"✅ You have {len(birds_with_audio)} birds with audio")
    print(f"   → Enough for a good model, but may have lower accuracy")
    print(f"   → Recommended: Focus on top {min(20, len(excellent) + len(good))} birds")
    print(f"   → Expected accuracy: 70-85%")
else:
    print(f"⚠️ Only {len(birds_with_audio)} birds have audio")
    print(f"   → May not be enough for reliable model")
    print(f"   → Recommended: Add more audio files or reduce bird count")

# Check specific demo birds
print(f"\n🎯 CHECKING YOUR 10 DEMO BIRDS:\n")

demo_birds = [
    '011.Rusty_Blackbird',
    '013.Bobolink',
    '014.Indigo_Bunting',
    '015.Lazuli_Bunting',
    '016.Painted_Bunting',
    '017.Cardinal',
    '018.Spotted_Catbird',
    '021.Eastern_Towhee',
    '027.Shiny_Cowbird',
    '028.Brown_Creeper'
]

demo_status = []
for folder in demo_birds:
    bird_data = next((b for b in birds_with_audio if b['folder'] == folder), None)
    
    if bird_data:
        demo_status.append({
            'name': bird_data['name'],
            'count': bird_data['count'],
            'status': '✅'
        })
    else:
        # Check if folder exists at all
        if folder in bird_folders:
            demo_status.append({
                'name': folder,
                'count': 0,
                'status': '❌ No audio'
            })
        else:
            demo_status.append({
                'name': folder,
                'count': 0,
                'status': '❌ Folder not found'
            })

for i, bird in enumerate(demo_status, 1):
    status = bird['status']
    name = bird['name']
    count = bird['count']
    
    if status == '✅':
        print(f"   {i:2d}. {status} {name:30s} ({count} samples)")
    else:
        print(f"   {i:2d}. {status} {name:30s}")

demo_ready = sum(1 for b in demo_status if b['status'] == '✅')
print(f"\n   Demo birds ready: {demo_ready}/10")

if demo_ready == 10:
    print(f"\n   🎉 PERFECT! All 10 demo birds are ready!")
    print(f"   → Run: python train_exact_10_birds.py")
elif demo_ready >= 7:
    print(f"\n   ⚠️ Most demo birds ready, but {10 - demo_ready} missing")
    print(f"   → Either add missing birds or update DEMO_BIRDS list in script")
else:
    print(f"\n   ❌ Not enough demo birds ready ({demo_ready}/10)")
    print(f"   → Choose different birds from top 20 list above")

# Save report
report = {
    "total_folders": len(bird_folders),
    "birds_with_audio": len(birds_with_audio),
    "birds_without_audio": len(birds_without_audio),
    "coverage_percent": len(birds_with_audio)/len(bird_folders)*100,
    "excellent_birds": len(excellent),
    "good_birds": len(good),
    "ok_birds": len(ok),
    "low_birds": len(low),
    "demo_birds_ready": demo_ready,
    "top_20_birds": [
        {
            "name": b['name'],
            "folder": b['folder'],
            "samples": b['count']
        }
        for b in birds_with_audio[:20]
    ]
}

with open('dataset_verification_report.json', 'w') as f:
    json.dump(report, f, indent=2)

print("\n" + "=" * 80)
print("✅ Verification complete!")
print("💾 Report saved to: dataset_verification_report.json")
print("=" * 80)

# Final recommendation
print("\n🚀 NEXT STEPS:\n")

if demo_ready >= 8:
    print("1. ✅ Your dataset is ready!")
    print("2. 📝 Review top 20 birds above")
    print("3. 🎯 Choose which script to run:")
    print("   → train_exact_10_birds.py (for the specific 10 birds)")
    print("   → train_perfect_demo_audio.py (for top 10-20 birds)")
    print("4. 🚀 Start training!")
else:
    print("1. ⚠️ Add more audio files for your demo birds")
    print("2. 📝 OR choose different birds from top 20 list")
    print("3. 🔧 Update DEMO_BIRDS list in train_exact_10_birds.py")
    print("4. 🚀 Then start training!")

print("\n" + "=" * 80)