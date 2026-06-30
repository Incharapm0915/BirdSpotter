import 'package:flutter/material.dart';
import 'package:camera/camera.dart';
import 'package:image_picker/image_picker.dart';
import '../services/bird_image_classifier.dart';
import '../services/bird_audio_classifier.dart';
import '../services/video_processor.dart';
import 'results_screen.dart';

class HomeScreen extends StatefulWidget {
  @override
  _HomeScreenState createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  late BirdImageClassifier _imageClassifier;
  late BirdAudioClassifier _audioClassifier;
  late VideoProcessor _videoProcessor;
  bool _isInitialized = false;
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _initializeClassifiers();
  }

  Future<void> _initializeClassifiers() async {
    try {
      _imageClassifier = BirdImageClassifier();
      _audioClassifier = BirdAudioClassifier();

      await _imageClassifier.initialize();
      await _audioClassifier.initialize();

      _videoProcessor = VideoProcessor(_imageClassifier, _audioClassifier);

      setState(() => _isInitialized = true);
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Error initializing: $e')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: Text('🦅 Bird Identifier'),
        centerTitle: true,
      ),
      body: _isInitialized ? _buildMainUI() : _buildLoadingUI(),
    );
  }

  Widget _buildLoadingUI() {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          CircularProgressIndicator(),
          SizedBox(height: 16),
          Text('Initializing AI models...'),
        ],
      ),
    );
  }

  Widget _buildMainUI() {
    return Padding(
      padding: EdgeInsets.all(20),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          _buildOptionCard(
            icon: Icons.camera_alt,
            title: 'Take Photo',
            subtitle: 'Identify bird from camera',
            onTap: () => _pickImage(ImageSource.camera),
          ),
          SizedBox(height: 16),
          _buildOptionCard(
            icon: Icons.photo_library,
            title: 'Choose from Gallery',
            subtitle: 'Select existing photo',
            onTap: () => _pickImage(ImageSource.gallery),
          ),
          SizedBox(height: 16),
          _buildOptionCard(
            icon: Icons.videocam,
            title: 'Record Video',
            subtitle: 'Analyze video with audio',
            onTap: _recordVideo,
          ),
          SizedBox(height: 16),
          _buildOptionCard(
            icon: Icons.mic,
            title: 'Record Audio',
            subtitle: 'Identify bird by sound',
            onTap: _recordAudio,
          ),
        ],
      ),
    );
  }

  Widget _buildOptionCard({
    required IconData icon,
    required String title,
    required String subtitle,
    required VoidCallback onTap,
  }) {
    return Card(
      elevation: 4,
      child: ListTile(
        leading: Icon(icon, size: 40, color: Colors.green),
        title: Text(title, style: TextStyle(fontWeight: FontWeight.bold)),
        subtitle: Text(subtitle),
        trailing: Icon(Icons.arrow_forward_ios),
        onTap: _isLoading ? null : onTap,
      ),
    );
  }

  Future<void> _pickImage(ImageSource source) async {
    final picker = ImagePicker();
    final pickedFile = await picker.pickImage(source: source);

    if (pickedFile != null) {
      setState(() => _isLoading = true);

      try {
        final predictions = await _imageClassifier.classifyImage(File(pickedFile.path));

        Navigator.push(
          context,
          MaterialPageRoute(
            builder: (context) => ResultsScreen(
              predictions: predictions,
              imageFile: File(pickedFile.path),
              analysisType: 'Image',
            ),
          ),
        );
      } catch (e) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Error: $e')),
        );
      } finally {
        setState(() => _isLoading = false);
      }
    }
  }

  Future<void> _recordVideo() async {
    // Implementation for video recording
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Video recording feature coming soon!')),
    );
  }

  Future<void> _recordAudio() async {
    // Implementation for audio recording
    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(content: Text('Audio recording feature coming soon!')),
    );
  }

  @override
  void dispose() {
    _imageClassifier.dispose();
    _audioClassifier.dispose();
    super.dispose();
  }
}