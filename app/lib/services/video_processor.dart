import 'dart:io';
import 'package:video_player/video_player.dart';

class VideoProcessor {
  final BirdImageClassifier _imageClassifier;
  final BirdAudioClassifier _audioClassifier;

  VideoProcessor(this._imageClassifier, this._audioClassifier);

  Future<Map<String, List<BirdPrediction>>> processVideo(String videoPath) async {
    try {
      // Extract frames for image analysis
      final frames = await _extractVideoFrames(videoPath);

      // Extract audio for audio analysis
      final audioPath = await _extractAudioFromVideo(videoPath);

      // Process both modalities
      final imagePredictions = <BirdPrediction>[];
      final audioPredictions = <BirdPrediction>[];

      // Analyze key frames
      for (final frame in frames.take(5)) {
        final predictions = await _imageClassifier.classifyImage(frame);
        imagePredictions.addAll(predictions);
      }

      // Analyze audio
      if (audioPath != null) {
        final predictions = await _audioClassifier.classifyAudio(audioPath);
        audioPredictions.addAll(predictions);
      }

      return {
        'image': _aggregatePredictions(imagePredictions),
        'audio': audioPredictions,
      };
    } catch (e) {
      print('❌ Video processing error: $e');
      throw Exception('Video processing failed');
    }
  }

  Future<List<File>> _extractVideoFrames(String videoPath) async {
    // Implementation for frame extraction
    // This would typically use FFmpeg or native video processing
    // For demo, return empty list
    return [];
  }

  Future<String?> _extractAudioFromVideo(String videoPath) async {
    // Implementation for audio extraction
    // This would typically use FFmpeg
    return null;
  }

  List<BirdPrediction> _aggregatePredictions(List<BirdPrediction> predictions) {
    final Map<String, List<double>> classConfidences = {};

    for (final prediction in predictions) {
      classConfidences.putIfAbsent(prediction.className, () => []);
      classConfidences[prediction.className]!.add(prediction.confidence);
    }

    final aggregated = <BirdPrediction>[];
    classConfidences.forEach((className, confidences) {
      final avgConfidence = confidences.reduce((a, b) => a + b) / confidences.length;
      aggregated.add(BirdPrediction(
        className: className,
        confidence: avgConfidence,
        classIndex: predictions.firstWhere((p) => p.className == className).classIndex,
      ));
    });

    aggregated.sort((a, b) => b.confidence.compareTo(a.confidence));
    return aggregated;
  }
}