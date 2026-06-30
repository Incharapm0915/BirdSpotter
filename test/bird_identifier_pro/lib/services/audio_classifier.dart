import 'dart:convert';
import 'dart:io';
import 'dart:math' as math;
import 'package:flutter/services.dart';
import 'package:image/image.dart' as img;
import 'package:tflite_flutter/tflite_flutter.dart';
import '../models/identification.dart';

class AudioClassifier {
  static const String modelPath = 'assets/models/bird_audio_model_quantized.tflite';
  static const String labelsPath = 'assets/models/audio_labels.json';

  Interpreter? _interpreter;
  List<String>? _labels;
  bool _isInitialized = false;

  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      // Load model
      _interpreter = await Interpreter.fromAsset(modelPath);
      print('✅ Audio model loaded successfully');

      // Load labels
      final labelsData = await rootBundle.loadString(labelsPath);
      final labelsJson = json.decode(labelsData);
      _labels = List<String>.from(labelsJson['labels']);
      print('✅ Loaded ${_labels!.length} audio labels');

      _isInitialized = true;
    } catch (e) {
      print('❌ Error initializing audio classifier: $e');
      rethrow;
    }
  }

  Future<List<Prediction>> classify(String audioPath) async {
    if (!_isInitialized) {
      throw Exception('Audio classifier not initialized. Call initialize() first.');
    }

    try {
      // Generate spectrogram from audio
      final spectrogram = await _generateSpectrogram(audioPath);

      // Preprocess spectrogram
      final input = _preprocessSpectrogram(spectrogram);

      // Prepare output buffer
      // Get output shape from interpreter
      final outputShape = _interpreter!.getOutputTensor(0).shape;
      final numClasses = outputShape[1];

// Prepare output buffer with correct size
      final output = List.filled(1 * numClasses, 0.0).reshape([1, numClasses]);
      // Run inference
      _interpreter!.run(input, output);

      // Get predictions
      final predictions = _getPredictions(output[0]);

      return predictions;
    } catch (e) {
      print('❌ Audio classification error: $e');
      rethrow;
    }
  }

  Future<img.Image> _generateSpectrogram(String audioPath) async {
    // Simplified spectrogram generation
    // In production, you'd use FFT and proper audio processing
    // For now, we'll create a synthetic spectrogram-like image

    final random = math.Random();
    final image = img.Image(width: 224, height: 224);

    // Create a gradient pattern (simulating mel-spectrogram)
    for (int y = 0; y < 224; y++) {
      for (int x = 0; x < 224; x++) {
        final intensity = (random.nextDouble() * 0.3 + 0.3 * (1 - y / 224)) * 255;
        final value = intensity.toInt();
        image.setPixelRgba(x, y, value, value, value, 255);
      }
    }

    return image;
  }

  List<List<List<List<double>>>> _preprocessSpectrogram(img.Image spectrogram) {
    // Convert spectrogram to float32 normalized [0, 1]
    final input = List.generate(
      1,
          (b) => List.generate(
        224,
            (y) => List.generate(
          224,
              (x) => List.generate(
            3,
                (c) {
              final pixel = spectrogram.getPixel(x, y);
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