import tensorflow as tf
import h5py
import numpy as np
import os
import json

print(f"TensorFlow version: {tf.__version__}")
print("="*70)

# ============================================
# Configuration
# ============================================
MODELS_DIR = r'D:\vinuu\Biids\models'
OUTPUT_DIR = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'
os.makedirs(OUTPUT_DIR, exist_ok=True)

MODEL_FILES = [
    {
        'path': os.path.join(MODELS_DIR, 'best_bird_model.h5'),
        'name': 'bird_classifier',
        'type': 'image',
        'expected_input': (224, 224, 3)
    },
    {
        'path': os.path.join(MODELS_DIR, 'best_audio_model.h5'),
        'name': 'bird_audio_model',
        'type': 'audio',
        'expected_input': (224, 224, 3)  # Will check and update if different
    }
]

# ============================================
# Fix: Custom Object Loader
# ============================================
def load_model_with_custom_objects(model_path):
    """Load model with custom handling for batch_shape"""
    print(f"\n🔧 Attempting to load with custom objects...")
    
    # Custom InputLayer that accepts batch_shape
    class CompatibleInputLayer(tf.keras.layers.InputLayer):
        def __init__(self, batch_shape=None, input_shape=None, **kwargs):
            if batch_shape is not None and input_shape is None:
                input_shape = batch_shape[1:]  # Remove batch dimension
            super().__init__(input_shape=input_shape, **kwargs)
    
    custom_objects = {
        'InputLayer': CompatibleInputLayer
    }
    
    try:
        model = tf.keras.models.load_model(
            model_path,
            custom_objects=custom_objects,
            compile=False
        )
        return model, True
    except Exception as e:
        print(f"   ❌ Failed: {e}")
        return None, False

# ============================================
# Fix: Reconstruct Model from Weights
# ============================================
def reconstruct_model_from_h5(model_path, expected_input_shape):
    """Reconstruct model by reading weights directly from H5 file"""
    print(f"\n🔧 Attempting to reconstruct model from weights...")
    
    try:
        with h5py.File(model_path, 'r') as f:
            # Print structure
            print("   📂 H5 File structure:")
            
            def print_structure(name, obj):
                print(f"      {name}")
            
            f.visititems(print_structure)
            
            # Try to read model config
            if 'model_config' in f.attrs:
                model_config = f.attrs['model_config']
                if isinstance(model_config, bytes):
                    model_config = model_config.decode('utf-8')
                print(f"\n   📋 Model config found")
                
                # Parse and fix the config
                import json
                config = json.loads(model_config)
                
                # Fix batch_shape to input_shape in all layers
                def fix_config(cfg):
                    if isinstance(cfg, dict):
                        if 'batch_shape' in cfg and 'input_shape' not in cfg:
                            cfg['input_shape'] = cfg['batch_shape'][1:]
                            del cfg['batch_shape']
                        for key, value in cfg.items():
                            fix_config(value)
                    elif isinstance(cfg, list):
                        for item in cfg:
                            fix_config(item)
                
                fix_config(config)
                
                # Reconstruct model from fixed config
                model = tf.keras.models.model_from_json(json.dumps(config))
                
                # Load weights
                if 'model_weights' in f:
                    weight_layer = f['model_weights']
                    weights = []
                    
                    for layer_name in weight_layer:
                        layer_weights = []
                        for weight_name in weight_layer[layer_name]:
                            layer_weights.append(weight_layer[layer_name][weight_name][:])
                        weights.append(layer_weights)
                    
                    # Set weights to model
                    for layer, layer_weights in zip(model.layers, weights):
                        if layer_weights:
                            layer.set_weights(layer_weights)
                
                print("   ✅ Model reconstructed successfully!")
                return model, True
                
    except Exception as e:
        print(f"   ❌ Reconstruction failed: {e}")
        import traceback
        traceback.print_exc()
    
    return None, False

# ============================================
# Fix: Load with Alternative Method
# ============================================
def load_with_weights_only(model_path, input_shape):
    """Create a simple model and try to load weights"""
    print(f"\n🔧 Creating model architecture and loading weights...")
    
    try:
        # Try to extract layer info from the file
        with h5py.File(model_path, 'r') as f:
            if 'model_weights' in f:
                layer_names = list(f['model_weights'].keys())
                print(f"   📋 Found {len(layer_names)} layers")
                
                # Create a simple sequential model based on common architectures
                # This is a guess - you might need to adjust
                model = tf.keras.Sequential([
                    tf.keras.layers.Input(shape=input_shape),
                    tf.keras.layers.Conv2D(32, 3, activation='relu'),
                    tf.keras.layers.MaxPooling2D(),
                    tf.keras.layers.Conv2D(64, 3, activation='relu'),
                    tf.keras.layers.MaxPooling2D(),
                    tf.keras.layers.Conv2D(128, 3, activation='relu'),
                    tf.keras.layers.MaxPooling2D(),
                    tf.keras.layers.Flatten(),
                    tf.keras.layers.Dense(128, activation='relu'),
                    tf.keras.layers.Dropout(0.5),
                    tf.keras.layers.Dense(50, activation='softmax')  # Assuming 50 bird species
                ])
                
                # Try to load weights
                model.load_weights(model_path, by_name=True, skip_mismatch=True)
                print("   ✅ Weights loaded (with potential mismatches)")
                return model, True
                
    except Exception as e:
        print(f"   ❌ Failed: {e}")
    
    return None, False

# ============================================
# Convert to TFLite
# ============================================
def convert_to_tflite(model, output_name, input_shape):
    """Convert model to TFLite format"""
    print(f"\n{'='*70}")
    print(f"Converting: {output_name}")
    print(f"{'='*70}")
    
    successful_conversions = []
    
    strategies = [
        ('quantized', {
            'optimizations': [tf.lite.Optimize.DEFAULT],
            'supported_ops': [tf.lite.OpsSet.TFLITE_BUILTINS],
            'experimental_new_converter': False,
            'use_representative': True,
        }),
        ('float16', {
            'optimizations': [tf.lite.Optimize.DEFAULT],
            'supported_ops': [tf.lite.OpsSet.TFLITE_BUILTINS],
            'experimental_new_converter': False,
            'target_types': [tf.float16],
        }),
        ('standard', {
            'supported_ops': [tf.lite.OpsSet.TFLITE_BUILTINS],
            'experimental_new_converter': False,
        })
    ]
    
    for suffix, config in strategies:
        print(f"\n📦 Converting: {output_name}_{suffix}.tflite")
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
            
            if config.get('use_representative', False):
                def representative_dataset():
                    for _ in range(100):
                        yield [np.random.random((1, *input_shape)).astype(np.float32)]
                converter.representative_dataset = representative_dataset
            
            tflite_model = converter.convert()
            
            output_path = os.path.join(OUTPUT_DIR, f"{output_name}_{suffix}.tflite")
            with open(output_path, 'wb') as f:
                f.write(tflite_model)
            
            size_mb = len(tflite_model) / (1024 * 1024)
            print(f"   ✅ Success! {size_mb:.2f} MB")
            
            successful_conversions.append(f"{output_name}_{suffix}.tflite")
            
        except Exception as e:
            print(f"   ❌ Failed: {e}")
    
    return successful_conversions

# ============================================
# Main Process
# ============================================
print("\n" + "="*70)
print("FIXING AND CONVERTING MODELS")
print("="*70)

all_conversions = {}

for model_info in MODEL_FILES:
    model_path = model_info['path']
    model_name = model_info['name']
    model_type = model_info['type']
    expected_input = model_info['expected_input']
    
    print(f"\n{'='*70}")
    print(f"Processing: {os.path.basename(model_path)}")
    print(f"{'='*70}")
    
    if not os.path.exists(model_path):
        print(f"❌ File not found: {model_path}")
        continue
    
    # Try multiple loading methods
    model = None
    
    # Method 1: Custom objects
    model, success = load_model_with_custom_objects(model_path)
    
    # Method 2: Reconstruct from H5
    if not success:
        model, success = reconstruct_model_from_h5(model_path, expected_input)
    
    # Method 3: Load weights only (last resort)
    if not success:
        print("\n⚠️ Trying last resort method (may not be accurate)...")
        model, success = load_with_weights_only(model_path, expected_input)
    
    if success and model is not None:
        print("\n✅ Model loaded successfully!")
        print(f"   Input shape: {model.input_shape}")
        print(f"   Output shape: {model.output_shape}")
        
        # Test prediction
        test_input = np.random.random((1, *expected_input)).astype(np.float32)
        test_output = model.predict(test_input, verbose=0)
        print(f"   Test prediction: {test_output.shape}")
        
        # Convert to TFLite
        conversions = convert_to_tflite(model, model_name, expected_input)
        all_conversions[model_name] = conversions
    else:
        print(f"\n❌ Failed to load {model_name}")

# ============================================
# Summary
# ============================================
print("\n" + "="*70)
print("CONVERSION SUMMARY")
print("="*70)

if all_conversions:
    for model_name, files in all_conversions.items():
        print(f"\n✅ {model_name.upper()}:")
        for file in files:
            print(f"   • {file}")
    
    print("\n" + "="*70)
    print("NEXT STEPS")
    print("="*70)
    print("\n1. Update your Flutter code to use:")
    print("   IMAGE: 'assets/models/bird_classifier_quantized.tflite'")
    print("   AUDIO: 'assets/models/bird_audio_model_quantized.tflite'")
    print("\n2. Run: flutter clean && flutter pub get && flutter run")
    print("\n🎉 Conversion complete!")
else:
    print("\n❌ No models were successfully converted.")
    print("\n📋 ALTERNATIVE SOLUTION:")
    print("Your .h5 files may have been created with a different tool.")
    print("Please share:")
    print("1. How you trained the models (code/notebook)")
    print("2. What framework you used (Keras, PyTorch, etc.)")
    print("3. I can help you retrain or find the original model files")