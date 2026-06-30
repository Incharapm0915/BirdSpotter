import 'dart:io';
import 'dart:math';
import 'dart:typed_data';
import 'package:flutter/services.dart';
import 'package:tflite_flutter/tflite_flutter.dart';

class BirdAudioClassifier {
  Interpreter? _interpreter;
  List<String>? _labels;

  static const String modelPath = 'assets/models/bird_audio_model.tflite';
  static const int sampleRate = 22050;
  static const int spectrogramHeight = 128;
  static const int spectrogramWidth = 128;

  Future<void> initialize() async {
    try {
      _interpreter = await Interpreter.fromAsset(modelPath);
      await _loadLabels();
      print('✅ Audio classifier initialized');
    } catch (e) {
      print('❌ Audio classifier error: $e');
      throw Exception('Failed to initialize audio classifier');
    }
  }

  Future<void> _loadLabels() async {
    final labelsData = await rootBundle.loadString('assets/data/labels.json');
    final Map<String, dynamic> labelsJson = json.decode(labelsData);
    _labels = List<String>.from(labelsJson['labels']);
  }

  Future<List<BirdPrediction>> classifyAudio(String audioPath) async {
    if (_interpreter == null || _labels == null) {
      throw Exception('Audio classifier not initialized');
    }

    try {
      // Convert audio to spectrogram
      final spectrogram = await _audioToSpectrogram(audioPath);

      // Prepare input tensor
      final input = _prepareSpectrogramInput(spectrogram);

      // Run inference
      final output = List.filled(_labels!.length, 0.0).reshape([1, _labels!.length]);
      _interpreter!.run(input, output);

      return _processAudioResults(output[0]);
    } catch (e) {
      print('❌ Audio classification error: $e');
      throw Exception('Audio classification failed');
    }
  }

  Future<List<List<double>>> _audioToSpectrogram(String audioPath) async {
    // This is a simplified version - in production, use FFT libraries
    // For demo purposes, generating dummy spectrogram
    final random = Random();
    return List.generate(spectrogramHeight, (i) =>
        List.generate(spectrogramWidth, (j) => random.nextDouble())
    );
  }

  List<List<List<List<double>>>> _prepareSpectrogramInput(List<List<double>> spectrogram) {
    return [
      List.generate(spectrogramHeight, (i) =>
          List.generate(spectrogramWidth, (j) => [spectrogram[i][j]])
      )
    ];
  }

  List<BirdPrediction> _processAudioResults(List<double> output) {
    final predictions = <BirdPrediction>[];

    for (int i = 0; i < output.length; i++) {
      if (output[i] >= 0.1) {
        predictions.add(BirdPrediction(
          className: _labels![i],
          confidence: output[i],
          classIndex: i,
          isAudioPrediction: true,
        ));
      }
    }

    predictions.sort((a, b) => b.confidence.compareTo(a.confidence));
    return predictions.take(5).toList();
  }

  void dispose() {
    _interpreter?.close();
  }
}