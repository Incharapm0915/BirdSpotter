#!/usr/bin/env python3
"""
dataset_preprocessor.py
Prepare images and audio files for training
"""

import os
import numpy as np
import pandas as pd
import json
import librosa
import cv2
from PIL import Image
import matplotlib.pyplot as plt
from tqdm import tqdm
import shutil

# Configuration
DATASET_PATH = r"E:\vinuu\Biids\bird_dataset"
IMG_SIZE = (224, 224)
AUDIO_DURATION = 15  # seconds
SAMPLE_RATE = 22050

class DatasetPreprocessor:
    """Preprocess the bird dataset for training."""
    
    def __init__(self, dataset_path):
        self.dataset_path = dataset_path
        self.preprocessing_stats = {
            'total_species': 0,
            'species_with_images': 0,
            'species_with_audio': 0,
            'total_images_processed': 0,
            'total_audio_processed': 0,
            'image_errors': 0,
            'audio_errors': 0
        }
    
    def analyze_dataset(self):
        """Analyze the current dataset."""
        print("🔍 ANALYZING DATASET")
        print("=" * 50)
        
        if not os.path.exists(self.dataset_path):
            print(f"❌ Dataset path not found: {self.dataset_path}")
            return None
        
        species_info = []
        
        for item in sorted(os.listdir(self.dataset_path)):
            item_path = os.path.join(self.dataset_path, item)
            
            if os.path.isdir(item_path) and '.' in item:
                # Get species info
                parts = item.split('.', 1)
                species_number = parts[0]
                species_name = parts[1]
                
                # Check folders
                images_path = os.path.join(item_path, 'images')
                sounds_path = os.path.join(item_path, 'sounds')
                json_path = os.path.join(item_path, f"{item}_info.json")
                
                # Count files
                image_files = []
                audio_files = []
                
                if os.path.exists(images_path):
                    image_files = [f for f in os.listdir(images_path) 
                                 if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp'))]
                
                if os.path.exists(sounds_path):
                    audio_files = [f for f in os.listdir(sounds_path) 
                                 if f.lower().endswith(('.mp3', '.wav', '.m4a', '.flac', '.ogg'))]
                
                species_info.append({
                    'species_number': species_number,
                    'folder_name': item,
                    'species_name': species_name,
                    'images_path': images_path,
                    'sounds_path': sounds_path,
                    'json_path': json_path,
                    'image_files': image_files,
                    'audio_files': audio_files,
                    'image_count': len(image_files),
                    'audio_count': len(audio_files),
                    'has_json': os.path.exists(json_path)
                })
        
        # Update stats
        self.preprocessing_stats['total_species'] = len(species_info)
        self.preprocessing_stats['species_with_images'] = sum(1 for s in species_info if s['image_count'] > 0)
        self.preprocessing_stats['species_with_audio'] = sum(1 for s in species_info if s['audio_count'] > 0)
        
        # Print analysis
        print(f"📊 Dataset Analysis:")
        print(f"   Total species: {len(species_info)}")
        print(f"   Species with images: {self.preprocessing_stats['species_with_images']}")
        print(f"   Species with audio: {self.preprocessing_stats['species_with_audio']}")
        print(f"   Total images: {sum(s['image_count'] for s in species_info)}")
        print(f"   Total audio files: {sum(s['audio_count'] for s in species_info)}")
        
        return species_info
    
    def preprocess_images(self, species_info, resize=True, normalize=True):
        """Preprocess all images in the dataset."""
        print(f"\n🖼️ PREPROCESSING IMAGES")
        print("=" * 40)
        
        if not resize and not normalize:
            print("ℹ️ No image preprocessing requested")
            return
        
        processed_count = 0
        error_count = 0
        
        for species in tqdm(species_info, desc="Processing species"):
            if species['image_count'] > 0:
                images_path = species['images_path']
                
                for image_file in species['image_files']:
                    image_path = os.path.join(images_path, image_file)
                    
                    try:
                        # Load image
                        image = cv2.imread(image_path)
                        if image is None:
                            # Try with PIL if cv2 fails
                            pil_image = Image.open(image_path)
                            image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
                        
                        # Resize image
                        if resize:
                            image = cv2.resize(image, IMG_SIZE)
                        
                        # Save processed image
                        cv2.imwrite(image_path, image)
                        processed_count += 1
                        
                    except Exception as e:
                        error_count += 1
                        print(f"❌ Error processing {image_path}: {e}")
        
        self.preprocessing_stats['total_images_processed'] = processed_count
        self.preprocessing_stats['image_errors'] = error_count
        
        print(f"✅ Images processed: {processed_count}")
        print(f"❌ Image errors: {error_count}")
    
    def preprocess_audio(self, species_info, duration=AUDIO_DURATION, sample_rate=SAMPLE_RATE):
        """Preprocess all audio files in the dataset."""
        print(f"\n🎵 PREPROCESSING AUDIO")
        print("=" * 40)
        
        processed_count = 0
        error_count = 0
        
        for species in tqdm(species_info, desc="Processing species"):
            if species['audio_count'] > 0:
                sounds_path = species['sounds_path']
                
                for audio_file in species['audio_files']:
                    audio_path = os.path.join(sounds_path, audio_file)
                    
                    try:
                        # Load audio
                        y, sr = librosa.load(audio_path, sr=sample_rate, duration=duration)
                        
                        # Pad or trim to exact duration
                        target_length = duration * sample_rate
                        if len(y) < target_length:
                            # Pad with zeros
                            y = np.pad(y, (0, target_length - len(y)), 'constant')
                        else:
                            # Trim to target length
                            y = y[:target_length]
                        
                        # Save processed audio (create new file)
                        base_name = os.path.splitext(audio_file)[0]
                        output_path = os.path.join(sounds_path, f"{base_name}_processed.wav")
                        
                        # Use soundfile instead of librosa.output.write_wav (deprecated)
                        import soundfile as sf
                        sf.write(output_path, y, sample_rate)
                        
                        processed_count += 1
                        
                    except Exception as e:
                        error_count += 1
                        print(f"❌ Error processing {audio_path}: {e}")
        
        self.preprocessing_stats['total_audio_processed'] = processed_count
        self.preprocessing_stats['audio_errors'] = error_count
        
        print(f"✅ Audio files processed: {processed_count}")
        print(f"❌ Audio errors: {error_count}")
    
    def create_data_splits(self, species_info, train_ratio=0.8, val_ratio=0.2):
        """Create train/validation splits for the data."""
        print(f"\n📊 CREATING DATA SPLITS")
        print("=" * 30)
        
        # Create splits directory
        splits_dir = os.path.join(os.path.dirname(self.dataset_path), 'data_splits')
        os.makedirs(splits_dir, exist_ok=True)
        
        # Split species (not individual files)
        np.random.seed(42)
        species_with_data = [s for s in species_info if s['image_count'] > 0 or s['audio_count'] > 0]
        
        n_train = int(len(species_with_data) * train_ratio)
        shuffled_species = np.random.permutation(species_with_data)
        
        train_species = shuffled_species[:n_train]
        val_species = shuffled_species[n_train:]
        
        # Save splits
        train_split = {
            'species': [s['folder_name'] for s in train_species],
            'count': len(train_species)
        }
        
        val_split = {
            'species': [s['folder_name'] for s in val_species],
            'count': len(val_species)
        }
        
        with open(os.path.join(splits_dir, 'train_split.json'), 'w') as f:
            json.dump(train_split, f, indent=2)
        
        with open(os.path.join(splits_dir, 'val_split.json'), 'w') as f:
            json.dump(val_split, f, indent=2)
        
        print(f"✅ Train species: {len(train_species)}")
        print(f"✅ Validation species: {len(val_species)}")
        print(f"✅ Splits saved to {splits_dir}")
    
    def visualize_sample_data(self, species_info, n_samples=5):
        """Visualize sample images and audio spectrograms."""
        print(f"\n🎨 VISUALIZING SAMPLE DATA")
        print("=" * 40)
        
        # Find species with both images and audio
        species_with_both = [s for s in species_info if s['image_count'] > 0 and s['audio_count'] > 0]
        
        if len(species_with_both) == 0:
            print("⚠️ No species found with both images and audio")
            return
        
        # Sample random species
        sample_species = np.random.choice(species_with_both, min(n_samples, len(species_with_both)), replace=False)
        
        fig, axes = plt.subplots(n_samples, 2, figsize=(12, 3*n_samples))
        if n_samples == 1:
            axes = axes.reshape(1, -1)
        
        for i, species in enumerate(sample_species):
            # Load and display image
            if species['image_files']:
                img_path = os.path.join(species['images_path'], species['image_files'][0])
                try:
                    image = cv2.imread(img_path)
                    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
                    axes[i, 0].imshow(image)
                    axes[i, 0].set_title(f"{species['species_number']}: {species['species_name']}")
                    axes[i, 0].axis('off')
                except:
                    axes[i, 0].text(0.5, 0.5, 'Image Load Error', ha='center', va='center')
            
            # Load and display audio spectrogram
            if species['audio_files']:
                audio_path = os.path.join(species['sounds_path'], species['audio_files'][0])
                try:
                    y, sr = librosa.load(audio_path, duration=3)  # Load 3 seconds for visualization
                    S = librosa.feature.melspectrogram(y=y, sr=sr)
                    S_db = librosa.power_to_db(S, ref=np.max)
                    
                    axes[i, 1].imshow(S_db, origin='lower', aspect='auto')
                    axes[i, 1].set_title(f"Audio Spectrogram")
                    axes[i, 1].set_xlabel('Time')
                    axes[i, 1].set_ylabel('Mel Frequency')
                except:
                    axes[i, 1].text(0.5, 0.5, 'Audio Load Error', ha='center', va='center')
        
        plt.tight_layout()
        plt.savefig('sample_data_visualization.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✅ Sample visualization saved to sample_data_visualization.png")
    
    def generate_preprocessing_report(self):
        """Generate a report of preprocessing results."""
        print(f"\n📋 PREPROCESSING REPORT")
        print("=" * 40)
        
        report = {
            'preprocessing_date': pd.Timestamp.now().isoformat(),
            'dataset_path': self.dataset_path,
            'statistics': self.preprocessing_stats,
            'settings': {
                'image_size': IMG_SIZE,
                'audio_duration': AUDIO_DURATION,
                'sample_rate': SAMPLE_RATE
            }
        }
        
        # Save report
        with open('preprocessing_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        # Print summary
        for key, value in self.preprocessing_stats.items():
            print(f"   {key.replace('_', ' ').title()}: {value}")
        
        print(f"\n✅ Report saved to preprocessing_report.json")

def main():
    """Main preprocessing function."""
    
    print("🔧 BIRD DATASET PREPROCESSOR")
    print("=" * 50)
    
    preprocessor = DatasetPreprocessor(DATASET_PATH)
    
    choice = input("""
Choose preprocessing options:

1. Analyze dataset only
2. Preprocess images only
3. Preprocess audio only  
4. Create data splits only
5. Visualize sample data
6. Full preprocessing (analyze + preprocess + splits + visualize)
7. Custom preprocessing (choose specific options)
8. Exit

Your choice (1-8): """).strip()
    
    if choice == '1':
        species_info = preprocessor.analyze_dataset()
        
    elif choice == '2':
        species_info = preprocessor.analyze_dataset()
        if species_info:
            preprocessor.preprocess_images(species_info)
            preprocessor.generate_preprocessing_report()
    
    elif choice == '3':
        species_info = preprocessor.analyze_dataset()
        if species_info:
            preprocessor.preprocess_audio(species_info)
            preprocessor.generate_preprocessing_report()
    
    elif choice == '4':
        species_info = preprocessor.analyze_dataset()
        if species_info:
            preprocessor.create_data_splits(species_info)
    
    elif choice == '5':
        species_info = preprocessor.analyze_dataset()
        if species_info:
            preprocessor.visualize_sample_data(species_info)
    
    elif choice == '6':
        # Full preprocessing
        species_info = preprocessor.analyze_dataset()
        if species_info:
            preprocessor.preprocess_images(species_info)
            preprocessor.preprocess_audio(species_info)
            preprocessor.create_data_splits(species_info)
            preprocessor.visualize_sample_data(species_info)
            preprocessor.generate_preprocessing_report()
    
    elif choice == '7':
        # Custom preprocessing
        species_info = preprocessor.analyze_dataset()
        if species_info:
            print("\nSelect preprocessing steps:")
            
            if input("Preprocess images? (y/n): ").lower() == 'y':
                preprocessor.preprocess_images(species_info)
            
            if input("Preprocess audio? (y/n): ").lower() == 'y':
                preprocessor.preprocess_audio(species_info)
            
            if input("Create data splits? (y/n): ").lower() == 'y':
                preprocessor.create_data_splits(species_info)
            
            if input("Visualize sample data? (y/n): ").lower() == 'y':
                preprocessor.visualize_sample_data(species_info)
            
            preprocessor.generate_preprocessing_report()
    
    elif choice == '8':
        print("👋 Goodbye!")
    
    else:
        print("❌ Invalid choice")

if __name__ == "__main__":
    main()