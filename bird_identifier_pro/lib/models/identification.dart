class Identification {
  final int? id;
  final String species;
  final double confidence;
  final String type; // 'image' or 'audio'
  final String mediaPath;
  final double? latitude;
  final double? longitude;
  final String? location;
  final DateTime timestamp;
  final String? notes;

  Identification({
    this.id,
    required this.species,
    required this.confidence,
    required this.type,
    required this.mediaPath,
    this.latitude,
    this.longitude,
    this.location,
    required this.timestamp,
    this.notes,
  });

  Map<String, dynamic> toMap() {
    return {
      'id': id,
      'species': species,
      'confidence': confidence,
      'type': type,
      'media_path': mediaPath,
      'latitude': latitude,
      'longitude': longitude,
      'location': location,
      'timestamp': timestamp.toIso8601String(),
      'notes': notes,
    };
  }

  factory Identification.fromMap(Map<String, dynamic> map) {
    return Identification(
      id: map['id'] as int?,
      species: map['species'] as String,
      confidence: map['confidence'] as double,
      type: map['type'] as String,
      mediaPath: map['media_path'] as String,
      latitude: map['latitude'] as double?,
      longitude: map['longitude'] as double?,
      location: map['location'] as String?,
      timestamp: DateTime.parse(map['timestamp'] as String),
      notes: map['notes'] as String?,
    );
  }
}

class Prediction {
  final String label;
  final double confidence;

  Prediction({
    required this.label,
    required this.confidence,
  });

  @override
  String toString() => '$label (${(confidence * 100).toStringAsFixed(1)}%)';
}