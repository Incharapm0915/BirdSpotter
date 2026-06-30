#!/usr/bin/env python3
"""
installation_requirements.py
Install all required libraries for bird identification training
"""

import subprocess
import sys
import os

def install_requirements():
    """Install all required packages for bird identification training."""
    
    print("🚀 INSTALLING BIRD IDENTIFICATION TRAINING REQUIREMENTS")
    print("=" * 70)
    
    # List of required packages
    requirements = [
        "tensorflow>=2.13.0",
        "keras>=2.13.0", 
        "numpy>=1.21.0",
        "pandas>=1.3.0",
        "matplotlib>=3.4.0",
        "seaborn>=0.11.0",
        "scikit-learn>=1.0.0",
        "librosa>=0.9.0",
        "soundfile>=0.10.0",  # Required by librosa
        "opencv-python>=4.5.0",
        "pillow>=8.0.0",
        "tqdm>=4.62.0",
        "openpyxl>=3.0.0"  # For Excel files
    ]
    
    print("📦 Installing packages...")
    print("-" * 30)
    
    for package in requirements:
        try:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ {package} installed successfully")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error installing {package}: {e}")
        except Exception as e:
            print(f"❌ Unexpected error with {package}: {e}")
    
    print(f"\n🎉 Installation completed!")
    print(f"Testing imports...")
    
    # Test imports
    test_imports()

def test_imports():
    """Test that all required packages can be imported."""
    
    print("\n🧪 TESTING IMPORTS")
    print("-" * 30)
    
    test_packages = [
        ("tensorflow", "tf"),
        ("numpy", "np"),
        ("pandas", "pd"),
        ("matplotlib.pyplot", "plt"),
        ("seaborn", "sns"),
        ("sklearn", "sklearn"),
        ("librosa", "librosa"),
        ("cv2", "cv2"),
        ("PIL", "PIL")
    ]
    
    success_count = 0
    
    for package, alias in test_packages:
        try:
            exec(f"import {package} as {alias}")
            print(f"✅ {package} - OK")
            success_count += 1
        except ImportError as e:
            print(f"❌ {package} - FAILED: {e}")
        except Exception as e:
            print(f"❌ {package} - ERROR: {e}")
    
    print(f"\n📊 Import Test Results: {success_count}/{len(test_packages)} successful")
    
    if success_count == len(test_packages):
        print(f"🎉 All packages imported successfully!")
        print(f"🚀 Ready to start bird identification training!")
    else:
        print(f"⚠️ Some packages failed to import. Please check installation.")

def check_gpu():
    """Check if GPU is available for training."""
    
    print(f"\n🖥️ CHECKING GPU AVAILABILITY")
    print("-" * 30)
    
    try:
        import tensorflow as tf
        
        print(f"TensorFlow version: {tf.__version__}")
        
        # Check GPU availability
        gpus = tf.config.experimental.list_physical_devices('GPU')
        
        if gpus:
            print(f"✅ GPU(s) found: {len(gpus)}")
            for i, gpu in enumerate(gpus):
                print(f"   GPU {i}: {gpu}")
        else:
            print(f"⚠️ No GPU found. Training will use CPU (slower)")
            print(f"💡 Consider using Google Colab for free GPU access")
        
    except Exception as e:
        print(f"❌ Error checking GPU: {e}")

def main():
    """Main setup function."""
    
    choice = input("""
🚀 BIRD IDENTIFICATION SETUP

Choose an option:
1. Install all requirements (recommended first time)
2. Test imports only
3. Check GPU availability
4. Full setup (1+2+3)
5. Exit

Your choice (1-5): """).strip()
    
    if choice == '1':
        install_requirements()
    elif choice == '2':
        test_imports()
    elif choice == '3':
        check_gpu()
    elif choice == '4':
        install_requirements()
        check_gpu()
    elif choice == '5':
        print("👋 Goodbye!")
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()