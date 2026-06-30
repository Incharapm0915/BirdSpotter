#!/usr/bin/env python3
"""
complete_bird_training_pipeline_v2.py
Fixed version that handles model compatibility issues
"""

import os
import numpy as np
import pandas as pd
import json
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.applications import MobileNetV2, ResNet50, VGG16
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, Input
from tensorflow.keras.models import Model, Sequential
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
import librosa
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix
import seaborn as sns
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Configuration
DATASET_PATH = r"D:\vinuu\Biids\bird_dataset"
IMG_HEIGHT, IMG_WIDTH = 224, 224
BATCH_SIZE = 32
MAX_AUDIO_LENGTH = 15  # seconds

print(f"🔧 TensorFlow version: {tf.__version__}")

class BirdDatasetAnalyzer:
    """Analyze the bird dataset and prepare for training."""
    
    def __init__(self, dataset_path):
        self.dataset_path = dataset_path
        self.species_info = []
        
    def analyze_dataset(self):
        """Analyze the complete dataset structure."""
        print("🔍 ANALYZING BIRD DATASET")
        print("=" * 60)
        
        if not os.path.exists(self.dataset_path):
            print(f"❌ Dataset path not found: {self.dataset_path}")
            return None
        
        total_images = 0
        total_sounds = 0
        species_with_images = 0
        species_with_sounds = 0
        
        # Analyze each numbered bird folder
        for item in sorted(os.listdir(self.dataset_path)):
            item_path = os.path.join(self.dataset_path, item)
            
            if os.path.isdir(item_path) and '.' in item:
                # Extract species info
                parts = item.split('.', 1)
                if len(parts) == 2:
                    species_number = parts[0]
                    species_name = parts[1]
                    
                    # Count images and sounds
                    images_path = os.path.join(item_path, 'images')
                    sounds_path = os.path.join(item_path, 'sounds')
                    json_path = os.path.join(item_path, f"{item}_info.json")
                    
                    image_count = 0
                    sound_count = 0
                    has_json = os.path.exists(json_path)
                    
                    if os.path.exists(images_path):
                        image_files = [f for f in os.listdir(images_path) 
                                     if f.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp'))]
                        image_count = len(image_files)
                        total_images += image_count
                        if image_count > 0:
                            species_with_images += 1
                    
                    if os.path.exists(sounds_path):
                        sound_files = [f for f in os.listdir(sounds_path) 
                                     if f.lower().endswith(('.mp3', '.wav', '.m4a', '.flac', '.ogg'))]
                        sound_count = len(sound_files)
                        total_sounds += sound_count
                        if sound_count > 0:
                            species_with_sounds += 1
                    
                    # Load bird info
                    common_name = species_name.replace('_', ' ')
                    if has_json:
                        try:
                            with open(json_path, 'r', encoding='utf-8') as f:
                                json_data = json.load(f)
                            common_name = json_data.get('basic_info', {}).get('common_name', common_name)
                        except:
                            pass
                    
                    self.species_info.append({
                        'species_number': species_number,
                        'folder_name': item,
                        'species_name': species_name,
                        'common_name': common_name,
                        'image_count': image_count,
                        'sound_count': sound_count,
                        'has_json': has_json,
                        'images_path': images_path,
                        'sounds_path': sounds_path,
                        'json_path': json_path
                    })
        
        # Print analysis results
        print(f"📊 DATASET SUMMARY:")
        print(f"Total bird species: {len(self.species_info)}")
        print(f"Species with images: {species_with_images}")
        print(f"Species with sounds: {species_with_sounds}")
        print(f"Total images: {total_images}")
        print(f"Total sounds: {total_sounds}")
        print(f"Average images per species: {total_images/len(self.species_info):.1f}")
        print(f"Average sounds per species: {total_sounds/len(self.species_info):.1f}")
        
        # Show sample species
        print(f"\n📋 SAMPLE SPECIES:")
        for species in self.species_info[:10]:
            status = "✅" if species['image_count'] > 0 and species['sound_count'] > 0 else "⚠️"
            print(f"{status} {species['species_number']}: {species['common_name']} "
                  f"(img: {species['image_count']}, audio: {species['sound_count']})")
        
        return pd.DataFrame(self.species_info)

class ImageDataProcessor:
    """Process image data for training."""
    
    def __init__(self, dataset_path, species_df):
        self.dataset_path = dataset_path
        self.species_df = species_df
        
    def prepare_image_generators(self):
        """Create image data generators."""
        print("\n🖼️ PREPARING IMAGE DATA")
        print("=" * 40)
        
        # Filter species that have images
        species_with_images = self.species_df[self.species_df['image_count'] > 0]
        
        if len(species_with_images) == 0:
            print("❌ No species with images found!")
            return None, None, None
        
        print(f"📊 Species with images: {len(species_with_images)}")
        
        # Create data generators with augmentation
        train_datagen = ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            brightness_range=[0.8, 1.2],
            validation_split=0.2
        )
        
        val_datagen = ImageDataGenerator(
            rescale=1./255,
            validation_split=0.2
        )
        
        # Training generator
        train_generator = train_datagen.flow_from_directory(
            self.dataset_path,
            target_size=(IMG_HEIGHT, IMG_WIDTH),
            batch_size=BATCH_SIZE,
            class_mode='categorical',
            subset='training',
            seed=42
        )
        
        # Validation generator
        val_generator = val_datagen.flow_from_directory(
            self.dataset_path,
            target_size=(IMG_HEIGHT, IMG_WIDTH),
            batch_size=BATCH_SIZE,
            class_mode='categorical',
            subset='validation',
            seed=42
        )
        
        # Get class information
        class_indices = train_generator.class_indices
        num_classes = len(class_indices)
        
        print(f"✅ Training samples: {train_generator.samples}")
        print(f"✅ Validation samples: {val_generator.samples}")
        print(f"✅ Number of classes: {num_classes}")
        
        # Save class indices
        with open('image_class_indices.json', 'w') as f:
            json.dump(class_indices, f, indent=2)
        
        return train_generator, val_generator, class_indices

class AudioDataProcessor:
    """Process audio data for training."""
    
    def __init__(self, dataset_path, species_df):
        self.dataset_path = dataset_path
        self.species_df = species_df
        
    def audio_to_spectrogram(self, audio_path, max_length=MAX_AUDIO_LENGTH):
        """Convert audio file to mel spectrogram."""
        try:
            # Load audio file
            y, sr = librosa.load(audio_path, sr=22050, duration=max_length)
            
            # Pad or truncate to fixed length
            if len(y) < max_length * sr:
                y = np.pad(y, (0, max_length * sr - len(y)), 'constant')
            else:
                y = y[:max_length * sr]
            
            # Generate mel spectrogram
            mel_spec = librosa.feature.melspectrogram(
                y=y, 
                sr=sr, 
                n_mels=128,
                fmax=8000
            )
            mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
            
            # Normalize to [0, 1]
            if mel_spec_db.max() != mel_spec_db.min():
                mel_spec_db = (mel_spec_db - mel_spec_db.min()) / (mel_spec_db.max() - mel_spec_db.min())
            else:
                mel_spec_db = np.zeros_like(mel_spec_db)
            
            # Resize to match image input size and convert to 3 channels
            mel_spec_resized = tf.image.resize(
                tf.expand_dims(mel_spec_db, axis=-1), 
                [IMG_HEIGHT, IMG_WIDTH]
            ).numpy()
            
            # Convert to 3 channels (RGB-like)
            mel_spec_rgb = np.repeat(mel_spec_resized, 3, axis=-1)
            
            return mel_spec_rgb
            
        except Exception as e:
            print(f"Error processing audio {audio_path}: {e}")
            return None
    
    def prepare_audio_data(self, class_indices):
        """Prepare audio data for training with proper handling of limited data."""
        print("\n🎵 PREPARING AUDIO DATA")
        print("=" * 40)
        
        audio_data = []
        labels = []
        
        # Create reverse mapping for class indices
        folder_to_class = {folder: idx for folder, idx in class_indices.items()}
        
        processed_count = 0
        error_count = 0
        
        # Track how many samples we have per class
        samples_per_class = {}
        
        for _, species in self.species_df.iterrows():
            if species['sound_count'] > 0:
                folder_name = species['folder_name']
                
                if folder_name in folder_to_class:
                    class_idx = folder_to_class[folder_name]
                    sounds_path = species['sounds_path']
                    
                    # Initialize counter for this class
                    if class_idx not in samples_per_class:
                        samples_per_class[class_idx] = 0
                    
                    # Process all sound files for this species
                    for audio_file in os.listdir(sounds_path):
                        if audio_file.lower().endswith(('.mp3', '.wav', '.m4a', '.flac', '.ogg')):
                            audio_path = os.path.join(sounds_path, audio_file)
                            spectrogram = self.audio_to_spectrogram(audio_path)
                            
                            if spectrogram is not None:
                                audio_data.append(spectrogram)
                                labels.append(class_idx)
                                samples_per_class[class_idx] += 1
                                processed_count += 1
                            else:
                                error_count += 1
                            
                            if processed_count % 50 == 0:
                                print(f"Processed {processed_count} audio files...")
        
        if len(audio_data) == 0:
            print("❌ No audio data processed!")
            return None, None, None, None
        
        # Convert to numpy arrays
        audio_data = np.array(audio_data)
        labels_array = np.array(labels)
        
        # Check if we have enough samples for stratified split
        unique_classes = np.unique(labels_array)
        min_samples_per_class = min(samples_per_class.values()) if samples_per_class else 0
        
        print(f"\n📊 Audio data statistics:")
        print(f"   Total audio files: {len(audio_data)}")
        print(f"   Number of classes with audio: {len(unique_classes)}")
        print(f"   Min samples per class: {min_samples_per_class}")
        print(f"   Max samples per class: {max(samples_per_class.values()) if samples_per_class else 0}")
        
        # One-hot encode labels
        labels_categorical = tf.keras.utils.to_categorical(labels_array, num_classes=len(class_indices))
        
        # Decide on splitting strategy based on data availability
        if len(unique_classes) < 2:
            print("⚠️ Only one class has audio data. Using all data for training.")
            return audio_data, None, labels_categorical, None
        
        elif min_samples_per_class < 2 or len(audio_data) < 100:
            print("⚠️ Limited audio data. Using 90/10 split without stratification.")
            X_train_audio, X_val_audio, y_train_audio, y_val_audio = train_test_split(
                audio_data, labels_categorical, test_size=0.1, random_state=42
            )
        
        else:
            # Try stratified split with smaller validation set
            print("✅ Using stratified train/validation split (85/15)")
            try:
                X_train_audio, X_val_audio, y_train_audio, y_val_audio = train_test_split(
                    audio_data, labels_categorical, test_size=0.15, random_state=42, 
                    stratify=labels_array
                )
            except ValueError:
                print("⚠️ Stratified split failed. Using random split.")
                X_train_audio, X_val_audio, y_train_audio, y_val_audio = train_test_split(
                    audio_data, labels_categorical, test_size=0.15, random_state=42
                )
        
        print(f"✅ Processed audio files: {processed_count}")
        print(f"❌ Error audio files: {error_count}")
        print(f"✅ Training samples: {len(X_train_audio) if X_train_audio is not None else 0}")
        print(f"✅ Validation samples: {len(X_val_audio) if X_val_audio is not None else 0}")
        
        return X_train_audio, X_val_audio, y_train_audio, y_val_audio

class ModelTrainer:
    """Train image and audio models with compatibility fixes."""
    
    def __init__(self, num_classes):
        self.num_classes = num_classes
        
    def create_image_model(self):
        """Create image classification model using MobileNetV2."""
        print("\n🏗️ CREATING IMAGE MODEL")
        print("-" * 30)
        
        try:
            # Use MobileNetV2 - most compatible and efficient
            base_model = MobileNetV2(
                weights='imagenet',
                include_top=False,
                input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)
            )
            
            # Freeze base model initially
            base_model.trainable = False
            
            # Create the model using Sequential API
            model = Sequential([
                base_model,
                GlobalAveragePooling2D(),
                Dense(512, activation='relu'),
                Dropout(0.3),
                Dense(256, activation='relu'),
                Dropout(0.3),
                Dense(self.num_classes, activation='softmax')
            ])
            
            model.compile(
                optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
                loss='categorical_crossentropy',
                metrics=['accuracy']
            )
            
            print(f"✅ Image model created with MobileNetV2 backbone and {self.num_classes} classes")
            print(f"   Total parameters: {model.count_params():,}")
            return model
            
        except Exception as e:
            print(f"❌ Error creating model: {e}")
            raise
    
    def create_audio_model(self):
        """Create audio classification model."""
        print("\n🏗️ CREATING AUDIO MODEL")
        print("-" * 30)
        
        try:
            # Use MobileNetV2 for audio as well
            base_model = MobileNetV2(
                weights='imagenet',
                include_top=False,
                input_shape=(IMG_HEIGHT, IMG_WIDTH, 3)
            )
            
            # Freeze base model initially
            base_model.trainable = False
            
            # Create the model
            model = Sequential([
                base_model,
                GlobalAveragePooling2D(),
                Dense(512, activation='relu'),
                Dropout(0.3),
                Dense(256, activation='relu'),
                Dropout(0.3),
                Dense(self.num_classes, activation='softmax')
            ])
            
            model.compile(
                optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
                loss='categorical_crossentropy',
                metrics=['accuracy']
            )
            
            print(f"✅ Audio model created with MobileNetV2 backbone and {self.num_classes} classes")
            print(f"   Total parameters: {model.count_params():,}")
            return model
            
        except Exception as e:
            print(f"❌ Error creating audio model: {e}")
            raise
    
    def train_model(self, model, train_data, val_data, model_name, epochs=30):
        """Train a model with callbacks."""
        print(f"\n🚀 TRAINING {model_name.upper()}")
        print("-" * 40)
        
        # Create models directory
        os.makedirs('models', exist_ok=True)
        
        callbacks = [
            EarlyStopping(
                patience=10,
                restore_best_weights=True,
                monitor='val_accuracy'
            ),
            ReduceLROnPlateau(
                factor=0.2,
                patience=5,
                min_lr=1e-7,
                monitor='val_accuracy'
            ),
            ModelCheckpoint(
                f'models/best_{model_name}.h5',
                save_best_only=True,
                monitor='val_accuracy'
            )
        ]
        
        # Phase 1: Train with frozen base
        print(f"Phase 1: Training with frozen base...")
        if isinstance(train_data, tuple):  # Audio data
            history1 = model.fit(
                train_data[0], train_data[1],
                batch_size=BATCH_SIZE,
                epochs=epochs//2,
                validation_data=val_data,
                callbacks=callbacks,
                verbose=1
            )
        else:  # Image data generator
            history1 = model.fit(
                train_data,
                epochs=epochs//2,
                validation_data=val_data,
                callbacks=callbacks,
                verbose=1
            )
        
        # Phase 2: Unfreeze and fine-tune
        print(f"\nPhase 2: Fine-tuning...")
        
        # Unfreeze the base model (first layer in Sequential model)
        if len(model.layers) > 0 and hasattr(model.layers[0], 'trainable'):
            model.layers[0].trainable = True
            
            # Re-compile with lower learning rate
            model.compile(
                optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
                loss='categorical_crossentropy',
                metrics=['accuracy']
            )
        
        if isinstance(train_data, tuple):  # Audio data
            history2 = model.fit(
                train_data[0], train_data[1],
                batch_size=BATCH_SIZE,
                epochs=epochs//2,
                validation_data=val_data,
                callbacks=callbacks,
                verbose=1
            )
        else:  # Image data generator
            history2 = model.fit(
                train_data,
                epochs=epochs//2,
                validation_data=val_data,
                callbacks=callbacks,
                verbose=1
            )
        
        # Save final model
        model.save(f'models/bird_{model_name}.h5')
        
        return model, history1, history2

class ModelEvaluator:
    """Evaluate and visualize model performance."""
    
    def __init__(self, class_indices):
        self.class_indices = class_indices
        self.class_names = list(class_indices.keys())
    
    def plot_training_history(self, history1, history2, model_name):
        """Plot training history."""
        # Combine histories
        train_acc = history1.history['accuracy'] + history2.history['accuracy']
        val_acc = history1.history['val_accuracy'] + history2.history['val_accuracy']
        train_loss = history1.history['loss'] + history2.history['loss']
        val_loss = history1.history['val_loss'] + history2.history['val_loss']
        
        epochs = range(1, len(train_acc) + 1)
        
        plt.figure(figsize=(12, 4))
        
        # Plot accuracy
        plt.subplot(1, 2, 1)
        plt.plot(epochs, train_acc, 'bo-', label='Training Accuracy')
        plt.plot(epochs, val_acc, 'ro-', label='Validation Accuracy')
        plt.title(f'{model_name} - Model Accuracy')
        plt.xlabel('Epoch')
        plt.ylabel('Accuracy')
        plt.legend()
        plt.grid(True)
        
        # Plot loss
        plt.subplot(1, 2, 2)
        plt.plot(epochs, train_loss, 'bo-', label='Training Loss')
        plt.plot(epochs, val_loss, 'ro-', label='Validation Loss')
        plt.title(f'{model_name} - Model Loss')
        plt.xlabel('Epoch')
        plt.ylabel('Loss')
        plt.legend()
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig(f'{model_name.lower()}_training_history.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def evaluate_model(self, model, val_data, model_name):
        """Evaluate model performance."""
        print(f"\n📊 EVALUATING {model_name.upper()}")
        print("-" * 40)
        
        if isinstance(val_data, tuple):  # Audio data
            loss, accuracy = model.evaluate(val_data[0], val_data[1], verbose=0)
        else:  # Image data generator
            loss, accuracy = model.evaluate(val_data, verbose=0)
        
        print(f"Validation Loss: {loss:.4f}")
        print(f"Validation Accuracy: {accuracy:.4f}")
        
        return accuracy

def main():
    """Main training pipeline."""
    print("🐦 BIRD IDENTIFICATION MODEL TRAINING PIPELINE")
    print("=" * 70)
    
    # 1. Analyze dataset
    print("Step 1: Dataset Analysis")
    analyzer = BirdDatasetAnalyzer(DATASET_PATH)
    species_df = analyzer.analyze_dataset()
    
    if species_df is None or len(species_df) == 0:
        print("❌ No dataset found or analyzed!")
        return
    
    # 2. Prepare image data
    print("\nStep 2: Image Data Preparation")
    image_processor = ImageDataProcessor(DATASET_PATH, species_df)
    train_img_gen, val_img_gen, class_indices = image_processor.prepare_image_generators()
    
    if train_img_gen is None:
        print("❌ No image data prepared!")
        return
    
    num_classes = len(class_indices)
    
    # 3. Prepare audio data
    print("\nStep 3: Audio Data Preparation")
    audio_processor = AudioDataProcessor(DATASET_PATH, species_df)
    X_train_audio, X_val_audio, y_train_audio, y_val_audio = audio_processor.prepare_audio_data(class_indices)
    
    # 4. Train models
    print("\nStep 4: Model Training")
    trainer = ModelTrainer(num_classes)
    
    # Train image model
    try:
        image_model = trainer.create_image_model()
        image_model, img_hist1, img_hist2 = trainer.train_model(
            image_model, train_img_gen, val_img_gen, "image_model", epochs=20
        )
    except Exception as e:
        print(f"❌ Error training image model: {e}")
        return
    
    # Train audio model (if audio data available)
    audio_model = None
    audio_hist1 = audio_hist2 = None
    
    if X_train_audio is not None and len(X_train_audio) > 0:
        print("\n🎵 Training audio model...")
        try:
            audio_model = trainer.create_audio_model()
            audio_model, audio_hist1, audio_hist2 = trainer.train_model(
                audio_model, 
                (X_train_audio, y_train_audio), 
                (X_val_audio, y_val_audio) if X_val_audio is not None else None, 
                "audio_model", 
                epochs=20
            )
        except Exception as e:
            print(f"❌ Error training audio model: {e}")
            print("Continuing with image model only...")
    else:
        print("⚠️ No audio data available or insufficient data, skipping audio model training")
    
    # 5. Evaluate models
    print("\nStep 5: Model Evaluation")
    evaluator = ModelEvaluator(class_indices)
    
    # Evaluate image model
    img_accuracy = evaluator.evaluate_model(image_model, val_img_gen, "Image Model")
    evaluator.plot_training_history(img_hist1, img_hist2, "Image Model")
    
    # Evaluate audio model if it was trained
    audio_accuracy = None
    if audio_model is not None and X_val_audio is not None:
        audio_accuracy = evaluator.evaluate_model(
            audio_model, (X_val_audio, y_val_audio), "Audio Model"
        )
        evaluator.plot_training_history(audio_hist1, audio_hist2, "Audio Model")
    
    # 6. Save training information
    training_info = {
        'dataset_path': DATASET_PATH,
        'num_species': len(species_df),
        'num_classes': num_classes,
        'total_images': species_df['image_count'].sum(),
        'total_sounds': species_df['sound_count'].sum(),
        'image_model_accuracy': float(img_accuracy),
        'audio_model_accuracy': float(audio_accuracy) if audio_accuracy else None,
        'training_date': datetime.now().isoformat(),
        'class_indices': class_indices,
        'audio_training_info': {
            'audio_files_processed': len(X_train_audio) if X_train_audio is not None else 0,
            'audio_model_trained': audio_model is not None
        },
        'tensorflow_version': tf.__version__,
        'model_architecture': 'MobileNetV2'
    }
    
    with open('training_info.json', 'w') as f:
        json.dump(training_info, f, indent=2)
    
    # Create models directory if it doesn't exist
    os.makedirs('models', exist_ok=True)
    
    # Save the best model for deployment
    if img_accuracy > (audio_accuracy or 0):
        print("\n🏆 Image model performed better - saving as best model")
        image_model.save('models/best_bird_model.h5')
    elif audio_model is not None:
        print("\n🏆 Audio model performed better - saving as best model")
        audio_model.save('models/best_bird_model.h5')
    
    print(f"\n🎉 TRAINING COMPLETED!")
    print(f"📊 Final Results:")
    print(f"   Image Model Accuracy: {img_accuracy:.4f}")
    if audio_model:
        print(f"   Audio Model Accuracy: {audio_accuracy:.4f}")
    else:
        print(f"   Audio Model: Not trained (insufficient data)")
    print(f"   Models saved in 'models' directory")
    print(f"   Training info saved to training_info.json")
    print(f"\n💡 Next steps:")
    print(f"   1. Run model_deployment.py to prepare models for Flutter")
    print(f"   2. Check the training plots for model performance")
    print(f"   3. Consider collecting more audio data for better audio model training")

if __name__ == "__main__":
    main()