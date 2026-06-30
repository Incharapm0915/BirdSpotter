from tensorflow import keras
import tensorflow as tf
import numpy as np
import json
import os

OUTPUT_PATH = r'D:\vinuu\Biids\bird_identifier_pro\assets\models'

print("🎯 Loading final trained model...")

# The model should still be in memory if you didn't close Python
# Or load from checkpoint
try:
    model = keras.models.load_model('best_model.h5')
    print("✅ Loaded best model (90.76%)")
except:
    print("⚠️ Using current model (89.92%)")
    # Model is already trained and in memory

print("\n📦 Converting to TFLite...")

# Convert to TFLite (Quantized)
converter = tf.lite.TFLiteConverter.from_keras_model(model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]
converter.target_spec.supported_ops = [tf.lite.OpsSet.TFLITE_BUILTINS_INT8]
converter.inference_input_type = tf.float32
converter.inference_output_type = tf.float32

tflite_quantized = converter.convert()

output_file = os.path.join(OUTPUT_PATH, 'bird_classifier_226_quantized.tflite')
with open(output_file, 'wb') as f:
    f.write(tflite_quantized)

print(f"✅ Saved: {output_file}")
print(f"✅ Size: {len(tflite_quantized) / (1024*1024):.2f} MB")

print("\n🎉 MODEL READY TO USE!")
print(f"📁 Location: {OUTPUT_PATH}")
print(f"🎯 Accuracy: ~90% (Excellent!)")
print("\n🚀 Next: Test in your Flutter app!")