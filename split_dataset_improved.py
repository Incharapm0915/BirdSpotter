"""
Improved Dataset Splitter for Indian Birds
Handles both image and audio files, creates validation split
"""

import os
import shutil
from pathlib import Path
from collections import defaultdict
import random
import json

# Configuration
DATASET_DIR = Path("D:/vinuu/Biids/bird_dataset")
TRAIN_DIR = DATASET_DIR / "train"
VALID_DIR = DATASET_DIR / "valid"
TEST_SPLIT = 0.2  # 20% for validation
RANDOM_SEED = 42

# Supported file extensions
AUDIO_EXTENSIONS = {'.wav', '.mp3', '.m4a', '.flac', '.ogg'}
IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp'}
ALL_EXTENSIONS = AUDIO_EXTENSIONS | IMAGE_EXTENSIONS

def find_all_files(directory, extensions=None):
    """Find all files with specified extensions in directory tree"""
    if extensions is None:
        extensions = ALL_EXTENSIONS
    
    files = []
    if not directory.exists():
        return files
    
    for ext in extensions:
        files.extend(directory.rglob(f"*{ext}"))
    
    return files

def get_species_from_path(file_path, base_dir):
    """Extract species name from file path"""
    rel_path = file_path.relative_to(base_dir)
    parts = rel_path.parts
    
    # Handle different directory structures:
    # 1. train/Species-Name/file.ext
    # 2. train/Species-Name/augmented/file.ext
    # 3. train/augmented/Species-Name/file.ext
    
    if len(parts) >= 2:
        if parts[0] == 'augmented':
            return parts[1] if len(parts) > 1 else None
        else:
            return parts[0]
    
    return None

def organize_files_by_species(directory):
    """Organize all files by species"""
    print(f"\n📂 Scanning: {directory}")
    
    if not directory.exists():
        print(f"   ❌ Directory does not exist!")
        return {}
    
    all_files = find_all_files(directory)
    print(f"   ✅ Found {len(all_files)} total files")
    
    # Group by species
    species_files = defaultdict(list)
    
    for file_path in all_files:
        species = get_species_from_path(file_path, directory)
        if species:
            species_files[species].append(file_path)
    
    # Print summary
    print(f"\n   📊 Files by Species:")
    for species in sorted(species_files.keys()):
        count = len(species_files[species])
        audio = sum(1 for f in species_files[species] if f.suffix.lower() in AUDIO_EXTENSIONS)
        image = sum(1 for f in species_files[species] if f.suffix.lower() in IMAGE_EXTENSIONS)
        print(f"      {species:35s} : {count:4d} files (audio: {audio}, images: {image})")
    
    return species_files

def split_files(files, test_ratio=0.2, random_seed=42):
    """Split files into train and validation sets"""
    random.seed(random_seed)
    shuffled = list(files)
    random.shuffle(shuffled)
    
    split_idx = int(len(shuffled) * (1 - test_ratio))
    train_files = shuffled[:split_idx]
    valid_files = shuffled[split_idx:]
    
    return train_files, valid_files

def copy_files_to_directory(files, base_dir, species_name):
    """Copy files to target directory maintaining structure"""
    target_species_dir = base_dir / species_name
    target_species_dir.mkdir(parents=True, exist_ok=True)
    
    copied = 0
    for file_path in files:
        target_path = target_species_dir / file_path.name
        
        # If file already exists, skip
        if target_path.exists():
            continue
        
        try:
            shutil.copy2(file_path, target_path)
            copied += 1
        except Exception as e:
            print(f"      ⚠️  Error copying {file_path.name}: {e}")
    
    return copied

def main():
    print("="*80)
    print("🔄 INDIAN BIRD DATASET - TRAIN/VALID SPLIT")
    print("="*80)
    
    # Check if train directory exists
    if not TRAIN_DIR.exists():
        print(f"\n❌ Train directory not found: {TRAIN_DIR}")
        print(f"\n💡 Looking for data in main dataset directory...")
        
        # Try to find data in main directory
        main_files = find_all_files(DATASET_DIR)
        if not main_files:
            print(f"❌ No data files found in {DATASET_DIR}")
            return
        
        print(f"✅ Found {len(main_files)} files in main directory")
        print(f"\n📝 Organizing files...")
        
        # Organize by species
        species_files = organize_files_by_species(DATASET_DIR)
        
        if not species_files:
            print("❌ Could not organize files by species")
            return
        
        # Create train and valid directories
        print(f"\n📁 Creating train and valid directories...")
        TRAIN_DIR.mkdir(parents=True, exist_ok=True)
        VALID_DIR.mkdir(parents=True, exist_ok=True)
        
        # Split and copy for each species
        print(f"\n🔄 Splitting data ({int((1-TEST_SPLIT)*100)}% train, {int(TEST_SPLIT*100)}% valid)...")
        
        split_summary = {}
        
        for species, files in sorted(species_files.items()):
            print(f"\n   Processing: {species}")
            print(f"      Total files: {len(files)}")
            
            # Split files
            train_files, valid_files = split_files(files, TEST_SPLIT, RANDOM_SEED)
            
            print(f"      Train: {len(train_files)}, Valid: {len(valid_files)}")
            
            # Copy to train directory
            print(f"      Copying to train/...")
            train_copied = copy_files_to_directory(train_files, TRAIN_DIR, species)
            
            # Copy to valid directory
            print(f"      Copying to valid/...")
            valid_copied = copy_files_to_directory(valid_files, VALID_DIR, species)
            
            split_summary[species] = {
                'total': len(files),
                'train': len(train_files),
                'valid': len(valid_files),
                'train_copied': train_copied,
                'valid_copied': valid_copied
            }
            
            print(f"      ✅ Copied: {train_copied} to train, {valid_copied} to valid")
        
        # Save summary
        summary_path = DATASET_DIR / "split_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(split_summary, f, indent=2)
        
        print(f"\n✅ Split summary saved to: {summary_path}")
        
    else:
        # Train directory exists - split from train to valid
        print(f"\n✅ Train directory found: {TRAIN_DIR}")
        
        # Organize files by species
        species_files = organize_files_by_species(TRAIN_DIR)
        
        if not species_files:
            print("❌ No files found in train directory")
            return
        
        # Create valid directory
        VALID_DIR.mkdir(parents=True, exist_ok=True)
        
        # Split and copy for each species
        print(f"\n🔄 Splitting data ({int((1-TEST_SPLIT)*100)}% train, {int(TEST_SPLIT*100)}% valid)...")
        
        split_summary = {}
        
        for species, files in sorted(species_files.items()):
            print(f"\n   Processing: {species}")
            print(f"      Total files in train: {len(files)}")
            
            # Split files
            _, valid_files = split_files(files, TEST_SPLIT, RANDOM_SEED)
            
            print(f"      Moving {len(valid_files)} files to valid/")
            
            # Copy to valid directory (keep in train as well)
            valid_copied = copy_files_to_directory(valid_files, VALID_DIR, species)
            
            split_summary[species] = {
                'total_in_train': len(files),
                'copied_to_valid': valid_copied
            }
            
            print(f"      ✅ Copied: {valid_copied} files to valid/")
        
        # Save summary
        summary_path = DATASET_DIR / "split_summary.json"
        with open(summary_path, 'w') as f:
            json.dump(split_summary, f, indent=2)
        
        print(f"\n✅ Split summary saved to: {summary_path}")
    
    # Final summary
    print("\n" + "="*80)
    print("✅ SPLIT COMPLETE!")
    print("="*80)
    
    train_files = find_all_files(TRAIN_DIR)
    valid_files = find_all_files(VALID_DIR)
    
    print(f"\n📊 Final Dataset Statistics:")
    print(f"   Train: {len(train_files)} files in {TRAIN_DIR}")
    print(f"   Valid: {len(valid_files)} files in {VALID_DIR}")
    
    if valid_files:
        print(f"\n✅ Ready for confusion matrix analysis!")
        print(f"   Run: python analyze_indian_birds_confusion_matrix.py")
    else:
        print(f"\n⚠️  No files in validation set. Please check the split process.")

if __name__ == "__main__":
    main()
    