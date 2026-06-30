#!/usr/bin/env python3
"""
check_tensorflow_environment.py
Check TensorFlow version and model compatibility
"""

import os
import sys
import tensorflow as tf
import numpy as np

def check_environment():
    """Check TensorFlow environment and version."""
    print("🔍 TENSORFLOW ENVIRONMENT CHECK")
    print("=" * 60)
    
    # Version information
    print("📊 VERSION INFORMATION:")
    print(f"Python version: {sys.version}")
    print(f"TensorFlow version: {tf.__version__}")
    print(f"Keras version: {tf.keras.__version__}")
    print(f"NumPy version: {np.__version__}")
    
    # GPU check
    print("\n🖥️ GPU INFORMATION:")
    gpus = tf.config.list_physical_devices('GPU')
    if gpus:
        print(f"GPU devices found: {len(gpus)}")
        for i, gpu in enumerate(gpus):
            print(f"  GPU {i}: {gpu}")
        # Check CUDA
        print(f"CUDA built with: {tf.test.is_built_with_cuda()}")
        print(f"GPU available: {tf.test.is_gpu_available()}")
    else:
        print("No GPU devices found - will use CPU")
        print("💡 Training will be slower on CPU. Consider using Google Colab for free GPU access.")
    
    # Test model imports
    print("\n🧪 TESTING MODEL IMPORTS:")
    
    models_to_test = [
        ("MobileNetV2", lambda: tf.keras.applications.MobileNetV2(
            weights='imagenet', include_top=False, input_shape=(224, 224, 3))),
        ("ResNet50", lambda: tf.keras.applications.ResNet50(
            weights='imagenet', include_top=False, input_shape=(224, 224, 3))),
        ("VGG16", lambda: tf.keras.applications.VGG16(
            weights='imagenet', include_top=False, input_shape=(224, 224, 3))),
        ("EfficientNetB0", lambda: tf.keras.applications.EfficientNetB0(
            weights='imagenet', include_top=False, input_shape=(224, 224, 3))),
    ]
    
    working_models = []
    
    for model_name, model_fn in models_to_test:
        try:
            print(f"Testing {model_name}...", end=" ")
            model = model_fn()
            print(f"✅ OK (params: {model.count_params():,})")
            working_models.append(model_name)
            del model  # Free memory
        except Exception as e:
            print(f"❌ FAILED: {str(e)[:100]}...")
    
    # Recommendations
    print("\n💡 RECOMMENDATIONS:")
    if len(working_models) == 0:
        print("❌ No pre-trained models working! Consider:")
        print("   1. Reinstalling TensorFlow: pip install --upgrade tensorflow")
        print("   2. Using a custom CNN model instead")
    else:
        print(f"✅ Working models: {', '.join(working_models)}")
        print(f"   Recommended: MobileNetV2 (efficient and compatible)")
    
    # Test basic operations
    print("\n🧪 TESTING BASIC OPERATIONS:")
    try:
        # Create a simple model
        model = tf.keras.Sequential([
            tf.keras.layers.Input(shape=(224, 224, 3)),
            tf.keras.layers.Conv2D(32, 3, activation='relu'),
            tf.keras.layers.GlobalAveragePooling2D(),
            tf.keras.layers.Dense(10, activation='softmax')
        ])
        model.compile(optimizer='adam', loss='categorical_crossentropy')
        print("✅ Basic model creation: OK")
        
        # Test with dummy data
        dummy_data = np.random.random((2, 224, 224, 3))
        dummy_labels = np.array([[1, 0, 0, 0, 0, 0, 0, 0, 0, 0], 
                                [0, 1, 0, 0, 0, 0, 0, 0, 0, 0]])
        model.fit(dummy_data, dummy_labels, epochs=1, verbose=0)
        print("✅ Basic training: OK")
        
    except Exception as e:
        print(f"❌ Basic operations failed: {e}")
    
    return working_models

def suggest_fix():
    """Suggest fixes for common issues."""
    print("\n🔧 COMMON FIXES:")
    print("-" * 40)
    
    print("1. For EfficientNet shape mismatch:")
    print("   pip install --upgrade tensorflow keras")
    print("   # or")
    print("   pip install tensorflow==2.13.0")
    
    print("\n2. For missing models:")
    print("   pip install --upgrade tensorflow-hub")
    
    print("\n3. For GPU issues:")
    print("   # Install CUDA toolkit matching your TensorFlow version")
    print("   # Check: https://www.tensorflow.org/install/gpu")
    
    print("\n4. Complete reinstall:")
    print("   pip uninstall tensorflow keras")
    print("   pip install tensorflow keras")

if __name__ == "__main__":
    working_models = check_environment()
    
    if "EfficientNetB0" not in working_models:
        print("\n⚠️ EfficientNetB0 not working - this is why you got the error!")
        print("✅ Use the fixed training script that uses MobileNetV2 instead")
        suggest_fix()
    
    print("\n📋 NEXT STEPS:")
    print("1. Run: python complete_bird_training_pipeline_v2.py")
    print("2. This uses MobileNetV2 which is more compatible")
    print("3. If issues persist, consider using Google Colab for training")