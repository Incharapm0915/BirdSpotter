#!/usr/bin/env python3
"""
h5_to_tflite_converter.py
Convert your trained H5 models to TFLite format for mobile deployment
"""

import tensorflow as tf
import os
import json
from datetime import datetime
import numpy as np

def convert_h5_to_tflite():
    """Convert H5 models to TFLite format"""
    
    print("🔄 CONVERTING H5 MODELS TO TFLITE")
    print("=" * 50)
    
    # Create output directory
    output_dir = "tflite_models"
    os.makedirs(output_dir, exist_ok=True)
    
    models_to_convert = {
        # Your trained models
        "models/best_image_model.h5": "bird_classifier.tflite",
        "models/best_audio_model.h5": "bird_audio_model.tflite",
        "models/bird_image_model.h5": "bird_image_alternative.tflite",
        "models/bird_audio_model.h5": "bird_audio_alternative.tflite"
    }
    
    converted_models = []
    
    for h5_path, tflite_name in models_to_convert.items():
        if os.path.exists(h5_path):
            print(f"\n🔄 Converting {h5_path}...")
            
            try:
                # Load H5 model
                model = tf.keras.models.load_model(h5_path)
                print(f"✅ Loaded H5 model: {h5_path}")
                print(f"   Input shape: {model.input_shape}")
                print(f"   Output shape: {model.output_shape}")
                
                # Convert to TFLite
                converter = tf.lite.TFLiteConverter.from_keras_model(model)
                
                # Standard conversion
                tflite_model = converter.convert()
                tflite_path = os.path.join(output_dir, tflite_name)
                
                with open(tflite_path, 'wb') as f:
                    f.write(tflite_model)
                
                # Get model size
                size_mb = os.path.getsize(tflite_path) / (1024 * 1024)
                print(f"✅ Created: {tflite_path} ({size_mb:.2f} MB)")
                
                # Create quantized version
                quantized_name = tflite_name.replace('.tflite', '_quantized.tflite')
                quantized_path = os.path.join(output_dir, quantized_name)
                
                converter_quantized = tf.lite.TFLiteConverter.from_keras_model(model)
                converter_quantized.optimizations = [tf.lite.Optimize.DEFAULT]
                tflite_quantized = converter_quantized.convert()
                
                with open(quantized_path, 'wb') as f:
                    f.write(tflite_quantized)
                
                quantized_size_mb = os.path.getsize(quantized_path) / (1024 * 1024)
                print(f"✅ Created: {quantized_path} ({quantized_size_mb:.2f} MB)")
                
                converted_models.append({
                    'original': h5_path,
                    'tflite': tflite_path,
                    'quantized': quantized_path,
                    'size_mb': size_mb,
                    'quantized_size_mb': quantized_size_mb
                })
                
                # Test the converted model
                test_tflite_model(tflite_path)
                
            except Exception as e:
                print(f"❌ Error converting {h5_path}: {e}")
        else:
            print(f"⚠️  Model not found: {h5_path}")
    
    return converted_models

def test_tflite_model(tflite_path):
    """Test TFLite model to ensure it works"""
    try:
        # Load TFLite model
        interpreter = tf.lite.Interpreter(model_path=tflite_path)
        interpreter.allocate_tensors()
        
        # Get input and output details
        input_details = interpreter.get_input_details()
        output_details = interpreter.get_output_details()
        
        print(f"   📊 Input: {input_details[0]['shape']}")
        print(f"   📊 Output: {output_details[0]['shape']}")
        
        # Test with dummy data
        input_shape = input_details[0]['shape']
        input_data = np.random.random_sample(input_shape).astype(np.float32)
        
        interpreter.set_tensor(input_details[0]['index'], input_data)
        interpreter.invoke()
        
        output_data = interpreter.get_tensor(output_details[0]['index'])
        print(f"   ✅ Model test successful - Output shape: {output_data.shape}")
        
    except Exception as e:
        print(f"   ❌ Model test failed: {e}")

def create_model_config():
    """Create configuration files for the models"""
    
    config = {
        "models": {
            "image_classifier": {
                "filename": "bird_classifier.tflite",
                "quantized_filename": "bird_classifier_quantized.tflite",
                "input_size": 224,
                "input_channels": 3,
                "num_classes": 226,
                "accuracy": 85.97,
                "preprocessing": {
                    "normalize": True,
                    "means": [0.485, 0.456, 0.406],
                    "stds": [0.229, 0.224, 0.225]
                }
            },
            "audio_classifier": {
                "filename": "bird_audio_model.tflite",
                "quantized_filename": "bird_audio_model_quantized.tflite",
                "input_size": [128, 128, 1],  # Spectrogram dimensions
                "num_classes": 226,
                "accuracy": 62.50,
                "preprocessing": {
                    "sample_rate": 22050,
                    "spectrogram_height": 128,
                    "spectrogram_width": 128
                }
            }
        },
        "metadata": {
            "version": "1.0.0",
            "created_date": datetime.now().isoformat(),
            "total_species": 226,
            "confidence_threshold": 0.1
        }
    }
    
    config_path = "tflite_models/model_config.json"
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ Created model config: {config_path}")
    return config

def create_labels_file():
    """Create labels.json from your training data"""
    
    # Try to find existing class indices
    class_indices_files = [
        "image_class_indices.json",
        "class_indices.json", 
        "models/class_indices.json"
    ]
    
    labels = []
    
    for file_path in class_indices_files:
        if os.path.exists(file_path):
            print(f"📖 Loading labels from: {file_path}")
            try:
                with open(file_path, 'r') as f:
                    class_indices = json.load(f)
                
                # Convert indices to labels list
                if isinstance(class_indices, dict):
                    # Reverse the mapping to get index -> label
                    labels = [''] * len(class_indices)
                    for label, idx in class_indices.items():
                        if idx < len(labels):
                            labels[idx] = label
                    break
                    
            except Exception as e:
                print(f"❌ Error loading {file_path}: {e}")
    
    # If no class indices found, create default from bird info
    if not labels:
        print("⚠️  No class indices found, creating labels from bird species data...")
        
        # Try to load from bird species file or Excel
        try:
            # You can also load from your Excel file here
            # For now, create a basic list
            labels = [f"bird_species_{i:03d}" for i in range(226)]
            print("✅ Created default labels")
        except Exception as e:
            print(f"❌ Error creating labels: {e}")
            return
    
    # Save labels
    labels_data = {"labels": labels}
    labels_path = "tflite_models/labels.json"
    
    with open(labels_path, 'w') as f:
        json.dump(labels_data, f, indent=2)
    
    print(f"✅ Created labels file: {labels_path}")
    print(f"   Total labels: {len(labels)}")
    
    return labels

def main():
    """Main conversion process"""
    
    print("🚀 BIRD MODEL CONVERTER")
    print("=" * 50)
    print("Converting your trained H5 models to TFLite for mobile deployment")
    print()
    
    # Check if models directory exists
    if not os.path.exists("models"):
        print("❌ 'models' directory not found!")
        print("Please ensure your trained H5 models are in the 'models/' directory:")
        print("  - models/best_image_model.h5")
        print("  - models/best_audio_model.h5")
        return
    
    # Convert models
    converted_models = convert_h5_to_tflite()
    
    if not converted_models:
        print("❌ No models were converted!")
        return
    
    # Create configuration files
    config = create_model_config()
    labels = create_labels_file()
    
    # Create deployment summary
    print("\n" + "=" * 50)
    print("🎉 CONVERSION COMPLETED!")
    print("=" * 50)
    
    print("\n📦 Created TFLite Models:")
    for model in converted_models:
        print(f"  ✅ {os.path.basename(model['tflite'])} ({model['size_mb']:.2f} MB)")
        print(f"  ✅ {os.path.basename(model['quantized'])} ({model['quantized_size_mb']:.2f} MB)")
    
    print(f"\n📁 All files saved to: tflite_models/")
    print(f"📋 Total files created: {len(os.listdir('tflite_models'))}")
    
    print("\n🔧 Next Steps:")
    print("1. Copy .tflite files to your Flutter app's assets/models/")
    print("2. Copy labels.json to assets/data/")
    print("3. Copy model_config.json to assets/data/")
    print("4. Use the models in your Flutter app!")
    
    print("\n📱 Recommended for mobile:")
    print("  - Use bird_classifier_quantized.tflite for image classification")
    print("  - Use bird_audio_model_quantized.tflite for audio classification")
    print("  - Quantized models are smaller and faster on mobile devices")

if __name__ == "__main__":
    main()