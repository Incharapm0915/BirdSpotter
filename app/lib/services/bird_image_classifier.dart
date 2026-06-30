import 'dart:typed_data';
import 'dart:io';
import 'package:flutter/services.dart';
import 'package:tflite_flutter/tflite_flutter.dart';
import 'package:image/image.dart' as img;

class BirdImageClassifier {
  Interpreter? _interpreter;
  List<String>? _labels;

  static const String modelPath = 'assets/models/bird_classifier_quantized.tflite';
  static const int inputSize = 224;
  static const double confidenceThreshold = 0.1;

  Future<void> initialize() async {
    try {
      // Load TFLite model
      _interpreter = await Interpreter.fromAsset(modelPath);

      // Load labels
      await _loadLabels();

      print('✅ Image classifier initialized successfully');
    } catch (e) {
      print('❌ Error initializing image classifier: $e');
      throw Exception('Failed to initialize image classifier');
    }
  }

  Future<void> _loadLabels() async {
    final labelsData = await rootBundle.loadString('assets/data/labels.json');
    final Map<String, dynamic> labelsJson = json.decode(labelsData);
    _labels = List<String>.from(labelsJson['labels']);
  }

  Future<List<BirdPrediction>> classifyImage(File imageFile) async {
    if (_interpreter == null || _labels == null) {
      throw Exception('Classifier not initialized');
    }

    try {
      // Preprocess image
      final input = await _preprocessImage(imageFile);

      // Prepare output tensor
      final output = List.filled(_labels!.length, 0.0).reshape([1, _labels!.length]);

      // Run inference
      _interpreter!.run(input, output);

      // Process results
      return _processResults(output[0]);
    } catch (e) {
      print('❌ Classification error: $e');
      throw Exception('Image classification failed');
    }
  }

  Future<List<List<List<List<double>>>>> _preprocessImage(File imageFile) async {
    // Read and decode image
    final imageBytes = await imageFile.readAsBytes();
    final image = img.decodeImage(imageBytes);

    if (image == null) throw Exception('Failed to decode image');

    // Resize to model input size
    final resized = img.copyResize(image, width: inputSize, height: inputSize);

    // Convert to normalized tensor
    final input = List.generate(1, (batch) =>
        List.generate(inputSize, (y) =>
            List.generate(inputSize, (x) =>
            List<double>.generate(3, (c) {
              final pixel = resized.getPixel(x, y);
              double value;

              switch (c) {
                case 0: value = img.getRed(pixel) / 255.0; break;
                case 1: value = img.getGreen(pixel) / 255.0; break;
                case 2: value = img.getBlue(pixel) / 255.0; break;
                default: value = 0.0;
              }

              // ImageNet normalization
              const means = [0.485, 0.456, 0.406];
              const stds = [0.229, 0.224, 0.225];
              return (value - means[c]) / stds[c];
            })
            )
        )
    );

    return input;
  }

  List<BirdPrediction> _processResults(List<double> output) {
    final predictions = <BirdPrediction>[];

    for (int i = 0; i < output.length; i++) {
      if (output[i] >= confidenceThreshold) {
        predictions.add(BirdPrediction(
          className: _labels![i],
          confidence: output[i],
          classIndex: i,
        ));
      }
    }

    // Sort by confidence
    predictions.sort((a, b) => b.confidence.compareTo(a.confidence));
    return predictions.take(5).toList();
  }

  void dispose() {
    _interpreter?.close();
  }
}