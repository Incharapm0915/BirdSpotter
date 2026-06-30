import tensorflow as tf
import numpy as np
import json

# Test the quantized model
interpreter = tf.lite.Interpreter(
    model_path=r'D:\vinuu\Biids\bird_identifier_pro\assets\models\bird_classifier_quantized.tflite'
)
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

print("Model Details:")
print(f"Input shape: {input_details[0]['shape']}")
print(f"Output shape: {output_details[0]['shape']}")

# Test with random image
test_image = np.random.random((1, 224, 224, 3)).astype(np.float32)
interpreter.set_tensor(input_details[0]['index'], test_image)
interpreter.invoke()
predictions = interpreter.get_tensor(output_details[0]['index'])[0]

print(f"\nTop 5 predictions:")
top_5 = np.argsort(predictions)[-5:][::-1]
for idx in top_5:
    print(f"  Class {idx}: {predictions[idx]*100:.2f}%")