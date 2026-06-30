import 'package:flutter/services.dart';
import 'dart:convert';

/// NEW CLASS - Add this to your project
/// This is a helper class to load bird information from JSON
/// Does NOT modify any existing functionality
class BirdSpeciesInfo {
  final String scientificName;
  final String family;
  final List<String> habitat;
  final List<String> diet;
  final String size;
  final String migration;
  final String conservationStatus;
  final List<String> distinctiveFeatures;
  final String callDescription;
  final String nesting;
  final String eggs;
  final String range;
  final List<String> interestingFacts;

  BirdSpeciesInfo({
    required this.scientificName,
    required this.family,
    required this.habitat,
    required this.diet,
    required this.size,
    required this.migration,
    required this.conservationStatus,
    required this.distinctiveFeatures,
    required this.callDescription,
    required this.nesting,
    required this.eggs,
    required this.range,
    required this.interestingFacts,
  });

  factory BirdSpeciesInfo.fromJson(Map<String, dynamic> json) {
    return BirdSpeciesInfo(
      scientificName: json['scientific_name'] ?? 'Unknown',
      family: json['family'] ?? 'Unknown',
      habitat: List<String>.from(json['habitat'] ?? ['Unknown']),
      diet: List<String>.from(json['diet'] ?? ['Unknown']),
      size: json['size'] ?? 'Unknown',
      migration: json['migration'] ?? 'Unknown',
      conservationStatus: json['conservation_status'] ?? 'Unknown',
      distinctiveFeatures: List<String>.from(json['distinctive_features'] ?? []),
      callDescription: json['call_description'] ?? 'Unknown',
      nesting: json['nesting'] ?? 'Unknown',
      eggs: json['eggs'] ?? 'Unknown',
      range: json['range'] ?? 'Unknown',
      interestingFacts: List<String>.from(json['interesting_facts'] ?? []),
    );
  }
}

/// NEW SERVICE - Add this to your project
/// Loads bird information from JSON file
/// Cache the data for performance
class BirdInfoService {
  static Map<String, BirdSpeciesInfo>? _cachedBirdInfo;

  /// Load all bird information from JSON file
  static Future<Map<String, BirdSpeciesInfo>> loadBirdInfo() async {
    if (_cachedBirdInfo != null) {
      return _cachedBirdInfo!;
    }

    try {
      final String jsonString = await rootBundle.loadString('assets/data/bird_species.json');
      final Map<String, dynamic> jsonData = json.decode(jsonString);

      final Map<String, BirdSpeciesInfo> birdInfo = {};

      jsonData.forEach((key, value) {
        birdInfo[key] = BirdSpeciesInfo.fromJson(value);
      });

      _cachedBirdInfo = birdInfo;
      return birdInfo;
    } catch (e) {
      print('Error loading bird info: $e');
      return {};
    }
  }

  /// Get information for a specific bird
  static Future<BirdSpeciesInfo?> getBirdInfo(String birdName) async {
    final birdInfo = await loadBirdInfo();
    return birdInfo[birdName];
  }

  /// Clear the cache (useful for testing)
  static void clearCache() {
    _cachedBirdInfo = null;
  }
}