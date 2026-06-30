"""
Quick Setup and Train Script
Checks dataset, creates split if needed, then trains models
"""

from pathlib import Path
import subprocess
import sys

DATASET_DIR = Path("D:/vinuu/Biids/bird_dataset")
TRAIN_DIR = DATASET_DIR / "train"
VALID_DIR = DATASET_DIR / "valid"

def check_directory_exists(path):
    """Check if directory exists and has files"""
    if not path.exists():
        return False, 0
    
    # Count files (any type)
    files = []
    for ext in ['.wav', '.mp3', '.jpg', '.png', '.jpeg']:
        files.extend(list(path.rglob(f"*{ext}")))
    
    return True, len(files)

def main():
    print("="*80)
    print("🔍 PRE-TRAINING SETUP CHECK")
    print("="*80)
    
    # Check dataset directory
    if not DATASET_DIR.exists():
        print(f"❌ Dataset directory not found: {DATASET_DIR}")
        print(f"\n💡 Please check the path and try again.")
        return
    
    print(f"✅ Dataset directory found: {DATASET_DIR}")
    
    # Check train directory
    train_exists, train_files = check_directory_exists(TRAIN_DIR)
    print(f"\n📂 Train directory:")
    if train_exists:
        print(f"   ✅ Exists with {train_files} files")
    else:
        print(f"   ❌ Not found")
    
    # Check valid directory
    valid_exists, valid_files = check_directory_exists(VALID_DIR)
    print(f"\n📂 Valid directory:")
    if valid_exists:
        print(f"   ✅ Exists with {valid_files} files")
    else:
        print(f"   ❌ Not found")
    
    # Decision logic
    print("\n" + "="*80)
    
    if not train_exists and not valid_exists:
        print("⚠️  NEITHER train/ NOR valid/ DIRECTORIES FOUND")
        print("\n💡 You need to organize your dataset first.")
        print("\nOptions:")
        print("1. Run: python diagnose_dataset.py")
        print("   (to see what structure you have)")
        print("\n2. Run: python split_dataset_improved.py")
        print("   (to create train/valid split from your data)")
        print("\n3. Then run: python train_indian_birds_complete.py")
        return
    
    elif train_exists and not valid_exists:
        print("⚠️  TRAIN DIRECTORY FOUND, BUT NO VALIDATION SPLIT")
        print(f"\n📊 Found {train_files} files in train/")
        print("\nYou need to create a validation split.")
        
        response = input("\n❓ Create validation split now? (y/n): ").strip().lower()
        
        if response == 'y':
            print("\n🔄 Running split_dataset_improved.py...")
            try:
                result = subprocess.run(
                    [sys.executable, "split_dataset_improved.py"],
                    check=True,
                    capture_output=True,
                    text=True
                )
                print(result.stdout)
                
                # Check if split was successful
                valid_exists, valid_files = check_directory_exists(VALID_DIR)
                if valid_exists and valid_files > 0:
                    print(f"\n✅ Validation split created with {valid_files} files!")
                    
                    response = input("\n❓ Start training now? (y/n): ").strip().lower()
                    if response == 'y':
                        print("\n🚀 Starting training...")
                        subprocess.run([sys.executable, "train_indian_birds_complete.py"], check=True)
                    else:
                        print("\n✅ Ready to train! Run: python train_indian_birds_complete.py")
                else:
                    print("\n❌ Split failed or no files in validation set")
                    print("Please check split_dataset_improved.py output")
                
            except subprocess.CalledProcessError as e:
                print(f"\n❌ Error running split script: {e}")
                print(e.stderr)
            except FileNotFoundError:
                print("\n❌ split_dataset_improved.py not found in current directory")
        else:
            print("\n💡 Create the split manually, then run:")
            print("   python train_indian_birds_complete.py")
    
    elif valid_exists and valid_files > 0:
        print("✅ READY TO TRAIN!")
        print(f"\n📊 Dataset summary:")
        print(f"   Train: {train_files} files")
        print(f"   Valid: {valid_files} files")
        
        response = input("\n❓ Start training now? (y/n): ").strip().lower()
        
        if response == 'y':
            print("\n🚀 Starting training...")
            try:
                subprocess.run([sys.executable, "train_indian_birds_complete.py"], check=True)
            except subprocess.CalledProcessError as e:
                print(f"\n❌ Training failed: {e}")
        else:
            print("\n✅ Ready when you are! Run: python train_indian_birds_complete.py")
    
    else:
        print("⚠️  VALIDATION DIRECTORY EXISTS BUT IS EMPTY")
        print("\n💡 Run: python split_dataset_improved.py")
        print("   (to populate the validation directory)")

if __name__ == "__main__":
    main()