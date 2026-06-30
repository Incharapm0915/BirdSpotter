import 'package:flutter/material.dart';
import 'dart:convert';
import 'package:flutter/services.dart';
import '../utils/constants.dart';
import '../widgets/glass_container.dart';
import 'package:flutter_animate/flutter_animate.dart';

class BirdDetailsScreen extends StatefulWidget {
  final String speciesName;
  final String scientificName;

  const BirdDetailsScreen({
    Key? key,
    required this.speciesName,
    required this.scientificName,
  }) : super(key: key);

  @override
  State<BirdDetailsScreen> createState() => _BirdDetailsScreenState();
}

class _BirdDetailsScreenState extends State<BirdDetailsScreen> {
  Map<String, dynamic>? _speciesData;
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadSpeciesData();
  }

  Future<void> _loadSpeciesData() async {
    try {
      final data = await rootBundle.loadString(AppConstants.speciesDataPath);
      final allSpecies = json.decode(data) as Map<String, dynamic>;

      // Try to find species data
      setState(() {
        _speciesData = allSpecies[widget.speciesName] ??
            allSpecies[widget.speciesName.replaceAll(' ', '_')] ??
            _getDefaultData();
        _isLoading = false;
      });
    } catch (e) {
      print('Error loading species data: $e');
      setState(() {
        _speciesData = _getDefaultData();
        _isLoading = false;
      });
    }
  }

  Map<String, dynamic> _getDefaultData() {
    return {
      'scientific_name': widget.scientificName,
      'family': 'Unknown',
      'habitat': ['Various habitats'],
      'diet': ['Seeds', 'Insects', 'Fruits'],
      'size': 'Medium',
      'migration': 'Varies',
      'conservation_status': 'Unknown',
      'distinctive_features': ['Unique characteristics'],
      'range': 'Found in suitable habitats',
      'interesting_facts': ['Fascinating bird species']
    };
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Container(
        decoration: BoxDecoration(
          gradient: AppConstants.primaryGradient,
        ),
        child: SafeArea(
          child: Column(
            children: [
              _buildHeader(),
              Expanded(
                child: _isLoading
                    ? Center(child: CircularProgressIndicator(color: Colors.white))
                    : _buildContent(),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildHeader() {
    return Padding(
      padding: EdgeInsets.all(16),
      child: Row(
        children: [
          IconButton(
            icon: Icon(Icons.arrow_back, color: Colors.white),
            onPressed: () => Navigator.pop(context),
          ),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  widget.speciesName,
                  style: TextStyle(
                    color: Colors.white,
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(
                  widget.scientificName,
                  style: TextStyle(
                    color: Colors.white70,
                    fontSize: 14,
                    fontStyle: FontStyle.italic,
                  ),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildContent() {
    return SingleChildScrollView(
      padding: EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          _buildInfoCard('Classification', [
            _buildInfoRow('Family', _speciesData!['family'] ?? 'Unknown'),
            _buildInfoRow('Scientific Name', _speciesData!['scientific_name'] ?? 'Unknown'),
            _buildInfoRow('Size', _speciesData!['size'] ?? 'Medium'),
          ]).animate().fadeIn().slideY(),

          SizedBox(height: 16),

          _buildInfoCard('Habitat & Range', [
            _buildInfoRow('Habitat', (_speciesData!['habitat'] as List?)?.join(', ') ?? 'Various'),
            _buildInfoRow('Range', _speciesData!['range'] ?? 'Unknown'),
            _buildInfoRow('Migration', _speciesData!['migration'] ?? 'Varies'),
          ]).animate().fadeIn(delay: 100.ms).slideY(),

          SizedBox(height: 16),

          _buildInfoCard('Diet & Behavior', [
            _buildInfoRow('Diet', (_speciesData!['diet'] as List?)?.join(', ') ?? 'Various'),
            _buildInfoRow('Nesting', _speciesData!['nesting'] ?? 'Varies by habitat'),
            _buildInfoRow('Eggs', _speciesData!['eggs'] ?? 'Typical clutch size'),
          ]).animate().fadeIn(delay: 200.ms).slideY(),

          SizedBox(height: 16),

          _buildFeaturesCard().animate().fadeIn(delay: 300.ms).slideY(),

          SizedBox(height: 16),

          _buildFactsCard().animate().fadeIn(delay: 400.ms).slideY(),

          SizedBox(height: 16),

          _buildConservationCard().animate().fadeIn(delay: 500.ms).slideY(),
        ],
      ),
    );
  }

  Widget _buildInfoCard(String title, List<Widget> children) {
    return GlassContainer(
      padding: EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.info_outline, color: Colors.white, size: 24),
              SizedBox(width: 8),
              Text(
                title,
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          SizedBox(height: 16),
          ...children,
        ],
      ),
    );
  }

  Widget _buildInfoRow(String label, String value) {
    return Padding(
      padding: EdgeInsets.only(bottom: 12),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Expanded(
            flex: 2,
            child: Text(
              label,
              style: TextStyle(
                color: Colors.white70,
                fontSize: 14,
                fontWeight: FontWeight.w600,
              ),
            ),
          ),
          Expanded(
            flex: 3,
            child: Text(
              value,
              style: TextStyle(
                color: Colors.white,
                fontSize: 14,
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildFeaturesCard() {
    final features = _speciesData!['distinctive_features'] as List? ?? [];

    return GlassContainer(
      padding: EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.stars, color: Colors.amber, size: 24),
              SizedBox(width: 8),
              Text(
                'Distinctive Features',
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          SizedBox(height: 12),
          ...features.map((feature) => Padding(
            padding: EdgeInsets.only(bottom: 8),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('• ', style: TextStyle(color: Colors.white, fontSize: 16)),
                Expanded(
                  child: Text(
                    feature.toString(),
                    style: TextStyle(color: Colors.white, fontSize: 14),
                  ),
                ),
              ],
            ),
          )),
        ],
      ),
    );
  }

  Widget _buildFactsCard() {
    final facts = _speciesData!['interesting_facts'] as List? ?? [];

    return GlassContainer(
      padding: EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.lightbulb_outline, color: Colors.yellow, size: 24),
              SizedBox(width: 8),
              Text(
                'Interesting Facts',
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          SizedBox(height: 12),
          ...facts.map((fact) => Padding(
            padding: EdgeInsets.only(bottom: 8),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text('• ', style: TextStyle(color: Colors.white, fontSize: 16)),
                Expanded(
                  child: Text(
                    fact.toString(),
                    style: TextStyle(color: Colors.white, fontSize: 14),
                  ),
                ),
              ],
            ),
          )),
        ],
      ),
    );
  }

  Widget _buildConservationCard() {
    final status = _speciesData!['conservation_status'] ?? 'Unknown';
    Color statusColor = Colors.green;

    if (status.contains('Endangered')) statusColor = Colors.red;
    else if (status.contains('Vulnerable')) statusColor = Colors.orange;
    else if (status.contains('Near Threatened')) statusColor = Colors.yellow;

    return GlassContainer(
      padding: EdgeInsets.all(20),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.eco, color: Colors.green, size: 24),
              SizedBox(width: 8),
              Text(
                'Conservation Status',
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          SizedBox(height: 12),
          Container(
            padding: EdgeInsets.symmetric(horizontal: 16, vertical: 8),
            decoration: BoxDecoration(
              color: statusColor.withOpacity(0.3),
              borderRadius: BorderRadius.circular(20),
              border: Border.all(color: statusColor),
            ),
            child: Text(
              status,
              style: TextStyle(
                color: Colors.white,
                fontSize: 14,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
        ],
      ),
    );
  }
}
