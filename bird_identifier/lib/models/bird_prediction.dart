class BirdPrediction {
  final String speciesName;
  final String scientificName;
  final double confidence;
  final int classIndex;
  final DateTime timestamp;
  final String? imagePath;
  final String? audioPath;

  BirdPrediction({
    required this.speciesName,
    required this.scientificName,
    required this.confidence,
    required this.classIndex,
    required this.timestamp,
    this.imagePath,
    this.audioPath,
  });

  Map<String, dynamic> toJson() => {
    'speciesName': speciesName,
    'scientificName': scientificName,
    'confidence': confidence,
    'classIndex': classIndex,
    'timestamp': timestamp.toIso8601String(),
    'imagePath': imagePath,
    'audioPath': audioPath,
  };

  factory BirdPrediction.fromJson(Map<String, dynamic> json) =>
      BirdPrediction(
        speciesName: json['speciesName'],
        scientificName: json['scientificName'],
        confidence: json['confidence'],
        classIndex: json['classIndex'],
        timestamp: DateTime.parse(json['timestamp']),
        imagePath: json['imagePath'],
        audioPath: json['audioPath'],
      );
}
