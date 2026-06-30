class IdentificationHistory {
  final int? id;
  final String speciesName;
  final String? scientificName;
  final double confidence;
  final int classIndex;
  final DateTime timestamp;
  final String? imagePath;
  final String? audioPath;
  final double? latitude;
  final double? longitude;

  IdentificationHistory({
    this.id,
    required this.speciesName,
    this.scientificName,
    required this.confidence,
    required this.classIndex,
    required this.timestamp,
    this.imagePath,
    this.audioPath,
    this.latitude,
    this.longitude,
  });

  Map<String, dynamic> toMap() {
    return {
      'id': id,
      'species_name': speciesName,
      'scientific_name': scientificName,
      'confidence': confidence,
      'class_index': classIndex,
      'timestamp': timestamp.toIso8601String(),
      'image_path': imagePath,
      'audio_path': audioPath,
      'latitude': latitude,
      'longitude': longitude,
    };
  }

  factory IdentificationHistory.fromMap(Map<String, dynamic> map) {
    return IdentificationHistory(
      id: map['id'],
      speciesName: map['species_name'],
      scientificName: map['scientific_name'],
      confidence: map['confidence'],
      classIndex: map['class_index'],
      timestamp: DateTime.parse(map['timestamp']),
      imagePath: map['image_path'],
      audioPath: map['audio_path'],
      latitude: map['latitude'],
      longitude: map['longitude'],
    );
  }
}
