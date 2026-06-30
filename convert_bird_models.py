import tensorflow as tf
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

# Model files
IMAGE_MODEL = os.path.join(MODELS_DIR, 'best_bird_model.h5')
AUDIO_MODEL = os.path.join(MODELS_DIR, 'best_audio_model.h5')

# ============================================
# Helper: Check if model is corrupted
# ============================================
def check_model_health(model_path):
    """Check if a .h5 model can be loaded"""
    print(f"\n🔍 Checking model: {os.path.basename(model_path)}")
    try:
        model = tf.keras.models.load_model(model_path, compile=False)
        print(f"   ✅ Model loads successfully!")
        print(f"   📊 Input shape: {model.input_shape}")
        print(f"   📊 Output shape: {model.output_shape}")
        print(f"   📊 Total params: {model.count_params():,}")
        
        # Try a test prediction
        input_shape = model.input_shape[1:]  # Remove batch dimension
        test_input = np.random.random((1, *input_shape)).astype(np.float32)
        test_output = model.predict(test_input, verbose=0)
        print(f"   ✅ Test prediction successful! Output shape: {test_output.shape}")
        
        return True, model
    except Exception as e:
        print(f"   ❌ Model appears corrupted: {e}")
        return False, None

# ============================================
# Convert Model with Multiple Strategies
# ============================================
def convert_to_tflite(model, output_name, model_type='image'):
    """
    Convert model to TFLite with multiple fallback strategies
    """
    print(f"\n{'='*70}")
    print(f"Converting {model_type.upper()} Model: {output_name}")
    print(f"{'='*70}")
    
    strategies = [
        {
            'name': 'Quantized (Smallest, Best for Mobile)',
            'suffix': '_quantized',
            'config': {
                'optimizations': [tf.lite.Optimize.DEFAULT],
                'supported_ops': [tf.lite.OpsSet.TFLITE_BUILTINS],
                'experimental_new_converter': False,
                'use_representative_dataset': True,
            }
        },
        {
            'name': 'Float16 (Medium Size)',
            'suffix': '_float16',
            'config': {
                'optimizations': [tf.lite.Optimize.DEFAULT],
                'supported_ops': [tf.lite.OpsSet.TFLITE_BUILTINS],
                'experimental_new_converter': False,
                'target_spec_types': [tf.float16],
                'use_representative_dataset': False,
            }
        },
        {
            'name': 'Standard (Largest, Most Compatible)',
            'suffix': '_standard',
            'config': {
                'supported_ops': [tf.lite.OpsSet.TFLITE_BUILTINS],
                'experimental_new_converter': False,
                'use_representative_dataset': False,
            }
        }
    ]
    
    input_shape = model.input_shape[1:]  # Remove batch dimension
    successful_conversions = []
    
    for strategy in strategies:
        print(f"\n📦 Strategy: {strategy['name']}")
        try:
            # Create converter
            converter = tf.lite.TFLiteConverter.from_keras_model(model)
            
            # Apply configuration
            config = strategy['config']
            
            if 'optimizations' in config:
                converter.optimizations = config['optimizations']
            
            if 'supported_ops' in config:
                converter.target_spec.supported_ops = config['supported_ops']
            
            if 'experimental_new_converter' in config:
                converter.experimental_new_converter = config['experimental_new_converter']
            
            if 'target_spec_types' in config:
                converter.target_spec.supported_types = config['target_spec_types']
            
            # Representative dataset for quantization
            if config.get('use_representative_dataset', False):
                def representative_dataset():
                    for _ in range(100):
                        data = np.random.random((1, *input_shape)).astype(np.float32)
                        yield [data]
                converter.representative_dataset = representative_dataset
            
            # Convert
            print("   🔄 Converting...")
            tflite_model = converter.convert()
            
            # Save
            output_filename = f"{output_name}{strategy['suffix']}.tflite"
            output_path = os.path.join(OUTPUT_DIR, output_filename)
            with open(output_path, 'wb') as f:
                f.write(tflite_model)
            
            size_mb = len(tflite_model) / (1024 * 1024)
            print(f"   ✅ Success! Size: {size_mb:.2f} MB")
            print(f"   📁 Saved to: {output_filename}")
            
            # Verify the model
            interpreter = tf.lite.Interpreter(model_content=tflite_model)
            interpreter.allocate_tensors()
            
            # Test inference
            input_details = interpreter.get_input_details()
            output_details = interpreter.get_output_details()
            
            test_input = np.random.random((1, *input_shape)).astype(np.float32)
            interpreter.set_tensor(input_details[0]['index'], test_input)
            interpreter.invoke()
            output = interpreter.get_tensor(output_details[0]['index'])
            
            print(f"   ✅ Verification passed! Output shape: {output.shape}")
            
            successful_conversions.append({
                'name': strategy['name'],
                'file': output_filename,
                'size_mb': size_mb,
                'path': output_path
            })
            
        except Exception as e:
            print(f"   ❌ Failed: {e}")
    
    return successful_conversions

# ============================================
# Main Conversion Process
# ============================================
print("\n" + "="*70)
print("STEP 1: CHECKING MODEL HEALTH")
print("="*70)

# Check image model
image_ok, image_model = check_model_health(IMAGE_MODEL)
audio_ok, audio_model = check_model_health(AUDIO_MODEL)

if not image_ok and not audio_ok:
    print("\n❌ Both models appear corrupted. Please check your training files.")
    exit(1)

# Convert Image Model
if image_ok:
    print("\n" + "="*70)
    print("STEP 2: CONVERTING IMAGE MODEL")
    print("="*70)
    image_conversions = convert_to_tflite(image_model, 'bird_classifier', 'image')
else:
    print("\n⚠️ Skipping image model conversion (corrupted)")
    image_conversions = []

# Convert Audio Model
if audio_ok:
    print("\n" + "="*70)
    print("STEP 3: CONVERTING AUDIO MODEL")
    print("="*70)
    audio_conversions = convert_to_tflite(audio_model, 'bird_audio_model', 'audio')
else:
    print("\n⚠️ Skipping audio model conversion (corrupted)")
    audio_conversions = []

# ============================================
# Summary and Recommendations
# ============================================
print("\n" + "="*70)
print("CONVERSION SUMMARY")
print("="*70)

if image_conversions:
    print("\n📸 IMAGE MODEL - Available versions:")
    for conv in image_conversions:
        print(f"   • {conv['name']}: {conv['file']} ({conv['size_mb']:.2f} MB)")

if audio_conversions:
    print("\n🔊 AUDIO MODEL - Available versions:")
    for conv in audio_conversions:
        print(f"   • {conv['name']}: {conv['file']} ({conv['size_mb']:.2f} MB)")

print("\n" + "="*70)
print("RECOMMENDATIONS")
print("="*70)
print("\n✅ Use the QUANTIZED versions for production:")
print("   • Smallest file size")
print("   • Fastest inference")
print("   • Best for mobile devices")
print("\nℹ️ If quantized doesn't work, try FLOAT16 or STANDARD")

print("\n" + "="*70)
print("NEXT STEPS")
print("="*70)
print("\n1. Update your Flutter code to use:")
print("   IMAGE: 'assets/models/bird_classifier_quantized.tflite'")
print("   AUDIO: 'assets/models/bird_audio_model_quantized.tflite'")
print("\n2. Update pubspec.yaml to include these files")
print("\n3. Run: flutter clean && flutter pub get && flutter run")

# Create a recommendations file
recommendations = {
    'image_models': image_conversions,
    'audio_models': audio_conversions,
    'recommended': {
        'image': 'bird_classifier_quantized.tflite' if image_conversions else None,
        'audio': 'bird_audio_model_quantized.tflite' if audio_conversions else None
    }
}

with open(os.path.join(OUTPUT_DIR, 'conversion_report.json'), 'w') as f:
    json.dump(recommendations, f, indent=2)

print(f"\n📄 Detailed report saved to: {OUTPUT_DIR}\\conversion_report.json")
print("\n🎉 Conversion complete!")