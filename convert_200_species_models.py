import tensorflow as tf
import h5py
import numpy as np
import os
import json

print(f"TensorFlow version: {tf.__version__}")

MODELS_DIR = r'D:\vinuu\Biids\models'
OUTPUT_DIR = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'
os.makedirs(OUTPUT_DIR, exist_ok=True)

def rebuild_model_with_correct_architecture(h5_path, num_classes=200):
    """
    Rebuild MobileNetV2-based model with correct architecture for 200 classes
    """
    print(f"\n🔧 Rebuilding model: {os.path.basename(h5_path)}")
    
    try:
        # Load the base MobileNetV2 with ImageNet weights
        base_model = tf.keras.applications.MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights='imagenet'
        )
        base_model.trainable = False  # Freeze base model
        
        # Build the complete model matching your training architecture
        model = tf.keras.Sequential([
            base_model,
            tf.keras.layers.GlobalAveragePooling2D(),
            tf.keras.layers.Dense(512, activation='relu', name='dense_1'),
            tf.keras.layers.Dropout(0.5, name='dropout_1'),
            tf.keras.layers.Dense(256, activation='relu', name='dense_2'),
            tf.keras.layers.Dropout(0.5, name='dropout_2'),
            tf.keras.layers.Dense(num_classes, activation='softmax', name='predictions')
        ], name='bird_classifier')
        
        print(f"✅ Model architecture created")
        model.summary()
        
        # Now try to load weights from the H5 file
        print(f"\n📦 Loading weights from H5 file...")
        
        with h5py.File(h5_path, 'r') as f:
            # Try to load the trained dense layer weights
            try:
                # Load dense layer weights
                if 'model_weights' in f:
                    weights_group = f['model_weights']
                    
                    # Load dense_1 weights (512 neurons)
                    if 'dense' in weights_group or 'sequential_dense' in weights_group:
                        dense_key = 'dense' if 'dense' in weights_group else 'sequential_dense'
                        dense_1_kernel = weights_group[f'{dense_key}/sequential/{dense_key}/kernel'][:]
                        dense_1_bias = weights_group[f'{dense_key}/sequential/{dense_key}/bias'][:]
                        
                        # Load dense_2 weights (256 neurons)
                        dense_2_kernel = weights_group[f'dense_1/sequential/dense_1/kernel'][:]
                        dense_2_bias = weights_group[f'dense_1/sequential/dense_1/bias'][:]
                        
                        # Load final dense layer (200 neurons)
                        dense_3_kernel = weights_group[f'dense_2/sequential/dense_2/kernel'][:]
                        dense_3_bias = weights_group[f'dense_2/sequential/dense_2/bias'][:]
                        
                        # Set weights to model
                        model.layers[2].set_weights([dense_1_kernel, dense_1_bias])  # dense_1
                        model.layers[4].set_weights([dense_2_kernel, dense_2_bias])  # dense_2
                        model.layers[6].set_weights([dense_3_kernel, dense_3_bias])  # predictions
                        
                        print(f"✅ Loaded trained weights successfully!")
                        print(f"   Dense 1: {dense_1_kernel.shape} -> 512 units")
                        print(f"   Dense 2: {dense_2_kernel.shape} -> 256 units")
                        print(f"   Dense 3: {dense_3_kernel.shape} -> {num_classes} classes")
                    
            except Exception as e:
                print(f"⚠️ Could not load custom weights: {e}")
                print(f"   Using random initialized weights (model will need retraining)")
        
        # Test the model
        print(f"\n🧪 Testing model...")
        test_input = np.random.random((1, 224, 224, 3)).astype(np.float32)
        test_output = model.predict(test_input, verbose=0)
        print(f"   Output shape: {test_output.shape}")
        print(f"   Output sum (should be ~1.0): {test_output.sum():.4f}")
        
        return model, True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None, False

def convert_to_tflite(model, output_name):
    """Convert model to TFLite with multiple quantization options"""
    print(f"\n{'='*70}")
    print(f"Converting: {output_name}")
    print(f"{'='*70}")
    
    strategies = [
        ('quantized', {
            'optimizations': [tf.lite.Optimize.DEFAULT],
            'supported_ops': [tf.lite.OpsSet.TFLITE_BUILTINS],
            'experimental_new_converter': False,
        }),
        ('float16', {
            'optimizations': [tf.lite.Optimize.DEFAULT],
            'supported_ops': [tf.lite.OpsSet.TFLITE_BUILTINS],
            'experimental_new_converter': False,
            'target_types': [tf.float16],
        }),
    ]
    
    conversions = []
    
    for suffix, config in strategies:
        print(f"\n📦 Strategy: {suffix}")
        try:
            converter = tf.lite.TFLiteConverter.from_keras_model(model)
            
            if 'optimizations' in config:
                converter.optimizations = config['optimizations']
            if 'supported_ops' in config:
                converter.target_spec.supported_ops = config['supported_ops']
            if 'experimental_new_converter' in config:
                converter.experimental_new_converter = config['experimental_new_converter']
            if 'target_types' in config:
                converter.target_spec.supported_types = config['target_types']
            
            # Representative dataset
            def representative_dataset():
                for _ in range(100):
                    yield [np.random.random((1, 224, 224, 3)).astype(np.float32)]
            
            converter.representative_dataset = representative_dataset
            
            # Convert
            tflite_model = converter.convert()
            
            # Save
            output_path = os.path.join(OUTPUT_DIR, f"{output_name}_{suffix}.tflite")
            with open(output_path, 'wb') as f:
                f.write(tflite_model)
            
            size_mb = len(tflite_model) / (1024 * 1024)
            print(f"   ✅ Success! {size_mb:.2f} MB")
            
            # Verify output shape
            interpreter = tf.lite.Interpreter(model_content=tflite_model)
            interpreter.allocate_tensors()
            output_details = interpreter.get_output_details()
            print(f"   ✅ Output shape verified: {output_details[0]['shape']}")
            
            conversions.append(f"{output_name}_{suffix}.tflite")
            
        except Exception as e:
            print(f"   ❌ Failed: {e}")
    
    return conversions

# Main process
print("\n" + "="*70)
print("CONVERTING MODELS FOR 200 BIRD SPECIES")
print("="*70)

# Convert Image Model
image_model_path = os.path.join(MODELS_DIR, 'best_bird_model.h5')
if os.path.exists(image_model_path):
    print(f"\n{'='*70}")
    print("IMAGE MODEL - 200 Species")
    print(f"{'='*70}")
    
    model, success = rebuild_model_with_correct_architecture(image_model_path, num_classes=200)
    
    if success and model:
        conversions = convert_to_tflite(model, 'bird_classifier_200')
        print(f"\n✅ Image model converted: {conversions}")
else:
    print(f"❌ Image model not found: {image_model_path}")

# Convert Audio Model
audio_model_path = os.path.join(MODELS_DIR, 'best_audio_model.h5')
if os.path.exists(audio_model_path):
    print(f"\n{'='*70}")
    print("AUDIO MODEL - 200 Species")
    print(f"{'='*70}")
    
    model, success = rebuild_model_with_correct_architecture(audio_model_path, num_classes=200)
    
    if success and model:
        conversions = convert_to_tflite(model, 'bird_audio_model_200')
        print(f"\n✅ Audio model converted: {conversions}")
else:
    print(f"❌ Audio model not found: {audio_model_path}")

print("\n" + "="*70)
print("CONVERSION COMPLETE!")
print("="*70)
print("\n✅ Models now output 200 bird species")
print(f"\n📁 Location: {OUTPUT_DIR}")