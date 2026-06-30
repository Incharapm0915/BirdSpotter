"""
Diagnostic Script - Check Dataset Structure
"""

import os
from pathlib import Path
from collections import defaultdict

DATASET_DIR = Path("D:/vinuu/Biids/bird_dataset")

def scan_directory(directory):
    """Scan directory and report structure"""
    print(f"\n{'='*80}")
    print(f"📂 Scanning: {directory}")
    print(f"{'='*80}")
    
    if not directory.exists():
        print(f"❌ Directory does not exist!")
        return
    
    # Count files by extension
    file_counts = defaultdict(int)
    species_counts = defaultdict(lambda: defaultdict(int))
    
    # Walk through all subdirectories
    for root, dirs, files in os.walk(directory):
        for file in files:
            ext = Path(file).suffix.lower()
            file_counts[ext] += 1
            
            # Get species name (parent directory)
            rel_path = Path(root).relative_to(directory)
            parts = rel_path.parts
            
            if parts:
                species = parts[0] if parts[0] != 'augmented' else parts[1] if len(parts) > 1 else 'unknown'
                species_counts[species][ext] += 1
    
    # Print summary
    print(f"\n📊 Total Files by Extension:")
    for ext, count in sorted(file_counts.items()):
        print(f"   {ext:10s} : {count:5d} files")
    
    print(f"\n📊 Files by Species:")
    for species in sorted(species_counts.keys()):
        total = sum(species_counts[species].values())
        details = ", ".join([f"{ext}: {count}" for ext, count in species_counts[species].items()])
        print(f"   {species:35s} : {total:4d} files ({details})")
    
    print(f"\n📁 Directory Structure:")
    # Show first 3 levels
    for root, dirs, files in os.walk(directory):
        level = root.replace(str(directory), '').count(os.sep)
        if level < 3:
            indent = ' ' * 2 * level
            print(f'{indent}{os.path.basename(root)}/')
            if level < 2:
                subindent = ' ' * 2 * (level + 1)
                for file in files[:3]:  # Show first 3 files
                    print(f'{subindent}{file}')
                if len(files) > 3:
                    print(f'{subindent}... and {len(files)-3} more files')

def main():
    print("\n" + "="*80)
    print("🔍 DATASET STRUCTURE DIAGNOSTIC")
    print("="*80)
    
    # Check main dataset directory
    scan_directory(DATASET_DIR)
    
    # Check subdirectories
    for subdir in ['train', 'valid', 'test', 'augmented']:
        path = DATASET_DIR / subdir
        if path.exists():
            scan_directory(path)
    
    print("\n" + "="*80)
    print("✅ DIAGNOSTIC COMPLETE")
    print("="*80)
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    
    train_dir = DATASET_DIR / "train"
    valid_dir = DATASET_DIR / "valid"
    
    if train_dir.exists():
        # Count files in train
        train_files = list(train_dir.rglob("*.wav")) + list(train_dir.rglob("*.mp3"))
        train_files += list(train_dir.rglob("*.jpg")) + list(train_dir.rglob("*.png"))
        
        if train_files:
            print(f"\n✅ Found {len(train_files)} files in train directory")
            print(f"   → Can split to create validation set")
            print(f"\n   Run: python split_and_analyze.py")
        else:
            print(f"\n⚠️  Train directory exists but is empty")
    else:
        print(f"\n⚠️  No train directory found")
    
    if valid_dir.exists():
        valid_files = list(valid_dir.rglob("*.wav")) + list(valid_dir.rglob("*.mp3"))
        valid_files += list(valid_dir.rglob("*.jpg")) + list(valid_dir.rglob("*.png"))
        
        if valid_files:
            print(f"\n✅ Found {len(valid_files)} files in valid directory")
            print(f"   → Ready for confusion matrix analysis")
            print(f"\n   Run: python analyze_indian_birds_confusion_matrix.py")
        else:
            print(f"\n⚠️  Valid directory exists but is empty")
            print(f"   → Need to split data from train")
    else:
        print(f"\n⚠️  No valid directory found")
        print(f"   → Need to create validation split")

if __name__ == "__main__":
    main()