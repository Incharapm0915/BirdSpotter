import 'dart:convert';
import 'dart:io';
import 'package:flutter/services.dart';
import 'package:image/image.dart' as img;
import 'package:tflite_flutter/tflite_flutter.dart';
import '../models/identification.dart';

class IndianBirdImageClassifier {
  static const String modelPath = 'assets/models/indian_bird_classifier_quantized.tflite';
  static const String labelsPath = 'assets/models/indian_bird_labels.json';

  Interpreter? _interpreter;
  List<String>? _labels;
  bool _isInitialized = false;

  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      // Load model
      _interpreter = await Interpreter.fromAsset(modelPath);
      print('✅ Indian bird model loaded successfully');

      // Load labels
      final labelsData = await rootBundle.loadString(labelsPath);
      final labelsJson = json.decode(labelsData);
      _labels = List<String>.from(labelsJson['labels']);
      print('✅ Loaded ${_labels!.length} Indian bird labels');

      _isInitialized = true;
    } catch (e) {
      print('❌ Error initializing Indian bird classifier: $e');
      rethrow;
    }
  }

  Future<List<Prediction>> classify(String imagePath) async {
    if (!_isInitialized) {
      throw Exception('Classifier not initialized. Call initialize() first.');
    }

    try {
      print('🔍 Processing image for Indian birds: $imagePath');

      // Load and decode image
      final imageFile = File(imagePath);
      final imageBytes = await imageFile.readAsBytes();
      img.Image? image = img.decodeImage(imageBytes);

      if (image == null) {
        throw Exception('Failed to decode image');
      }

      // Preprocess image
      final input = _preprocessImage(image);

      // Get output shape from model
      final outputShape = _interpreter!.getOutputTensor(0).shape;
      final numClasses = outputShape[1];
      print('✅ Model expects $numClasses classes, we have ${_labels!.length} labels');

      // Prepare output buffer
      final output = List.filled(1 * numClasses, 0.0).reshape([1, numClasses]);

      // Run inference
      _interpreter!.run(input, output);
      print('✅ Inference complete');

      // Get predictions
      final predictions = _getPredictions(output[0]);

      return predictions;
    } catch (e) {
      print('❌ Classification error: $e');
      rethrow;
    }
  }

  List<List<List<List<double>>>> _preprocessImage(img.Image image) {
    // Resize to 224x224
    final resized = img.copyResize(image, width: 224, height: 224);

    // Convert to float32 normalized [0, 1]
    final input = List.generate(
      1,
          (b) => List.generate(
        224,
            (y) => List.generate(
          224,
              (x) => List.generate(
            3,
                (c) {
              final pixel = resized.getPixel(x, y);
              if (c == 0) return pixel.r / 255.0;
              if (c == 1) return pixel.g / 255.0;
              return pixel.b / 255.0;
            },
          ),
        ),
      ),
    );

    return input;
  }

  List<Prediction> _getPredictions(List<dynamic> output) {
    // Create list of predictions with indices
    final predictions = <MapEntry<int, double>>[];
    for (int i = 0; i < output.length; i++) {
      predictions.add(MapEntry(i, output[i] as double));
    }

    // Sort by confidence (descending)
    predictions.sort((a, b) => b.value.compareTo(a.value));

    // Take top 5
    return predictions.take(5).map((entry) {
      return Prediction(
        label: _labels![entry.key],
        confidence: entry.value,
      );
    }).toList();
  }

  void dispose() {
    _interpreter?.close();
    _isInitialized = false;
  }
}