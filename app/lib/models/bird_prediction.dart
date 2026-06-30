class BirdPrediction {
  final String className;
  final double confidence;
  final int classIndex;
  final bool isAudioPrediction;

  BirdPrediction({
    required this.className,
    required this.confidence,
    required this.classIndex,
    this.isAudioPrediction = false,
  });

  String get confidenceText => '${(confidence * 100).toStringAsFixed(1)}%';

  Map<String, dynamic> toJson() => {
    'className': className,
    'confidence': confidence,
    'classIndex': classIndex,
    'isAudioPrediction': isAudioPrediction,
  };

  factory BirdPrediction.fromJson(Map<String, dynamic> json) => BirdPrediction(
    className: json['className'],
    confidence: json['confidence'],
    classIndex: json['classIndex'],
    isAudioPrediction: json['isAudioPrediction'] ?? false,
  );
}