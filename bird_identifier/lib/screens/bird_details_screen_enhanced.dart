import 'package:flutter/material.dart';
import 'package:cached_network_image.dart';
import 'package:url_launcher/url_launcher.dart';
import '../services/bird_api_service.dart';
import '../utils/constants.dart';

class BirdDetailsScreenEnhanced extends StatefulWidget {
  final String speciesName;
  final String scientificName;

  const BirdDetailsScreenEnhanced({
    Key? key,
    required this.speciesName,
    required this.scientificName,
  }) : super(key: key);

  @override
  State<BirdDetailsScreenEnhanced> createState() => _BirdDetailsScreenEnhancedState();
}

class _BirdDetailsScreenEnhancedState extends State<BirdDetailsScreenEnhanced> {
  final BirdApiService _apiService = BirdApiService();

  Map<String, dynamic>? _birdInfo;
  List<String> _sounds = [];
  List<String> _photos = [];
  bool _isLoading = true;

  @override
  void initState() {
    super.initState();
    _loadBirdData();
  }

  Future<void> _loadBirdData() async {
    try {
      // Load all data in parallel
      final results = await Future.wait([
        _apiService.getBirdInfo(widget.speciesName),
        _apiService.getBirdSounds(widget.scientificName),
        _apiService.getBirdPhotos(widget.scientificName),
      ]);

      setState(() {
        _birdInfo = results[0] as Map<String, dynamic>;
        _sounds = results[1] as List<String>;
        _photos = results[2] as List<String>;
        _isLoading = false;
      });
    } catch (e) {
      print('Error loading bird data: $e');
      setState(() => _isLoading = false);
    }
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
          if (_birdInfo?['image'] != null && _birdInfo!['image'].isNotEmpty)
            _buildMainImage(),

          SizedBox(height: 20),
          _buildDescription(),

          if (_sounds.isNotEmpty) ...[
            SizedBox(height: 20),
            _buildSoundsSection(),
          ],

          if (_photos.isNotEmpty) ...[
            SizedBox(height: 20),
            _buildPhotosSection(),
          ],
        ],
      ),
    );
  }

  Widget _buildMainImage() {
    return ClipRRect(
      borderRadius: BorderRadius.circular(20),
      child: CachedNetworkImage(
        imageUrl: _birdInfo!['image'],
        height: 250,
        width: double.infinity,
        fit: BoxFit.cover,
        placeholder: (context, url) => Container(
          height: 250,
          color: Colors.white24,
          child: Center(child: CircularProgressIndicator()),
        ),
        errorWidget: (context, url, error) => Container(
          height: 250,
          color: Colors.white24,
          child: Icon(Icons.error, color: Colors.white),
        ),
      ),
    );
  }

  Widget _buildDescription() {
    return Container(
      padding: EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.2),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'About',
            style: TextStyle(
              color: Colors.white,
              fontSize: 20,
              fontWeight: FontWeight.bold,
            ),
          ),
          SizedBox(height: 12),
          Text(
            _birdInfo?['description'] ?? 'No description available',
            style: TextStyle(
              color: Colors.white,
              fontSize: 14,
              height: 1.5,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildSoundsSection() {
    return Container(
      padding: EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.2),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              Icon(Icons.audiotrack, color: Colors.white),
              SizedBox(width: 8),
              Text(
                'Bird Sounds',
                style: TextStyle(
                  color: Colors.white,
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
          SizedBox(height: 12),
          ...List.generate(_sounds.length, (index) {
            return Padding(
              padding: EdgeInsets.only(bottom: 8),
              child: ElevatedButton.icon(
                onPressed: () => _launchUrl(_sounds[index]),
                icon: Icon(Icons.play_arrow),
                label: Text('Play Sound ${index + 1}'),
                style: ElevatedButton.styleFrom(
                  backgroundColor: Colors.white,
                  foregroundColor: AppConstants.primaryGreen,
                  minimumSize: Size(double.infinity, 45),
                ),
              ),
            );
          }),
        ],
      ),
    );
  }

  Widget _buildPhotosSection() {
    return Container(
      padding: EdgeInsets.all(20),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.2),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Photo Gallery',
            style: TextStyle(
              color: Colors.white,
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),
          SizedBox(height: 12),
          SizedBox(
            height: 100,
            child: ListView.builder(
              scrollDirection: Axis.horizontal,
              itemCount: _photos.length,
              itemBuilder: (context, index) {
                return Padding(
                  padding: EdgeInsets.only(right: 8),
                  child: ClipRRect(
                    borderRadius: BorderRadius.circular(10),
                    child: CachedNetworkImage(
                      imageUrl: _photos[index],
                      width: 100,
                      height: 100,
                      fit: BoxFit.cover,
                    ),
                  ),
                );
              },
            ),
          ),
        ],
      ),
    );
  }

  Future<void> _launchUrl(String url) async {
    if (await canLaunchUrl(Uri.parse(url))) {
      await launchUrl(Uri.parse(url), mode: LaunchMode.externalApplication);
    }
  }
}
