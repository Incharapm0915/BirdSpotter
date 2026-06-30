import 'package:flutter/material.dart';

class AppConstants {
  // Model paths
  static const String imageModelPath = 'assets/models/bird_classifier_quantized.tflite';
  static const String audioModelPath = 'assets/models/bird_audio_model_quantized.tflite';
  static const String labelsPath = 'assets/data/labels.json';
  static const String speciesDataPath = 'assets/data/bird_species.json';
  static const String modelConfigPath = 'assets/data/model_config.json';

  // Model specifications from your model_config.json
  static const int imageInputSize = 224;
  static const int imageInputChannels = 3;
  static const int numClasses = 226;
  static const double imageModelAccuracy = 85.97;
  static const double audioModelAccuracy = 62.5;

  // Audio specifications
  static const int audioSampleRate = 22050;
  static const int spectrogramHeight = 128;
  static const int spectrogramWidth = 128;
  static const double confidenceThreshold = 0.1;

  // ImageNet normalization from your config
  static const List<double> imagenetMean = [0.485, 0.456, 0.406];
  static const List<double> imagenetStd = [0.229, 0.224, 0.225];

  // UI Colors - Nature inspired
  static const Color primaryGreen = Color(0xFF2D5F3F);
  static const Color secondaryBlue = Color(0xFF4A90A4);
  static const Color accentEarth = Color(0xFF8B6F47);
  static const Color backgroundLight = Color(0xFFF5F9F5);
  static const Color backgroundDark = Color(0xFF1A1F1A);

  // Gradients
  static const LinearGradient primaryGradient = LinearGradient(
    colors: [Color(0xFF2D5F3F), Color(0xFF4A90A4)],
    begin: Alignment.topLeft,
    end: Alignment.bottomRight,
  );

  // Animation durations
  static const Duration shortAnimation = Duration(milliseconds: 200);
  static const Duration mediumAnimation = Duration(milliseconds: 400);
  static const Duration longAnimation = Duration(milliseconds: 600);

  // Database
  static const String dbName = 'bird_identifier.db';
  static const int dbVersion = 1;
}
