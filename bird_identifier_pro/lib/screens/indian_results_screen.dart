import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'dart:io';
import 'dart:convert';
import 'package:flutter_animate/flutter_animate.dart';

// Indian Bird Prediction class
class IndianBirdPrediction {
  final String className;
  final double confidence;
  final int classIndex;
  final bool isAudioPrediction;

  IndianBirdPrediction({
    required this.className,
    required this.confidence,
    required this.classIndex,
    this.isAudioPrediction = false,
  });

  String get confidenceText => '${(confidence * 100).toStringAsFixed(1)}%';
}

// Indian Results Screen
class IndianResultsScreen extends StatefulWidget {
  final List<IndianBirdPrediction> predictions;
  final File? imageFile;
  final String analysisType;

  const IndianResultsScreen({
    Key? key,
    required this.predictions,
    this.imageFile,
    required this.analysisType,
  }) : super(key: key);

  @override
  _IndianResultsScreenState createState() => _IndianResultsScreenState();
}

class _IndianResultsScreenState extends State<IndianResultsScreen> {
  Map<String, dynamic>? _selectedBirdInfo;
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
      // Load from bird_species.json
      final String jsonString = await rootBundle.loadString('assets/models/bird_species.json');
      final Map<String, dynamic> jsonData = json.decode(jsonString);

      // Normalize bird name for matching
      final normalizedName = _normalizeName(birdName);
      print('🔍 Looking for: "$normalizedName"');

      // Try different matching strategies
      Map<String, dynamic>? info;

      // Strategy 1: Exact match
      if (jsonData.containsKey(normalizedName)) {
        info = jsonData[normalizedName];
        print('✅ Found exact match');
      }

      // Strategy 2: Case-insensitive
      if (info == null) {
        for (var key in jsonData.keys) {
          if (key.toLowerCase() == normalizedName.toLowerCase()) {
            info = jsonData[key];
            print('✅ Found case-insensitive match: $key');
            break;
          }
        }
      }

      // Strategy 3: Partial match (contains)
      if (info == null) {
        for (var key in jsonData.keys) {
          if (key.toLowerCase().contains(normalizedName.toLowerCase()) ||
              normalizedName.toLowerCase().contains(key.toLowerCase())) {
            info = jsonData[key];
            print('✅ Found partial match: $key');
            break;
          }
        }
      }

      setState(() {
        _selectedBirdInfo = info;
        _isLoadingInfo = false;
      });

      if (info == null) {
        print('⚠️ No info found for: $normalizedName');
      }
    } catch (e) {
      print('❌ Error loading bird info: $e');
      setState(() => _isLoadingInfo = false);
    }
  }

  String _normalizeName(String name) {
    // Remove leading numbers, replace hyphens with spaces
    return name
        .replaceFirst(RegExp(r'^\d+\.'), '')
        .replaceAll('-', ' ')
        .trim();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('🇮🇳 ${widget.analysisType}'),
        centerTitle: true,
        backgroundColor: Colors.orange,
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
          Text('No Indian birds detected', style: TextStyle(fontSize: 20, fontWeight: FontWeight.bold)),
          SizedBox(height: 8),
          Text('Try a different image or audio', style: TextStyle(color: Colors.grey)),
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

          // Top prediction
          _buildTopPredictionCard(),

          // Bird information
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
    final displayName = _normalizeName(topPrediction.className);

    return Container(
      margin: EdgeInsets.all(16),
      padding: EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [Colors.orange.shade400, Colors.green.shade600],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.orange.withOpacity(0.3),
            blurRadius: 10,
            offset: Offset(0, 5),
          ),
        ],
      ),
      child: Column(
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('🇮🇳 ', style: TextStyle(fontSize: 24)),
              Text(
                'Indian Bird Identified',
                style: TextStyle(color: Colors.white70, fontSize: 16, fontWeight: FontWeight.w500),
              ),
            ],
          ),
          SizedBox(height: 8),
          Text(
            displayName,
            style: TextStyle(color: Colors.white, fontSize: 24, fontWeight: FontWeight.bold),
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
              style: TextStyle(color: Colors.white, fontSize: 16, fontWeight: FontWeight.w600),
            ),
          ),
          if (_selectedBirdInfo != null) ...[
            SizedBox(height: 12),
            Text(
              _selectedBirdInfo!['scientific_name'] ?? '',
              style: TextStyle(color: Colors.white70, fontSize: 14, fontStyle: FontStyle.italic),
            ),
          ],
        ],
      ),
    ).animate().fadeIn(duration: 400.ms).scale(begin: Offset(0.9, 0.9));
  }

  Widget _buildBirdDetails() {
    final info = _selectedBirdInfo!;

    return Padding(
      padding: EdgeInsets.symmetric(horizontal: 16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildSectionHeader('📋 Basic Information'),
          _buildInfoCard([
            _buildInfoRow('Scientific Name', info['scientific_name'] ?? 'Unknown', italic: true),
            _buildInfoRow('Family', info['family'] ?? 'Unknown'),
            _buildInfoRow('Size', info['size'] ?? 'Unknown'),
            _buildInfoRow('Conservation', info['conservation_status'] ?? 'Unknown'),
          ]),

          SizedBox(height: 16),
          _buildSectionHeader('🌍 Habitat & Range'),
          _buildInfoCard([
            _buildInfoRow('Habitats', (info['habitat'] as List?)?.join(', ') ?? 'Unknown'),
            _buildInfoRow('Range', info['range'] ?? 'Unknown'),
            _buildInfoRow('Migration', info['migration'] ?? 'Unknown'),
          ]),

          SizedBox(height: 16),
          _buildSectionHeader('🍽️ Diet & Behavior'),
          _buildInfoCard([
            _buildInfoRow('Diet', (info['diet'] as List?)?.join(', ') ?? 'Unknown'),
            _buildInfoRow('Nesting', info['nesting'] ?? 'Unknown'),
            _buildInfoRow('Eggs', info['eggs'] ?? 'Unknown'),
          ]),

          if (info['distinctive_features'] != null && (info['distinctive_features'] as List).isNotEmpty) ...[
            SizedBox(height: 16),
            _buildSectionHeader('✨ Distinctive Features'),
            _buildFeaturesList(List<String>.from(info['distinctive_features'])),
          ],

          if (info['interesting_facts'] != null && (info['interesting_facts'] as List).isNotEmpty) ...[
            SizedBox(height: 16),
            _buildSectionHeader('💡 Interesting Facts'),
            _buildFactsList(List<String>.from(info['interesting_facts'])),
          ],
        ],
      ),
    ).animate().fadeIn(delay: 200.ms).slideY(begin: 0.1, end: 0);
  }

  Widget _buildSectionHeader(String title) {
    return Padding(
      padding: EdgeInsets.only(bottom: 8),
      child: Text(
        title,
        style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: Colors.orange.shade700),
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
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: children),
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
            child: Text(label, style: TextStyle(fontWeight: FontWeight.w600, color: Colors.grey.shade700, fontSize: 13)),
          ),
          Expanded(
            child: Text(
              value,
              style: TextStyle(color: Colors.black87, fontSize: 13, fontStyle: italic ? FontStyle.italic : FontStyle.normal),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFeaturesList(List<String> features) {
    return Container(
      padding: EdgeInsets.all(12),
      decoration: BoxDecoration(color: Colors.green.shade50, borderRadius: BorderRadius.circular(8)),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: features.map((feature) => Padding(
          padding: EdgeInsets.only(bottom: 6),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('• ', style: TextStyle(color: Colors.green.shade700)),
              Expanded(child: Text(feature, style: TextStyle(fontSize: 13))),
            ],
          ),
        )).toList(),
      ),
    );
  }

  Widget _buildFactsList(List<String> facts) {
    return Container(
      padding: EdgeInsets.all(12),
      decoration: BoxDecoration(color: Colors.blue.shade50, borderRadius: BorderRadius.circular(8)),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: facts.map((fact) => Padding(
          padding: EdgeInsets.only(bottom: 6),
          child: Row(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text('💡 ', style: TextStyle(fontSize: 14)),
              Expanded(child: Text(fact, style: TextStyle(fontSize: 13))),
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
            style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold, color: Colors.orange.shade700),
          ),
          SizedBox(height: 8),
          ...widget.predictions.skip(1).take(4).map((prediction) =>
              _buildAlternatePredictionCard(prediction)
          ),
        ],
      ),
    );
  }

  Widget _buildAlternatePredictionCard(IndianBirdPrediction prediction) {
    final displayName = _normalizeName(prediction.className);

    return InkWell(
      onTap: () => _loadBirdInfo(prediction.className),
      child: Container(
        margin: EdgeInsets.only(bottom: 8),
        padding: EdgeInsets.all(12),
        decoration: BoxDecoration(
          color: Colors.white,
          borderRadius: BorderRadius.circular(8),
          border: Border.all(color: Colors.orange.shade200),
        ),
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(displayName, style: TextStyle(fontSize: 14, fontWeight: FontWeight.w600)),
                  SizedBox(height: 4),
                  Text('Confidence: ${prediction.confidenceText}', style: TextStyle(color: Colors.grey.shade600, fontSize: 12)),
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