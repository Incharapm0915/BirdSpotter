import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'dart:io';
import 'dart:convert';

// Your existing BirdPrediction class (keep as is)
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
}

// NEW: Bird species information class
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

// NEW: Service to load bird information - WITH NAME NORMALIZATION FIX
class BirdInfoService {
  static Map<String, BirdSpeciesInfo>? _cachedBirdInfo;

  // Normalize bird name: remove prefix numbers, replace underscores/hyphens with spaces
  static String _normalizeName(String name) {
    // Remove leading numbers and dots (e.g., "001.Black_footed_Albatross" -> "Black_footed_Albatross")
    String cleaned = name.replaceFirst(RegExp(r'^\d+\.'), '');

    // Replace underscores and hyphens with spaces
    cleaned = cleaned.replaceAll('_', ' ').replaceAll('-', ' ');

    // Trim whitespace
    return cleaned.trim();
  }

  static Future<Map<String, BirdSpeciesInfo>> loadBirdInfo() async {
    if (_cachedBirdInfo != null) {
      return _cachedBirdInfo!;
    }

    try {
      final String jsonString = await rootBundle.loadString('assets/models/bird_species.json');
      final Map<String, dynamic> jsonData = json.decode(jsonString);

      final Map<String, BirdSpeciesInfo> birdInfo = {};

      jsonData.forEach((key, value) {
        birdInfo[key] = BirdSpeciesInfo.fromJson(value);
      });

      _cachedBirdInfo = birdInfo;
      print('✅ Loaded bird_species.json with ${birdInfo.keys.length} species');
      return birdInfo;
    } catch (e) {
      print('❌ Error loading bird info: $e');
      return {};
    }
  }

  static Future<BirdSpeciesInfo?> getBirdInfo(String birdName) async {
    print('\n========================================');
    print('🔍 getBirdInfo() called with: "$birdName"');

    final birdInfo = await loadBirdInfo();
    print('📚 Loaded ${birdInfo.keys.length} species from JSON');

    // Normalize the input name
    String normalizedInput = _normalizeName(birdName);
    print('🔄 Normalized: "$birdName" → "$normalizedInput"');

    // Try exact match first
    if (birdInfo.containsKey(normalizedInput)) {
      print('✅ MATCH FOUND (exact): "$normalizedInput"');
      final info = birdInfo[normalizedInput];
      print('📖 Scientific name: ${info?.scientificName}');
      print('========================================\n');
      return info;
    }

    // Try case-insensitive match
    print('⚠️ No exact match, trying case-insensitive...');
    for (String key in birdInfo.keys) {
      if (key.toLowerCase() == normalizedInput.toLowerCase()) {
        print('✅ MATCH FOUND (case-insensitive): "$key"');
        final info = birdInfo[key];
        print('📖 Scientific name: ${info?.scientificName}');
        print('========================================\n');
        return info;
      }
    }

    // Try partial match (contains)
    print('⚠️ No case-insensitive match, trying partial...');
    for (String key in birdInfo.keys) {
      if (key.toLowerCase().contains(normalizedInput.toLowerCase()) ||
          normalizedInput.toLowerCase().contains(key.toLowerCase())) {
        print('✅ MATCH FOUND (partial): "$key"');
        final info = birdInfo[key];
        print('📖 Scientific name: ${info?.scientificName}');
        print('========================================\n');
        return info;
      }
    }

    print('❌ NO MATCH FOUND for: "$normalizedInput"');
    print('📝 All available keys:');
    for (var i = 0; i < birdInfo.keys.length && i < 20; i++) {
      print('   ${i + 1}. "${birdInfo.keys.elementAt(i)}"');
    }
    if (birdInfo.keys.length > 20) {
      print('   ... and ${birdInfo.keys.length - 20} more');
    }
    print('========================================\n');
    return null;
  }
}

// Your existing ResultsScreen class - UPDATED
class ResultsScreen extends StatefulWidget {
  final List<BirdPrediction> predictions;
  final File? imageFile;
  final String analysisType;

  const ResultsScreen({
    Key? key,
    required this.predictions,
    this.imageFile,
    required this.analysisType,
  }) : super(key: key);

  @override
  _ResultsScreenState createState() => _ResultsScreenState();
}

class _ResultsScreenState extends State<ResultsScreen> {
  BirdSpeciesInfo? _selectedBirdInfo;
  bool _isLoadingInfo = false;

  @override
  void initState() {
    super.initState();
    if (widget.predictions.isNotEmpty) {
      _loadBirdInfo(widget.predictions.first.className);
    }
  }

  Future<void> _loadBirdInfo(String birdName) async {
    setState(() => _isLoadingInfo = true);

    try {
      final info = await BirdInfoService.getBirdInfo(birdName);
      setState(() {
        _selectedBirdInfo = info;
        _isLoadingInfo = false;
      });
    } catch (e) {
      print('Error loading bird info: $e');
      setState(() => _isLoadingInfo = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('🦅 ${widget.analysisType} Results'),
        centerTitle: true,
      ),
      body: widget.predictions.isEmpty
          ? _buildNoResultsView()
          : _buildResultsView(),
    );
  }

  Widget _buildNoResultsView() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(Icons.search_off, size: 80, color: Colors.grey),
          SizedBox(height: 16),
          Text(
            'No birds detected',
            style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold),
          ),
          SizedBox(height: 8),
          Text(
            'Try a different image or audio',
            style: TextStyle(color: Colors.grey),
          ),
        ],
      ),
    );
  }

  Widget _buildResultsView() {
    return SingleChildScrollView(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // Image preview
          if (widget.imageFile != null) _buildImagePreview(),

          // Top prediction - UPDATED to show normalized name
          _buildTopPredictionCard(),

          // Bird information (NEW)
          if (_selectedBirdInfo != null) _buildBirdDetails(),

          // Loading indicator
          if (_isLoadingInfo && _selectedBirdInfo == null)
            Padding(
              padding: EdgeInsets.all(20),
              child: Center(child: CircularProgressIndicator()),
            ),

          // Other predictions
          if (widget.predictions.length > 1) _buildOtherPredictions(),

          SizedBox(height: 20),
        ],
      ),
    );
  }

  Widget _buildImagePreview() {
    return Container(
      height: 250,
      decoration: BoxDecoration(
        image: DecorationImage(
          image: FileImage(widget.imageFile!),
          fit: BoxFit.cover,
        ),
      ),
    );
  }

  Widget _buildTopPredictionCard() {
    final topPrediction = widget.predictions.first;
    // Normalize the display name
    final displayName = BirdInfoService._normalizeName(topPrediction.className);

    return Container(
      margin: EdgeInsets.all(16),
      padding: EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [Colors.green.shade400, Colors.green.shade600],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.green.withOpacity(0.3),
            blurRadius: 10,
            offset: Offset(0, 5),
          ),
        ],
      ),
      child: Column(
        children: [
          Text(
            '🏆 Top Match',
            style: TextStyle(
              color: Colors.white70,
              fontSize: 16,
              fontWeight: FontWeight.w500,
            ),
          ),
          SizedBox(height: 8),
          Text(
            displayName,  // Use normalized name
            style: TextStyle(
              color: Colors.white,
              fontSize: 24,
              fontWeight: FontWeight.bold,
            ),
            textAlign: TextAlign.center,
          ),
          SizedBox(height: 12),
          Container(
            padding: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            decoration: BoxDecoration(
              color: Colors.white.withOpacity(0.2),
              borderRadius: BorderRadius.circular(20),
            ),
            child: Text(
              'Confidence: ${topPrediction.confidenceText}',
              style: TextStyle(
                color: Colors.white,
                fontSize: 16,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          if (_selectedBirdInfo != null) ...[
            SizedBox(height: 12),
            Text(
              _selectedBirdInfo!.scientificName,
              style: TextStyle(
                color: Colors.white70,
                fontSize: 14,
                fontStyle: FontStyle.italic,
              ),
            ),
          ],
        ],
      ),
    );
  }

  // NEW: Build bird details section
  Widget _buildBirdDetails() {
    final info = _selectedBirdInfo!;

    return Padding(
      padding: EdgeInsets.symmetric(horizontal: 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildSectionHeader('📋 Basic Information'),
          _buildInfoCard([
            _buildInfoRow('Scientific Name', info.scientificName, italic: true),
            _buildInfoRow('Family', info.family),
            _buildInfoRow('Size', info.size),
            _buildInfoRow('Conservation', info.conservationStatus),
          ]),

          SizedBox(height: 16),
          _buildSectionHeader('🌍 Habitat & Range'),
          _buildInfoCard([
            _buildInfoRow('Habitats', info.habitat.join(', ')),
            _buildInfoRow('Range', info.range),
            _buildInfoRow('Migration', info.migration),
          ]),

          SizedBox(height: 16),
          _buildSectionHeader('🍽️ Diet & Behavior'),
          _buildInfoCard([
            _buildInfoRow('Diet', info.diet.join(', ')),
            _buildInfoRow('Nesting', info.nesting),
            _buildInfoRow('Eggs', info.eggs),
          ]),

          if (info.distinctiveFeatures.isNotEmpty) ...[
            SizedBox(height: 16),
            _buildSectionHeader('✨ Features'),
            _buildFeaturesList(info.distinctiveFeatures),
          ],

          if (info.interestingFacts.isNotEmpty) ...[
            SizedBox(height: 16),
            _buildSectionHeader('💡 Interesting Facts'),
            _buildFactsList(info.interestingFacts),
          ],
        ],
      ),
    );
  }

  Widget _buildSectionHeader(String title) {
    return Padding(
      padding: EdgeInsets.only(bottom: 8),
      child: Text(
        title,
        style: TextStyle(
          fontSize: 16,
          fontWeight: FontWeight.bold,
          color: Colors.green.shade700,
        ),
      ),
    );
  }

  Widget _buildInfoCard(List<Widget> children) {
    return Container(
      padding: EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(8),
        border: Border.all(color: Colors.grey.shade200),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: children,
      ),
    );
  }

  Widget _buildInfoRow(String label, String value, {bool italic = false}) {
    return Padding(
      padding: EdgeInsets.only(bottom: 8),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(
            width: 120,
            child: Text(
              label,
              style: TextStyle(
                fontWeight: FontWeight.w600,
                color: Colors.grey.shade700,
                fontSize: 13,
              ),
            ),
          ),
          Expanded(
            child: Text(
              value,
              style: TextStyle(
                color: Colors.black87,
                fontSize: 13,
                fontStyle: italic ? FontStyle.italic : FontStyle.normal,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFeaturesList(List<String> features) {
    return Container(
      padding: EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.green.shade50,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: features.map((feature) => Padding(
          padding: EdgeInsets.only(bottom: 6),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('• ', style: TextStyle(color: Colors.green.shade700)),
              Expanded(
                child: Text(feature, style: TextStyle(fontSize: 13)),
              ),
            ],
          ),
        )).toList(),
      ),
    );
  }

  Widget _buildFactsList(List<String> facts) {
    return Container(
      padding: EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.blue.shade50,
        borderRadius: BorderRadius.circular(8),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: facts.map((fact) => Padding(
          padding: EdgeInsets.only(bottom: 6),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('💡 ', style: TextStyle(fontSize: 14)),
              Expanded(
                child: Text(fact, style: TextStyle(fontSize: 13)),
              ),
            ],
          ),
        )).toList(),
      ),
    );
  }

  Widget _buildOtherPredictions() {
    return Padding(
      padding: EdgeInsets.symmetric(horizontal: 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          SizedBox(height: 16),
          Text(
            '🔍 Other Possible Matches',
            style: TextStyle(
              fontSize: 16,
              fontWeight: FontWeight.bold,
              color: Colors.green.shade700,
            ),
          ),
          SizedBox(height: 8),
          ...widget.predictions.skip(1).take(4).map((prediction) =>
              _buildAlternatePredictionCard(prediction)
          ),
        ],
      ),
    );
  }

  Widget _buildAlternatePredictionCard(BirdPrediction prediction) {
    // Normalize the display name
    final displayName = BirdInfoService._normalizeName(prediction.className);

    return InkWell(
      onTap: () => _loadBirdInfo(prediction.className),
      child: Container(
        margin: EdgeInsets.only(bottom: 8),
        padding: EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: Colors.grey.shade200),
        ),
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    displayName,  // Use normalized name
                    style: TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  SizedBox(height: 4),
                  Text(
                    'Confidence: ${prediction.confidenceText}',
                    style: TextStyle(
                      color: Colors.grey.shade600,
                      fontSize: 12,
                    ),
                  ),
                ],
              ),
            ),
            Icon(Icons.arrow_forward_ios, size: 14, color: Colors.grey),
          ],
        ),
      ),
    );
  }
}