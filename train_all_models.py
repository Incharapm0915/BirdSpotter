"""
Master Training Script - Train Both Image and Audio Models
"""

import os
import sys
import subprocess
import time

print("="*60)
print("🦅 BIRD IDENTIFIER PRO - MODEL TRAINING")
print("="*60)
print()

# Check dataset
DATASET_PATH = r'D:\vinuu\Biids\bird_dataset'
OUTPUT_PATH = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'

if not os.path.exists(DATASET_PATH):
    print(f"❌ Dataset not found at: {DATASET_PATH}")
    sys.exit(1)

# Count bird folders
bird_folders = [f for f in os.listdir(DATASET_PATH) 
                if os.path.isdir(os.path.join(DATASET_PATH, f))]
print(f"✅ Found {len(bird_folders)} bird species in dataset")

# Check images and sounds
total_images = 0
total_sounds = 0

for folder in bird_folders:
    images_path = os.path.join(DATASET_PATH, folder, 'images')
    sounds_path = os.path.join(DATASET_PATH, folder, 'sounds')
    
    if os.path.exists(images_path):
        total_images += len([f for f in os.listdir(images_path) 
                           if f.lower().endswith(('.jpg', '.jpeg', '.png'))])
    
    if os.path.exists(sounds_path):
        total_sounds += len([f for f in os.listdir(sounds_path) 
                           if f.lower().endswith(('.wav', '.mp3', '.ogg', '.flac'))])

print(f"✅ Total images: {total_images}")
print(f"✅ Total audio files: {total_sounds}")
print()

# Menu
print("What would you like to train?")
print("1. Image Classifier only")
print("2. Audio Classifier only")
print("3. Both (Recommended)")
print()

choice = input("Enter choice (1/2/3): ").strip()

start_time = time.time()

if choice in ['1', '3']:
    print("\n" + "="*60)
    print("📸 TRAINING IMAGE CLASSIFIER")
    print("="*60)
    print()
    
    result = subprocess.run([sys.executable, 'train_image_classifier.py'])
    
    if result.returncode != 0:
        print("\n❌ Image training failed!")
        sys.exit(1)
    
    print("\n✅ Image classifier training complete!")

if choice in ['2', '3']:
    print("\n" + "="*60)
    print("🎵 TRAINING AUDIO CLASSIFIER")
    print("="*60)
    print()
    
    result = subprocess.run([sys.executable, 'train_audio_classifier.py'])
    
    if result.returncode != 0:
        print("\n❌ Audio training failed!")
        sys.exit(1)
    
    print("\n✅ Audio classifier training complete!")

end_time = time.time()
duration = end_time - start_time

print("\n" + "="*60)
print("🎉 ALL TRAINING COMPLETE!")
print("="*60)
print(f"⏱️ Total time: {duration/60:.1f} minutes")
print(f"📁 Models saved to: {OUTPUT_PATH}")
print()
print("📦 Generated files:")
print("   ✅ bird_classifier_200_quantized.tflite")
print("   ✅ bird_audio_model_200_quantized.tflite")
print("   ✅ labels.json")
print()
print("🚀 Next steps:")
print("   1. Copy models to your Flutter app's assets/models/ folder")
print("   2. Run: flutter clean")
print("   3. Run: flutter pub get")
print("   4. Run: flutter run")
print()
print("📱 Your app will now identify birds accurately!")