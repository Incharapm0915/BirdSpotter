"""
Identify and Remove Corrupted Audio Files
Fixes the MP3 decoding errors preventing training
"""

import os
import librosa
from pathlib import Path
from tqdm import tqdm

DATA_DIR = r"D:\vinuu\Biids\bird_dataset\valid"
BACKUP_DIR = r"D:\vinuu\Biids\bird_dataset\corrupted_backup"

def test_audio_file(file_path):
    """Test if an audio file can be loaded successfully"""
    try:
        # Try to load first 1 second
        audio, sr = librosa.load(file_path, sr=22050, duration=1, mono=True)
        
        # Check if we got any audio data
        if len(audio) < 100:
            return False, "Too short"
        
        return True, "OK"
    except Exception as e:
        return False, str(e)

def main():
    print("=" * 80)
    print("🔍 Audio File Corruption Detector")
    print("=" * 80)
    
    os.makedirs(BACKUP_DIR, exist_ok=True)
    
    corrupted_files = []
    valid_files = []
    species_stats = {}
    
    # Scan all species directories
    species_dirs = sorted([d for d in os.listdir(DATA_DIR) 
                          if os.path.isdir(os.path.join(DATA_DIR, d))])
    
    print(f"\n📂 Scanning {len(species_dirs)} species directories...")
    
    for species in species_dirs:
        sounds_dir = os.path.join(DATA_DIR, species, "sounds")
        
        if not os.path.exists(sounds_dir):
            print(f"⚠️  No sounds folder: {species}")
            continue
        
        # Get all audio files
        audio_files = []
        for ext in ['.mp3', '.wav', '.ogg', '.flac', '.m4a']:
            audio_files.extend(Path(sounds_dir).rglob(f'*{ext}'))
        
        if not audio_files:
            continue
        
        species_corrupted = 0
        species_valid = 0
        
        print(f"\n🔍 Checking {species}...")
        
        for audio_file in tqdm(audio_files, desc=f"  Testing", leave=False):
            is_valid, reason = test_audio_file(str(audio_file))
            
            if is_valid:
                valid_files.append(str(audio_file))
                species_valid += 1
            else:
                corrupted_files.append((str(audio_file), reason))
                species_corrupted += 1
        
        species_stats[species] = {
            'valid': species_valid,
            'corrupted': species_corrupted,
            'total': len(audio_files)
        }
        
        print(f"   ✅ Valid: {species_valid}, ❌ Corrupted: {species_corrupted}")
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 CORRUPTION REPORT")
    print("=" * 80)
    
    total_valid = len(valid_files)
    total_corrupted = len(corrupted_files)
    total_files = total_valid + total_corrupted
    
    print(f"\nTotal Files: {total_files}")
    print(f"✅ Valid: {total_valid} ({total_valid/total_files*100:.1f}%)")
    print(f"❌ Corrupted: {total_corrupted} ({total_corrupted/total_files*100:.1f}%)")
    
    # Species breakdown
    print(f"\n📋 Species Breakdown:")
    print(f"{'Species':<35} {'Valid':<10} {'Corrupted':<12} {'Total':<10}")
    print("-" * 70)
    
    for species, stats in sorted(species_stats.items()):
        print(f"{species:<35} {stats['valid']:<10} {stats['corrupted']:<12} {stats['total']:<10}")
    
    # Low sample warning
    print(f"\n⚠️  Species with <10 VALID samples:")
    low_samples = [(s, st['valid']) for s, st in species_stats.items() if st['valid'] < 10]
    for species, count in sorted(low_samples, key=lambda x: x[1]):
        print(f"   - {species}: {count} samples")
    
    if corrupted_files:
        print(f"\n💾 Action Options:")
        print(f"   1. DELETE corrupted files (recommended)")
        print(f"   2. MOVE to backup folder: {BACKUP_DIR}")
        print(f"   3. DO NOTHING (keep corrupted files)")
        
        choice = input(f"\n❓ Choose option (1/2/3): ").strip()
        
        if choice == '1':
            print(f"\n🗑️  Deleting {len(corrupted_files)} corrupted files...")
            for file_path, reason in corrupted_files:
                try:
                    os.remove(file_path)
                except Exception as e:
                    print(f"   ⚠️  Failed to delete {file_path}: {e}")
            print("✅ Deletion complete!")
        
        elif choice == '2':
            print(f"\n📦 Moving {len(corrupted_files)} files to backup...")
            for file_path, reason in corrupted_files:
                try:
                    # Preserve directory structure
                    rel_path = os.path.relpath(file_path, DATA_DIR)
                    backup_path = os.path.join(BACKUP_DIR, rel_path)
                    os.makedirs(os.path.dirname(backup_path), exist_ok=True)
                    
                    os.rename(file_path, backup_path)
                except Exception as e:
                    print(f"   ⚠️  Failed to move {file_path}: {e}")
            print("✅ Move complete!")
        
        else:
            print("ℹ️  No action taken. Corrupted files remain.")
    
    # Save corruption report
    report_path = "corruption_report.txt"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write("AUDIO FILE CORRUPTION REPORT\n")
        f.write("=" * 80 + "\n\n")
        f.write(f"Total Valid: {total_valid}\n")
        f.write(f"Total Corrupted: {total_corrupted}\n\n")
        f.write("Corrupted Files:\n")
        f.write("-" * 80 + "\n")
        for file_path, reason in corrupted_files:
            f.write(f"{file_path}\n  Reason: {reason}\n\n")
    
    print(f"\n📄 Detailed report saved: {report_path}")
    print("\n" + "=" * 80)
    print("✅ Cleanup Complete!")
    print("=" * 80)

if __name__ == "__main__":
    main()
