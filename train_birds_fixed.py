"""
Complete Indian Bird Model Training Pipeline
Trains image and audio models with automatic report generation
"""

import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, TensorBoard
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import classification_report, confusion_matrix
from pathlib import Path
import json
import datetime
import os
from collections import defaultdict

# ============================================================================
# CONFIGURATION
# ============================================================================

# Paths
PROJECT_DIR = Path("D:/vinuu/Biids/indian_bird_training")
DATASET_DIR = Path("D:/vinuu/Biids/bird_dataset")
TRAIN_DIR = DATASET_DIR / "train"
VALID_DIR = DATASET_DIR / "valid"

# Create project directory structure
OUTPUT_DIR = PROJECT_DIR / "outputs"
MODELS_DIR = OUTPUT_DIR / "models"
REPORTS_DIR = OUTPUT_DIR / "reports"
LOGS_DIR = OUTPUT_DIR / "logs"
CHECKPOINTS_DIR = OUTPUT_DIR / "checkpoints"

# Image model configuration
IMAGE_CONFIG = {
    'input_shape': (224, 224, 3),
    'batch_size': 32,
    'epochs': 50,
    'learning_rate': 0.001,
    'dropout_rate': 0.3,
    'data_augmentation': True,
}

# Audio model configuration
AUDIO_CONFIG = {
    'input_shape': (128, 216, 1),  # Mel spectrogram shape
    'batch_size': 32,
    'epochs': 50,
    'learning_rate': 0.001,
    'dropout_rate': 0.4,
}

# Training configuration
RANDOM_SEED = 42
NUM_WORKERS = 4

# ============================================================================
# SETUP
# ============================================================================

def setup_directories():
    """Create all necessary directories"""
    directories = [
        OUTPUT_DIR, MODELS_DIR, REPORTS_DIR, LOGS_DIR, CHECKPOINTS_DIR,
        REPORTS_DIR / "images", REPORTS_DIR / "confusion_matrices",
        REPORTS_DIR / "training_curves"
    ]
    
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)
    
    print(f"✅ Project directory created: {PROJECT_DIR}")
    print(f"   📁 Models: {MODELS_DIR}")
    print(f"   📁 Reports: {REPORTS_DIR}")
    print(f"   📁 Logs: {LOGS_DIR}")
    print(f"   📁 Checkpoints: {CHECKPOINTS_DIR}")

def get_species_list():
    """Get list of species from training directory"""
    all_species = sorted([d.name for d in TRAIN_DIR.iterdir() if d.is_dir()])
    
    # Filter for Indian birds only (remove numbered North American species and 'archive')
    indian_birds = [
        sp for sp in all_species 
        if not sp[0].isdigit() and sp != 'archive'
    ]
    
    print(f"\n📋 Found {len(all_species)} total directories")
    print(f"📋 Filtered to {len(indian_birds)} INDIAN bird species:")
    for i, sp in enumerate(indian_birds, 1):
        print(f"   {i:2d}. {sp}")
    
    return indian_birds

def save_training_info(model_type, config, species_list, start_time):
    """Save training configuration and metadata"""
    info = {
        'model_type': model_type,
        'training_started': start_time.isoformat(),
        'dataset_path': str(DATASET_DIR),
        'num_classes': len(species_list),
        'species_list': species_list,
        'configuration': config,
        'tensorflow_version': tf.__version__,
    }
    
    info_path = REPORTS_DIR / f"{model_type}_training_info.json"
    with open(info_path, 'w') as f:
        json.dump(info, f, indent=2)
    
    print(f"✅ Training info saved: {info_path}")

# ============================================================================
# IMAGE DATA LOADING
# ============================================================================

def create_image_datasets(species_list, config):
    """Create image datasets with augmentation"""
    print("\n" + "="*80)
    print("📸 CREATING IMAGE DATASETS")
    print("="*80)
    
    # Data augmentation for training
    if config['data_augmentation']:
        train_datagen = keras.preprocessing.image.ImageDataGenerator(
            rescale=1./255,
            rotation_range=20,
            width_shift_range=0.2,
            height_shift_range=0.2,
            shear_range=0.2,
            zoom_range=0.2,
            horizontal_flip=True,
            fill_mode='nearest'
        )
    else:
        train_datagen = keras.preprocessing.image.ImageDataGenerator(rescale=1./255)
    
    # No augmentation for validation
    valid_datagen = keras.preprocessing.image.ImageDataGenerator(rescale=1./255)
    
    # Create generators
    train_generator = train_datagen.flow_from_directory(
        TRAIN_DIR,
        target_size=config['input_shape'][:2],
        batch_size=config['batch_size'],
        class_mode='sparse',
        classes=species_list,
        shuffle=True,
        seed=RANDOM_SEED
    )
    
    valid_generator = valid_datagen.flow_from_directory(
        VALID_DIR,
        target_size=config['input_shape'][:2],
        batch_size=config['batch_size'],
        class_mode='sparse',
        classes=species_list,
        shuffle=False
    )
    
    print(f"\n✅ Training samples: {train_generator.samples}")
    print(f"✅ Validation samples: {valid_generator.samples}")
    
    return train_generator, valid_generator

# ============================================================================
# AUDIO DATA LOADING
# ============================================================================

def load_audio_file(file_path, target_length=216):
    """Load and preprocess audio file"""
    import librosa
    
    try:
        # Load audio
        audio, sr = librosa.load(file_path, sr=22050, duration=5.0)
        
        # Generate mel spectrogram
        mel_spec = librosa.feature.melspectrogram(
            y=audio, sr=sr, n_mels=128, fmax=8000
        )
        
        # Convert to log scale
        mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
        
        # Resize to target length
        if mel_spec_db.shape[1] < target_length:
            pad_width = target_length - mel_spec_db.shape[1]
            mel_spec_db = np.pad(mel_spec_db, ((0, 0), (0, pad_width)), mode='constant')
        else:
            mel_spec_db = mel_spec_db[:, :target_length]
        
        # Normalize
        mel_spec_db = (mel_spec_db - mel_spec_db.mean()) / (mel_spec_db.std() + 1e-6)
        
        return mel_spec_db
    
    except Exception as e:
        print(f"   ⚠️  Error loading {file_path.name}: {e}")
        return None

def create_audio_datasets(species_list, config):
    """Create audio datasets from files"""
    print("\n" + "="*80)
    print("🎵 CREATING AUDIO DATASETS")
    print("="*80)
    
    # Collect audio files
    train_files = []
    train_labels = []
    valid_files = []
    valid_labels = []
    
    for idx, species in enumerate(species_list):
        # Training files
        train_species_dir = TRAIN_DIR / species
        if train_species_dir.exists():
            audio_files = list(train_species_dir.glob("*.wav")) + list(train_species_dir.glob("*.mp3"))
            train_files.extend(audio_files)
            train_labels.extend([idx] * len(audio_files))
        
        # Validation files
        valid_species_dir = VALID_DIR / species
        if valid_species_dir.exists():
            audio_files = list(valid_species_dir.glob("*.wav")) + list(valid_species_dir.glob("*.mp3"))
            valid_files.extend(audio_files)
            valid_labels.extend([idx] * len(audio_files))
    
    print(f"\n📊 Found audio files:")
    print(f"   Training: {len(train_files)} files")
    print(f"   Validation: {len(valid_files)} files")
    
    if not train_files or not valid_files:
        print("❌ No audio files found!")
        return None, None
    
    # Load and preprocess audio files
    print("\n🔄 Loading training audio...")
    X_train = []
    y_train = []
    for file_path, label in zip(train_files, train_labels):
        spec = load_audio_file(file_path)
        if spec is not None:
            X_train.append(spec)
            y_train.append(label)
    
    print(f"🔄 Loading validation audio...")
    X_valid = []
    y_valid = []
    for file_path, label in zip(valid_files, valid_labels):
        spec = load_audio_file(file_path)
        if spec is not None:
            X_valid.append(spec)
            y_valid.append(label)
    
    # Convert to numpy arrays
    X_train = np.array(X_train)[..., np.newaxis]
    y_train = np.array(y_train)
    X_valid = np.array(X_valid)[..., np.newaxis]
    y_valid = np.array(y_valid)
    
    print(f"\n✅ Loaded datasets:")
    print(f"   Training shape: {X_train.shape}")
    print(f"   Validation shape: {X_valid.shape}")
    
    return (X_train, y_train), (X_valid, y_valid)

# ============================================================================
# MODEL BUILDING
# ============================================================================

def build_image_model(num_classes, config):
    """Build MobileNetV2-based image classification model"""
    print("\n🏗️  Building IMAGE model (MobileNetV2)...")
    
    # Load pre-trained MobileNetV2
    base_model = MobileNetV2(
        input_shape=config['input_shape'],
        include_top=False,
        weights='imagenet'
    )
    
    # Freeze base model
    base_model.trainable = False
    
    # Build model
    model = keras.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dropout(config['dropout_rate']),
        layers.Dense(512, activation='relu'),
        layers.Dropout(config['dropout_rate']),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    # Compile
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=config['learning_rate']),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=5, name='top_5_accuracy')]
    )
    
    print(f"✅ Model built with {num_classes} classes")
    model.summary()
    
    return model

def build_audio_model(num_classes, config):
    """Build CNN-based audio classification model"""
    print("\n🏗️  Building AUDIO model (CNN)...")
    
    model = keras.Sequential([
        # Input
        layers.Input(shape=config['input_shape']),
        
        # Conv Block 1
        layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # Conv Block 2
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),
        
        # Conv Block 3
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.3),
        
        # Conv Block 4
        layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.3),
        
        # Dense layers
        layers.Flatten(),
        layers.Dense(512, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(config['dropout_rate']),
        layers.Dense(256, activation='relu'),
        layers.Dropout(config['dropout_rate']),
        layers.Dense(num_classes, activation='softmax')
    ])
    
    # Compile
    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=config['learning_rate']),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=5, name='top_5_accuracy')]
    )
    
    print(f"✅ Model built with {num_classes} classes")
    model.summary()
    
    return model

# ============================================================================
# TRAINING
# ============================================================================

def get_callbacks(model_type):
    """Get training callbacks"""
    callbacks = [
        # Model checkpoint
        ModelCheckpoint(
            filepath=str(CHECKPOINTS_DIR / f"{model_type}_best.keras"),
            monitor='val_accuracy',
            save_best_only=True,
            mode='max',
            verbose=1
        ),
        
        # Early stopping
        EarlyStopping(
            monitor='val_accuracy',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        
        # Learning rate reduction
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-6,
            verbose=1
        ),
        
        # TensorBoard
        TensorBoard(
            log_dir=str(LOGS_DIR / model_type),
            histogram_freq=1
        )
    ]
    
    return callbacks

def train_model(model, train_data, valid_data, model_type, config, is_generator=False):
    """Train model and return history"""
    print(f"\n" + "="*80)
    print(f"🚀 TRAINING {model_type.upper()} MODEL")
    print("="*80)
    
    callbacks = get_callbacks(model_type)
    
    if is_generator:
        # Train with data generators (disable multiprocessing on Windows)
        history = model.fit(
            train_data,
            validation_data=valid_data,
            epochs=config['epochs'],
            callbacks=callbacks,
            workers=1,  # Changed from NUM_WORKERS
            use_multiprocessing=False  # Disabled for Windows compatibility
        )
    else:
        # Train with numpy arrays
        X_train, y_train = train_data
        X_valid, y_valid = valid_data
        
        history = model.fit(
            X_train, y_train,
            validation_data=(X_valid, y_valid),
            batch_size=config['batch_size'],
            epochs=config['epochs'],
            callbacks=callbacks
        )
    
    return history

# ============================================================================
# EVALUATION & REPORTS
# ============================================================================

def plot_training_curves(history, model_type):
    """Plot and save training curves"""
    print(f"\n📊 Generating training curves for {model_type}...")
    
    fig, axes = plt.subplots(2, 2, figsize=(15, 12))
    
    # Accuracy
    axes[0, 0].plot(history.history['accuracy'], label='Train Accuracy', linewidth=2)
    axes[0, 0].plot(history.history['val_accuracy'], label='Val Accuracy', linewidth=2)
    axes[0, 0].set_title('Model Accuracy', fontsize=14, fontweight='bold')
    axes[0, 0].set_xlabel('Epoch')
    axes[0, 0].set_ylabel('Accuracy')
    axes[0, 0].legend()
    axes[0, 0].grid(True, alpha=0.3)
    
    # Loss
    axes[0, 1].plot(history.history['loss'], label='Train Loss', linewidth=2)
    axes[0, 1].plot(history.history['val_loss'], label='Val Loss', linewidth=2)
    axes[0, 1].set_title('Model Loss', fontsize=14, fontweight='bold')
    axes[0, 1].set_xlabel('Epoch')
    axes[0, 1].set_ylabel('Loss')
    axes[0, 1].legend()
    axes[0, 1].grid(True, alpha=0.3)
    
    # Top-5 Accuracy
    if 'top_5_accuracy' in history.history:
        axes[1, 0].plot(history.history['top_5_accuracy'], label='Train Top-5', linewidth=2)
        axes[1, 0].plot(history.history['val_top_5_accuracy'], label='Val Top-5', linewidth=2)
        axes[1, 0].set_title('Top-5 Accuracy', fontsize=14, fontweight='bold')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('Top-5 Accuracy')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
    
    # Learning rate (if available)
    if 'lr' in history.history:
        axes[1, 1].plot(history.history['lr'], linewidth=2, color='orange')
        axes[1, 1].set_title('Learning Rate Schedule', fontsize=14, fontweight='bold')
        axes[1, 1].set_xlabel('Epoch')
        axes[1, 1].set_ylabel('Learning Rate')
        axes[1, 1].set_yscale('log')
        axes[1, 1].grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    save_path = REPORTS_DIR / "training_curves" / f"{model_type}_training_curves.png"
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Saved: {save_path}")

def generate_confusion_matrix(model, data, labels, species_list, model_type, is_generator=False):
    """Generate and save confusion matrix"""
    print(f"\n🔍 Generating confusion matrix for {model_type}...")
    
    # Get predictions
    if is_generator:
        data.reset()
        predictions = model.predict(data, verbose=1)
        y_true = data.classes
    else:
        X, y_true = data
        predictions = model.predict(X, verbose=1)
    
    y_pred = np.argmax(predictions, axis=1)
    
    # Compute confusion matrix
    cm = confusion_matrix(y_true, y_pred)
    
    # Plot
    plt.figure(figsize=(20, 18))
    sns.heatmap(
        cm, annot=True, fmt='d', cmap='Blues',
        xticklabels=species_list, yticklabels=species_list,
        cbar_kws={'label': 'Count'}
    )
    plt.title(f'{model_type.upper()} Model - Confusion Matrix', fontsize=16, fontweight='bold')
    plt.xlabel('Predicted Label', fontsize=12)
    plt.ylabel('True Label', fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    
    save_path = REPORTS_DIR / "confusion_matrices" / f"{model_type}_confusion_matrix.png"
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Saved: {save_path}")
    
    # Generate classification report
    report = classification_report(y_true, y_pred, target_names=species_list, output_dict=True)
    
    # Save as JSON
    report_path = REPORTS_DIR / f"{model_type}_classification_report.json"
    with open(report_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    # Save as text
    report_text = classification_report(y_true, y_pred, target_names=species_list)
    report_txt_path = REPORTS_DIR / f"{model_type}_classification_report.txt"
    with open(report_txt_path, 'w') as f:
        f.write(report_text)
    
    print(f"✅ Saved: {report_path}")
    print(f"✅ Saved: {report_txt_path}")
    
    return report

def save_model(model, model_type):
    """Save model in multiple formats"""
    print(f"\n💾 Saving {model_type} model...")
    
    # Keras format
    keras_path = MODELS_DIR / f"{model_type}_model.keras"
    model.save(keras_path)
    print(f"✅ Saved Keras model: {keras_path}")
    
    # TFLite format (quantized)
    try:
        converter = tf.lite.TFLiteConverter.from_keras_model(model)
        converter.optimizations = [tf.lite.Optimize.DEFAULT]
        tflite_model = converter.convert()
        
        tflite_path = MODELS_DIR / f"{model_type}_model_quantized.tflite"
        with open(tflite_path, 'wb') as f:
            f.write(tflite_model)
        
        print(f"✅ Saved TFLite model: {tflite_path}")
    except Exception as e:
        print(f"⚠️  Could not save TFLite: {e}")

def generate_final_report(model_type, history, report, species_list, config, training_time):
    """Generate comprehensive training report"""
    print(f"\n📄 Generating final report for {model_type}...")
    
    # Get best metrics
    best_val_acc = max(history.history['val_accuracy'])
    best_val_acc_epoch = history.history['val_accuracy'].index(best_val_acc) + 1
    final_val_acc = history.history['val_accuracy'][-1]
    final_val_loss = history.history['val_loss'][-1]
    
    # Create report
    report_content = f"""
{'='*80}
INDIAN BIRD MODEL TRAINING REPORT - {model_type.upper()}
{'='*80}

Training Date: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Training Duration: {training_time:.2f} seconds ({training_time/60:.2f} minutes)

{'='*80}
MODEL CONFIGURATION
{'='*80}

Model Type: {model_type}
Number of Classes: {len(species_list)}
Input Shape: {config['input_shape']}
Batch Size: {config['batch_size']}
Epochs: {config['epochs']}
Learning Rate: {config['learning_rate']}
Dropout Rate: {config['dropout_rate']}

{'='*80}
TRAINING RESULTS
{'='*80}

Best Validation Accuracy: {best_val_acc:.4f} (Epoch {best_val_acc_epoch})
Final Validation Accuracy: {final_val_acc:.4f}
Final Validation Loss: {final_val_loss:.4f}

Training Accuracy: {history.history['accuracy'][-1]:.4f}
Training Loss: {history.history['loss'][-1]:.4f}

{'='*80}
CLASSIFICATION METRICS
{'='*80}

Overall Accuracy: {report['accuracy']:.4f}
Macro Avg Precision: {report['macro avg']['precision']:.4f}
Macro Avg Recall: {report['macro avg']['recall']:.4f}
Macro Avg F1-Score: {report['macro avg']['f1-score']:.4f}

Weighted Avg Precision: {report['weighted avg']['precision']:.4f}
Weighted Avg Recall: {report['weighted avg']['recall']:.4f}
Weighted Avg F1-Score: {report['weighted avg']['f1-score']:.4f}

{'='*80}
PER-CLASS PERFORMANCE
{'='*80}

"""
    
    # Add per-class metrics
    for species in species_list:
        if species in report:
            metrics = report[species]
            report_content += f"\n{species}:\n"
            report_content += f"  Precision: {metrics['precision']:.4f}\n"
            report_content += f"  Recall: {metrics['recall']:.4f}\n"
            report_content += f"  F1-Score: {metrics['f1-score']:.4f}\n"
            report_content += f"  Support: {metrics['support']}\n"
    
    report_content += f"\n{'='*80}\n"
    report_content += "END OF REPORT\n"
    report_content += f"{'='*80}\n"
    
    # Save report
    report_path = REPORTS_DIR / f"{model_type}_FINAL_REPORT.txt"
    with open(report_path, 'w') as f:
        f.write(report_content)
    
    print(f"✅ Saved: {report_path}")
    
    # Also print to console
    print(report_content)

# ============================================================================
# MAIN TRAINING PIPELINE
# ============================================================================

def train_image_model():
    """Complete image model training pipeline"""
    start_time = datetime.datetime.now()
    
    print("\n" + "="*80)
    print("📸 IMAGE MODEL TRAINING PIPELINE")
    print("="*80)
    
    # Get species list
    species_list = get_species_list()
    num_classes = len(species_list)
    
    # Save training info
    save_training_info('image', IMAGE_CONFIG, species_list, start_time)
    
    # Create datasets
    train_gen, valid_gen = create_image_datasets(species_list, IMAGE_CONFIG)
    
    # Build model
    model = build_image_model(num_classes, IMAGE_CONFIG)
    
    # Train model
    training_start = datetime.datetime.now()
    history = train_model(model, train_gen, valid_gen, 'image', IMAGE_CONFIG, is_generator=True)
    training_end = datetime.datetime.now()
    training_time = (training_end - training_start).total_seconds()
    
    # Plot training curves
    plot_training_curves(history, 'image')
    
    # Generate confusion matrix and classification report
    report = generate_confusion_matrix(model, valid_gen, None, species_list, 'image', is_generator=True)
    
    # Save model
    save_model(model, 'image')
    
    # Generate final report
    generate_final_report('image', history, report, species_list, IMAGE_CONFIG, training_time)
    
    print("\n✅ IMAGE MODEL TRAINING COMPLETE!")
    
    return model, history

def train_audio_model():
    """Complete audio model training pipeline"""
    start_time = datetime.datetime.now()
    
    print("\n" + "="*80)
    print("🎵 AUDIO MODEL TRAINING PIPELINE")
    print("="*80)
    
    # Get species list
    species_list = get_species_list()
    num_classes = len(species_list)
    
    # Save training info
    save_training_info('audio', AUDIO_CONFIG, species_list, start_time)
    
    # Create datasets
    datasets = create_audio_datasets(species_list, AUDIO_CONFIG)
    if datasets[0] is None:
        print("❌ Cannot train audio model - no data available")
        return None, None
    
    train_data, valid_data = datasets
    
    # Build model
    model = build_audio_model(num_classes, AUDIO_CONFIG)
    
    # Train model
    training_start = datetime.datetime.now()
    history = train_model(model, train_data, valid_data, 'audio', AUDIO_CONFIG, is_generator=False)
    training_end = datetime.datetime.now()
    training_time = (training_end - training_start).total_seconds()
    
    # Plot training curves
    plot_training_curves(history, 'audio')
    
    # Generate confusion matrix and classification report
    report = generate_confusion_matrix(model, valid_data, species_list, species_list, 'audio', is_generator=False)
    
    # Save model
    save_model(model, 'audio')
    
    # Generate final report
    generate_final_report('audio', history, report, species_list, AUDIO_CONFIG, training_time)
    
    print("\n✅ AUDIO MODEL TRAINING COMPLETE!")
    
    return model, history

def main():
    """Main training pipeline"""
    print("\n" + "="*80)
    print("🚀 INDIAN BIRD MODEL TRAINING - COMPLETE PIPELINE")
    print("="*80)
    
    # Setup
    setup_directories()
    
    # Set random seeds
    tf.random.set_seed(RANDOM_SEED)
    np.random.seed(RANDOM_SEED)
    
    # Train image model
    print("\n" + "="*80)
    print("STEP 1: IMAGE MODEL TRAINING")
    print("="*80)
    image_model, image_history = train_image_model()
    
    # Train audio model
    print("\n" + "="*80)
    print("STEP 2: AUDIO MODEL TRAINING")
    print("="*80)
    audio_model, audio_history = train_audio_model()
    
    # Final summary
    print("\n" + "="*80)
    print("✅ COMPLETE TRAINING PIPELINE FINISHED!")
    print("="*80)
    print(f"\n📁 All outputs saved to: {OUTPUT_DIR}")
    print(f"\n📂 Directory structure:")
    print(f"   {OUTPUT_DIR}/")
    print(f"   ├── models/              (Keras and TFLite models)")
    print(f"   ├── reports/             (Training reports and metrics)")
    print(f"   │   ├── confusion_matrices/")
    print(f"   │   └── training_curves/")
    print(f"   ├── logs/                (TensorBoard logs)")
    print(f"   └── checkpoints/         (Best model checkpoints)")
    
    print(f"\n📊 View training logs with:")
    print(f"   tensorboard --logdir={LOGS_DIR}")

if __name__ == "__main__":
    main()