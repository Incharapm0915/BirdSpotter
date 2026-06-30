import 'dart:typed_data';
import 'dart:io';
import 'package:flutter/services.dart';
import 'package:image/image.dart' as img;
import 'package:tflite_flutter/tflite_flutter.dart';
import '../models/bird_prediction.dart';
import '../utils/constants.dart';
import 'dart:convert';

class ImageClassifierService {
  Interpreter? _interpreter;
  List<String>? _labels;
  Map<String, dynamic>? _speciesData;
  bool _isInitialized = false;

  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      print('Loading TFLite model...');

      // Load the model with proper options
      final interpreterOptions = InterpreterOptions()
        ..threads = 4;

      // Try to use GPU delegate on Android
      if (Platform.isAndroid) {
        interpreterOptions.addDelegate(GpuDelegateV2());
      }

      // Load model from assets
      _interpreter = await Interpreter.fromAsset(
        'assets/models/bird_classifier_quantized.tflite',  // Correct - full path
        options: interpreterOptions,
      );


      print('Model loaded successfully!');
      print('Input shape: ${_interpreter!.getInputTensor(0).shape}');
      print('Output shape: ${_interpreter!.getOutputTensor(0).shape}');

      // Load labels
      final labelsData = await rootBundle.loadString('assets/data/labels.json');
      final labelsJson = json.decode(labelsData);
      _labels = List<String>.from(labelsJson['labels'] ?? labelsJson);

      // Load species data
      try {
        final speciesData = await rootBundle.loadString('assets/data/bird_species.json');
        _speciesData = json.decode(speciesData);
      } catch (e) {
        print('Species data not found, using default: $e');
        _speciesData = {};
      }

      _isInitialized = true;
      print('Classifier initialized successfully with ${_labels!.length} species');
    } catch (e, stackTrace) {
      print('ERROR initializing classifier: $e');
      print('Stack trace: $stackTrace');
      rethrow;
    }
  }

  Future<List<BirdPrediction>> classifyImage(String imagePath) async {
    if (!_isInitialized) {
      print('Initializing classifier...');
      await initialize();
    }

    try {
      print('Loading image from: $imagePath');

      // Load and decode image
      final imageData = File(imagePath).readAsBytesSync();
      final image = img.decodeImage(imageData);

      if (image == null) {
        throw Exception('Failed to decode image');
      }

      print('Image decoded: ${image.width}x${image.height}');

      // Resize to 224x224
      final resizedImage = img.copyResize(
        image,
        width: 224,
        height: 224,
      );

      print('Image resized to 224x224');

      // Convert to input tensor with ImageNet normalization
      final input = _preprocessImage(resizedImage);

      // Prepare output buffer
      final outputShape = _interpreter!.getOutputTensor(0).shape;
      final output = List.filled(outputShape[1], 0.0).reshape([1, outputShape[1]]);

      print('Running inference...');

      // Run inference
      _interpreter!.run(input.reshape([1, 224, 224, 3]), output);

      print('Inference complete!');

      // Get predictions
      final predictions = output[0] as List<double>;

      // Get top 5 predictions
      final topPredictions = _getTopPredictions(predictions, 5);

      print('Top prediction: ${topPredictions.first}');

      return topPredictions.map((pred) {
        final speciesName = _labels![pred['index']];
        final speciesInfo = _getSpeciesInfo(speciesName);

        return BirdPrediction(
          speciesName: _formatSpeciesName(speciesName),
          scientificName: speciesInfo['scientific_name'] ?? 'Unknown',
          confidence: pred['confidence'],
          classIndex: pred['index'],
          timestamp: DateTime.now(),
          imagePath: imagePath,
        );
      }).toList();
    } catch (e, stackTrace) {
      print('ERROR classifying image: $e');
      print('Stack trace: $stackTrace');
      rethrow;
    }
  }

  Float32List _preprocessImage(img.Image image) {
    const means = [0.485, 0.456, 0.406];
    const stds = [0.229, 0.224, 0.225];

    final input = Float32List(224 * 224 * 3);
    int pixelIndex = 0;

    for (int y = 0; y < 224; y++) {
      for (int x = 0; x < 224; x++) {
        final pixel = image.getPixel(x, y);

        final r = pixel.r / 255.0;
        final g = pixel.g / 255.0;
        final b = pixel.b / 255.0;

        input[pixelIndex++] = (r - means[0]) / stds[0];
        input[pixelIndex++] = (g - means[1]) / stds[1];
        input[pixelIndex++] = (b - means[2]) / stds[2];
      }
    }

    return input;
  }

  List<Map<String, dynamic>> _getTopPredictions(List<double> predictions, int topK) {
    final indexed = predictions.asMap().entries.map((e) => {
      'index': e.key,
      'confidence': e.value,
    }).toList();

    indexed.sort((a, b) => (b['confidence'] as double).compareTo(a['confidence'] as double));

    return indexed.take(topK).where((pred) =>
    (pred['confidence'] as double) >= 0.01  // Lower threshold for testing
    ).toList();
  }

  Map<String, dynamic> _getSpeciesInfo(String labelName) {
    if (_speciesData == null || _speciesData!.isEmpty) return {};

    final formattedName = _formatSpeciesName(labelName);
    if (_speciesData!.containsKey(formattedName)) {
      return _speciesData![formattedName];
    }

    return {
      'scientific_name': labelName.toLowerCase().replaceAll(' ', '_'),
      'family': 'Unknown',
    };
  }

  String _formatSpeciesName(String label) {
    String cleaned = label.replaceFirst(RegExp(r'^\d+\.'), '');
    cleaned = cleaned.replaceAll('_', ' ').replaceAll('-', ' ');
    return cleaned;
  }

  void dispose() {
    _interpreter?.close();
    _isInitialized = false;
  }
}
