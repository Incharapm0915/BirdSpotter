"""
Audio Data Quality Checker
Diagnoses problems with your bird audio dataset
"""

import os
import librosa
import numpy as np
from tqdm import tqdm

DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'

DEMO_BIRDS = [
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

print("="*80)
print("🔍 AUDIO DATA QUALITY CHECKER")
print("="*80)
print()

issues_found = []
birds_data = []

for bird_folder in DEMO_BIRDS:
    sounds_path = os.path.join(DATASET_PATH, bird_folder, 'sounds')
    
    if not os.path.exists(sounds_path):
        print(f"❌ {bird_folder}: sounds/ folder NOT FOUND")
        issues_found.append(f"{bird_folder}: No sounds folder")
        continue
    
    audio_files = [f for f in os.listdir(sounds_path)
                   if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac', '.m4a'))]
    
    if not audio_files:
        print(f"❌ {bird_folder}: sounds/ folder is EMPTY")
        issues_found.append(f"{bird_folder}: Empty sounds folder")
        continue
    
    print(f"\n🔍 Checking: {bird_folder}")
    print(f"   Found {len(audio_files)} audio files")
    
    bird_issues = []
    valid_count = 0
    durations = []
    
    for audio_file in tqdm(audio_files, desc="   Scanning", leave=False):
        audio_path = os.path.join(sounds_path, audio_file)
        
        try:
            # Try to load audio
            y, sr = librosa.load(audio_path, sr=22050, duration=10)
            duration = len(y) / sr
            durations.append(duration)
            
            # Check if audio is valid
            if len(y) == 0:
                bird_issues.append(f"Empty: {audio_file}")
            elif duration < 1.0:
                bird_issues.append(f"Too short ({duration:.1f}s): {audio_file}")
            elif np.max(np.abs(y)) < 0.001:
                bird_issues.append(f"Silent/very quiet: {audio_file}")
            else:
                valid_count += 1
                
        except Exception as e:
            bird_issues.append(f"Corrupt/unreadable: {audio_file} ({str(e)[:50]})")
    
    # Summary for this bird
    print(f"   ✅ Valid files: {valid_count}/{len(audio_files)}")
    
    if durations:
        print(f"   📊 Duration: {np.mean(durations):.1f}s avg (min: {np.min(durations):.1f}s, max: {np.max(durations):.1f}s)")
    
    if bird_issues:
        print(f"   ⚠️  Issues found: {len(bird_issues)}")
        for issue in bird_issues[:3]:  # Show first 3 issues
            print(f"      - {issue}")
        if len(bird_issues) > 3:
            print(f"      ... and {len(bird_issues)-3} more issues")
        
        issues_found.extend([f"{bird_folder}: {issue}" for issue in bird_issues])
    
    birds_data.append({
        'folder': bird_folder,
        'total_files': len(audio_files),
        'valid_files': valid_count,
        'issues': len(bird_issues),
        'avg_duration': np.mean(durations) if durations else 0
    })

# Final summary
print("\n" + "="*80)
print("📊 SUMMARY")
print("="*80)

total_files = sum(b['total_files'] for b in birds_data)
total_valid = sum(b['valid_files'] for b in birds_data)
total_issues = len(issues_found)

print(f"\n📈 Overall Statistics:")
print(f"   Total audio files: {total_files}")
print(f"   Valid files: {total_valid} ({total_valid/total_files*100:.1f}%)")
print(f"   Issues found: {total_issues}")

print(f"\n🎯 Per-Bird Status:")
for bird in birds_data:
    name = bird['folder'].split('.', 1)[1] if '.' in bird['folder'] else bird['folder']
    valid_pct = bird['valid_files']/bird['total_files']*100 if bird['total_files'] > 0 else 0
    
    if valid_pct >= 90:
        status = "✅ GOOD"
    elif valid_pct >= 70:
        status = "⚠️  OK"
    else:
        status = "❌ POOR"
    
    print(f"   {name:30s}: {bird['valid_files']:2d}/{bird['total_files']:2d} valid ({valid_pct:5.1f}%) {status}")

# Diagnose training failure
print(f"\n🔬 DIAGNOSIS:")

if total_issues == 0:
    print("   ✅ All audio files are valid!")
    print("   → Training failure likely due to:")
    print("      - Very similar bird calls (hard to distinguish)")
    print("      - Need more training time")
    print("      - Try the improved training script below")
elif total_issues < total_files * 0.1:
    print(f"   ⚠️  Found {total_issues} issues ({total_issues/total_files*100:.1f}% of files)")
    print("   → This is acceptable, try improved training script")
elif total_issues < total_files * 0.3:
    print(f"   ❌ Found {total_issues} issues ({total_issues/total_files*100:.1f}% of files)")
    print("   → Too many bad files! Clean up dataset:")
    print("      1. Remove corrupt/silent files")
    print("      2. Remove very short files (<1 second)")
    print("      3. Re-run training")
else:
    print(f"   💥 CRITICAL: {total_issues} issues ({total_issues/total_files*100:.1f}% of files)")
    print("   → Dataset has major quality problems!")
    print("      - Many corrupt or invalid files")
    print("      - Need to clean dataset before training")

# Recommendations
print(f"\n💡 RECOMMENDATIONS:")

problem_birds = [b for b in birds_data if b['valid_files'] < b['total_files'] * 0.7]
if problem_birds:
    print(f"\n   🔴 Problem Birds (clean these first):")
    for bird in problem_birds:
        name = bird['folder'].split('.', 1)[1] if '.' in bird['folder'] else bird['folder']
        print(f"      - {name}: {bird['issues']} issues")

good_birds = [b for b in birds_data if b['valid_files'] >= b['total_files'] * 0.9 and b['valid_files'] >= 20]
if len(good_birds) >= 5:
    print(f"\n   ✅ Good Birds (train on these only):")
    for bird in good_birds[:10]:
        name = bird['folder'].split('.', 1)[1] if '.' in bird['folder'] else bird['folder']
        print(f"      - {name}: {bird['valid_files']} valid files")
    
    if len(good_birds) < 10:
        print(f"\n   → Train on {len(good_birds)} birds instead of 10")
        print(f"   → Better to have fewer birds with good data")

print(f"\n📋 NEXT STEPS:")
if total_issues > total_files * 0.2:
    print("   1. Clean dataset (remove bad files)")
    print("   2. Re-run this checker to verify")
    print("   3. Use improved training script")
else:
    print("   1. Use the improved training script (below)")
    print("   2. Train on fewer birds if needed")
    print("   3. Use smaller batch size and more epochs")

print("\n" + "="*80)
print(f"✅ Quality check complete!")
print(f"💾 Run improved training script to fix low accuracy")
print("="*80)