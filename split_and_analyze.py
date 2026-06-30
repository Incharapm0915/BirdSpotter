"""
Split Dataset into Train/Test and Run Confusion Matrix Analysis
"""

import os
import shutil
from pathlib import Path
import random
import json

# Configuration
DATASET_DIR = Path("D:/vinuu/Biids/bird_dataset")
TRAIN_DIR = DATASET_DIR / "train"
VALID_DIR = DATASET_DIR / "valid"
TEST_SPLIT = 0.2  # 20% for testing

# Indian bird species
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

def split_dataset():
    """Split train data into train/valid"""
    print("\n" + "="*80)
    print("📂 SPLITTING DATASET INTO TRAIN/VALID")
    print("="*80)
    
    if not TRAIN_DIR.exists():
        print(f"❌ Train directory not found: {TRAIN_DIR}")
        return False
    
    # Create valid directory if it doesn't exist
    VALID_DIR.mkdir(exist_ok=True)
    
    total_moved = 0
    split_summary = {}
    
    for species in INDIAN_BIRDS:
        species_train_dir = TRAIN_DIR / species
        species_valid_dir = VALID_DIR / species
        
        if not species_train_dir.exists():
            print(f"⚠️  Skipping {species} (not found in train)")
            continue
        
        # Create valid species directory
        species_valid_dir.mkdir(exist_ok=True)
        
        # Get all audio/image files
        all_files = []
        for ext in ['*.wav', '*.mp3', '*.jpg', '*.png', '*.jpeg']:
            all_files.extend(list(species_train_dir.glob(ext)))
        
        # Also check augmented subdirectory
        aug_dir = species_train_dir / "augmented"
        if aug_dir.exists():
            for ext in ['*.wav', '*.mp3']:
                all_files.extend(list(aug_dir.glob(ext)))
        
        if not all_files:
            print(f"⚠️  No files found for {species}")
            continue
        
        # Shuffle files
        random.shuffle(all_files)
        
        # Calculate split
        num_valid = max(1, int(len(all_files) * TEST_SPLIT))
        valid_files = all_files[:num_valid]
        
        # Move files to valid
        moved_count = 0
        for file_path in valid_files:
            dest_path = species_valid_dir / file_path.name
            
            # Don't move if already exists
            if dest_path.exists():
                continue
            
            try:
                shutil.copy2(file_path, dest_path)
                moved_count += 1
            except Exception as e:
                print(f"   Error copying {file_path.name}: {e}")
        
        total_moved += moved_count
        split_summary[species] = {
            'total': len(all_files),
            'train': len(all_files) - moved_count,
            'valid': moved_count
        }
        
        print(f"✅ {species:30s} | Total: {len(all_files):4d} | Train: {len(all_files)-moved_count:4d} | Valid: {moved_count:4d}")
    
    print("\n" + "="*80)
    print(f"✅ Split complete! Copied {total_moved} files to validation set")
    print("="*80)
    
    # Save split summary
    summary_path = DATASET_DIR / "split_summary.json"
    with open(summary_path, 'w') as f:
        json.dump(split_summary, f, indent=2)
    print(f"📄 Split summary saved to: {summary_path}")
    
    return True

def check_valid_directory():
    """Check if valid directory has files"""
    print("\n" + "="*80)
    print("🔍 CHECKING VALIDATION DIRECTORY")
    print("="*80)
    
    if not VALID_DIR.exists():
        print(f"❌ Valid directory doesn't exist: {VALID_DIR}")
        return False
    
    total_files = 0
    species_with_files = 0
    
    for species in INDIAN_BIRDS:
        species_dir = VALID_DIR / species
        if species_dir.exists():
            files = list(species_dir.glob("*.wav")) + list(species_dir.glob("*.mp3"))
            files += list(species_dir.glob("*.jpg")) + list(species_dir.glob("*.png"))
            
            if files:
                print(f"✅ {species:30s} : {len(files):3d} files")
                total_files += len(files)
                species_with_files += 1
            else:
                print(f"⚠️  {species:30s} : No files")
    
    print("\n" + "="*80)
    print(f"📊 Summary: {species_with_files}/{len(INDIAN_BIRDS)} species with validation data")
    print(f"📊 Total validation files: {total_files}")
    print("="*80)
    
    return total_files > 0

def main():
    print("\n" + "="*80)
    print("🎯 DATASET SPLIT & CONFUSION MATRIX ANALYSIS")
    print("="*80)
    
    # Check if valid directory already has files
    if VALID_DIR.exists():
        print("\n📂 Valid directory already exists. Checking contents...")
        has_files = check_valid_directory()
        
        if has_files:
            print("\n✅ Validation data already exists!")
            response = input("\nDo you want to re-split? (y/n): ").lower()
            if response != 'y':
                print("\n✅ Using existing split. Proceeding to analysis...")
            else:
                # Clear existing valid directory
                print("\n🗑️  Clearing existing validation directory...")
                shutil.rmtree(VALID_DIR)
                VALID_DIR.mkdir()
                split_dataset()
        else:
            print("\n⚠️  Valid directory is empty. Creating split...")
            split_dataset()
    else:
        print("\n📂 Creating validation split...")
        split_dataset()
    
    # Final check
    print("\n" + "="*80)
    print("🔍 FINAL VALIDATION CHECK")
    print("="*80)
    
    if check_valid_directory():
        print("\n✅ Dataset is ready for confusion matrix analysis!")
        print("\n" + "="*80)
        print("📊 Next step: Run confusion matrix analysis")
        print("="*80)
        print("\nRun this command:")
        print("  python analyze_indian_birds_confusion_matrix.py")
        print("\nOr press Enter to run it now...")
        input()
        
        # Run analysis
        print("\n" + "="*80)
        print("🚀 RUNNING CONFUSION MATRIX ANALYSIS")
        print("="*80)
        
        import subprocess
        subprocess.run(["python", "analyze_indian_birds_confusion_matrix.py"])
    else:
        print("\n❌ No validation data available. Cannot run analysis.")
        print("\nPlease check:")
        print("1. Train directory exists and has audio/image files")
        print("2. Species folders match the expected names")

if __name__ == "__main__":
    random.seed(42)  # For reproducibility
    main()