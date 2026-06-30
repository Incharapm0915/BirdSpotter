class BirdSpecies {
  final int id;
  final String commonName;
  final String scientificName;
  final String family;
  final String habitat;
  final String geographicRange;
  final String physicalDescription;
  final String conservationStatus;
  final String? imageUrl;

  BirdSpecies({
    required this.id,
    required this.commonName,
    required this.scientificName,
    required this.family,
    required this.habitat,
    required this.geographicRange,
    required this.physicalDescription,
    required this.conservationStatus,
    this.imageUrl,
  });

  factory BirdSpecies.fromJson(Map<String, dynamic> json) => BirdSpecies(
    id: json['id'],
    commonName: json['common_name'],
    scientificName: json['scientific_name'],
    family: json['family'] ?? 'Unknown',
    habitat: json['habitat'] ?? 'Various habitats',
    geographicRange: json['geographic_range'] ?? 'North America',
    physicalDescription: json['physical_description'] ?? 'No description available',
    conservationStatus: json['conservation_status'] ?? 'Least Concern',
    imageUrl: json['image_url'],
  );
}
