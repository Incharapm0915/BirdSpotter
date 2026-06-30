import 'dart:typed_data';
import 'dart:io';
import 'dart:math';
import 'package:flutter/services.dart';
import 'package:tflite_flutter/tflite_flutter.dart';
import '../models/bird_prediction.dart';
import '../utils/constants.dart';
import 'dart:convert';

class AudioClassifierService {
  Interpreter? _interpreter;
  List<String>? _labels;
  bool _isInitialized = false;

  Future<void> initialize() async {
    if (_isInitialized) return;

    try {
      _interpreter = await Interpreter.fromAsset(
        'assets/models/bird_audio_model_quantized.tflite',
        options: InterpreterOptions()..threads = 4,
      );


      final labelsData = await rootBundle.loadString(AppConstants.labelsPath);
      final labelsJson = json.decode(labelsData);
      _labels = List<String>.from(labelsJson['labels']);

      _isInitialized = true;
      print('Audio classifier initialized successfully');
    } catch (e) {
      print('Error initializing audio classifier: $e');
      rethrow;
    }
  }

  Future<List<BirdPrediction>> classifyAudio(String audioPath) async {
    if (!_isInitialized) {
      await initialize();
    }

    try {
      // Convert audio to mel-spectrogram
      final spectrogram = await _audioToSpectrogram(audioPath);

      // Run inference
      final output = List.filled(1 * _labels!.length, 0.0).reshape([1, _labels!.length]);
      _interpreter!.run(spectrogram, output);

      final predictions = output[0] as List<double>;
      final topPredictions = _getTopPredictions(predictions, 5);

      return topPredictions.map((pred) {
        return BirdPrediction(
          speciesName: _labels![pred['index']],
          scientificName: _getScientificName(pred['index']),
          confidence: pred['confidence'],
          classIndex: pred['index'],
          timestamp: DateTime.now(),
          audioPath: audioPath,
        );
      }).toList();
    } catch (e) {
      print('Error classifying audio: $e');
      rethrow;
    }
  }

  Future<Float32List> _audioToSpectrogram(String audioPath) async {
    // This is a simplified version
    // In production, you'd use FFT and mel-filterbank processing
    // For now, creating placeholder with correct shape
    const int nMels = 128;
    const int spectrogramWidth = 128;

    final spectrogram = Float32List(1 * nMels * spectrogramWidth);

    // TODO: Implement actual audio processing with FFT
    // You can use packages like fftea for FFT operations

    return spectrogram;
  }

  List<Map<String, dynamic>> _getTopPredictions(List<double> predictions, int topK) {
    final indexed = predictions.asMap().entries.map((e) => {
      'index': e.key,
      'confidence': e.value,
    }).toList();

    indexed.sort((a, b) => (b['confidence'] as double).compareTo(a['confidence'] as double));

    return indexed.take(topK).where((pred) =>
    (pred['confidence'] as double) >= AppConstants.confidenceThreshold
    ).toList();
  }

  String _getScientificName(int index) {
    return 'Species $index';
  }

  void dispose() {
    _interpreter?.close();
    _isInitialized = false;
  }
}
