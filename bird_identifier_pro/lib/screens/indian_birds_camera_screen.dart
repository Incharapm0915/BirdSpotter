import 'dart:io';
import 'package:camera/camera.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:image_picker/image_picker.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../config/app_theme.dart';
import '../services/indian_bird_image_classifier.dart';
import '../services/location_service.dart';
import '../services/database_service.dart';
import '../models/identification.dart';
import '../widgets/loading_overlay.dart';
import 'indian_results_screen.dart';

class IndianBirdsCameraScreen extends StatefulWidget {
  final bool isGalleryMode;

  const IndianBirdsCameraScreen({
    Key? key,
    this.isGalleryMode = false,
  }) : super(key: key);

  @override
  State<IndianBirdsCameraScreen> createState() => _IndianBirdsCameraScreenState();
}

class _IndianBirdsCameraScreenState extends State<IndianBirdsCameraScreen> with WidgetsBindingObserver {
  CameraController? _cameraController;
  List<CameraDescription>? _cameras;
  bool _isInitialized = false;
  bool _isProcessing = false;
  bool _flashOn = false;
  int _currentCameraIndex = 0;

  final IndianBirdImageClassifier _classifier = IndianBirdImageClassifier();
  final ImagePicker _picker = ImagePicker();

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);

    if (widget.isGalleryMode) {
      // Gallery mode - pick image immediately
      _initializeClassifier();
      Future.delayed(Duration(milliseconds: 300), () {
        _pickFromGallery();
      });
    } else {
      // Camera mode
      _initializeCamera();
      _initializeClassifier();
    }
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _cameraController?.dispose();
    _classifier.dispose();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (_cameraController == null || !_cameraController!.value.isInitialized) {
      return;
    }

    if (state == AppLifecycleState.inactive) {
      _cameraController?.dispose();
    } else if (state == AppLifecycleState.resumed) {
      _initializeCamera();
    }
  }

  Future<void> _initializeCamera() async {
    try {
      _cameras = await availableCameras();
      if (_cameras!.isEmpty) {
        _showError('No cameras available');
        return;
      }

      _cameraController = CameraController(
        _cameras![_currentCameraIndex],
        ResolutionPreset.high,
        enableAudio: false,
      );

      await _cameraController!.initialize();

      if (mounted) {
        setState(() {
          _isInitialized = true;
        });
      }
    } catch (e) {
      _showError('Failed to initialize camera: $e');
    }
  }

  Future<void> _initializeClassifier() async {
    try {
      await _classifier.initialize();
      print('✅ Indian bird classifier ready');
    } catch (e) {
      _showError('Failed to initialize classifier: $e');
    }
  }

  Future<void> _captureAndAnalyze() async {
    if (_cameraController == null || !_cameraController!.value.isInitialized) {
      return;
    }

    setState(() {
      _isProcessing = true;
    });

    HapticFeedback.mediumImpact();

    try {
      final XFile image = await _cameraController!.takePicture();
      await _processImage(image.path);
    } catch (e) {
      _showError('Failed to capture image: $e');
      setState(() {
        _isProcessing = false;
      });
    }
  }

  Future<void> _pickFromGallery() async {
    try {
      final XFile? image = await _picker.pickImage(source: ImageSource.gallery);

      if (image != null) {
        setState(() {
          _isProcessing = true;
        });
        await _processImage(image.path);
      } else if (widget.isGalleryMode) {
        // User cancelled, go back
        Navigator.pop(context);
      }
    } catch (e) {
      _showError('Failed to pick image: $e');
      if (widget.isGalleryMode) {
        Navigator.pop(context);
      }
    }
  }

  Future<void> _processImage(String imagePath) async {
    try {
      print('🇮🇳 Processing Indian bird image...');

      // Classify image with Indian bird model
      final predictions = await _classifier.classify(imagePath);

      if (predictions.isEmpty) {
        throw Exception('No predictions returned');
      }

      // Get location
      final locationService = LocationService();
      final position = await locationService.getCurrentLocation();

      // Save to database
      final identification = Identification(
        species: predictions[0].label,
        confidence: predictions[0].confidence,
        type: 'indian_image',
        mediaPath: imagePath,
        latitude: position?.latitude,
        longitude: position?.longitude,
        location: position != null
            ? locationService.formatLocation(position.latitude, position.longitude)
            : null,
        timestamp: DateTime.now(),
      );

      final db = DatabaseService.instance;
      await db.insert(identification);

      // Navigate to results
      if (mounted) {
        setState(() {
          _isProcessing = false;
        });

        // Convert predictions to BirdPrediction format
        final birdPredictions = predictions.asMap().entries.map((entry) => IndianBirdPrediction(
          className: entry.value.label,
          confidence: entry.value.confidence,
          classIndex: entry.key,
          isAudioPrediction: false,
        )).toList();

        Navigator.pushReplacement(
          context,
          MaterialPageRoute(
            builder: (context) => IndianResultsScreen(
              predictions: birdPredictions,
              imageFile: File(imagePath),
              analysisType: 'Indian Bird - Image',
            ),
          ),
        );
      }
    } catch (e) {
      setState(() {
        _isProcessing = false;
      });
      _showError('Failed to process image: $e');
    }
  }

  Future<void> _toggleFlash() async {
    if (_cameraController == null) return;

    try {
      setState(() {
        _flashOn = !_flashOn;
      });

      await _cameraController!.setFlashMode(
        _flashOn ? FlashMode.torch : FlashMode.off,
      );

      HapticFeedback.lightImpact();
    } catch (e) {
      print('Flash toggle error: $e');
    }
  }

  Future<void> _switchCamera() async {
    if (_cameras == null || _cameras!.length < 2) return;

    setState(() {
      _currentCameraIndex = (_currentCameraIndex + 1) % _cameras!.length;
      _isInitialized = false;
    });

    await _cameraController?.dispose();
    await _initializeCamera();

    HapticFeedback.lightImpact();
  }

  void _showError(String message) {
    if (!mounted) return;

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
        behavior: SnackBarBehavior.floating,
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    // Gallery mode with loading indicator
    if (widget.isGalleryMode) {
      return Scaffold(
        backgroundColor: Colors.black,
        body: Stack(
          children: [
            Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.photo_library, size: 80, color: Colors.white54),
                  SizedBox(height: 16),
                  Text(
                    'Loading gallery...',
                    style: TextStyle(color: Colors.white, fontSize: 16),
                  ),
                ],
              ),
            ),
            if (_isProcessing) const LoadingOverlay(message: 'Identifying Indian bird...'),
          ],
        ),
      );
    }

    // Camera mode
    return Scaffold(
      backgroundColor: Colors.black,
      appBar: AppBar(
        backgroundColor: Colors.black,
        title: const Text('🇮🇳 Indian Birds Camera'),
        actions: [
          IconButton(
            icon: Icon(_flashOn ? Icons.flash_on : Icons.flash_off),
            onPressed: _toggleFlash,
          ),
          if (_cameras != null && _cameras!.length > 1)
            IconButton(
              icon: const Icon(Icons.flip_camera_ios),
              onPressed: _switchCamera,
            ),
        ],
      ),
      body: Stack(
        children: [
          // Camera Preview
          if (_isInitialized && _cameraController != null)
            Center(
              child: CameraPreview(_cameraController!),
            )
          else
            const Center(
              child: CircularProgressIndicator(
                valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
              ),
            ),

          // Controls
          if (_isInitialized)
            Positioned(
              bottom: 0,
              left: 0,
              right: 0,
              child: Container(
                padding: const EdgeInsets.all(32),
                decoration: BoxDecoration(
                  gradient: LinearGradient(
                    begin: Alignment.bottomCenter,
                    end: Alignment.topCenter,
                    colors: [
                      Colors.black.withOpacity(0.8),
                      Colors.transparent,
                    ],
                  ),
                ),
                child: Row(
                  mainAxisAlignment: MainAxisAlignment.spaceEvenly,
                  children: [
                    // Gallery Button
                    IconButton(
                      onPressed: _isProcessing ? null : _pickFromGallery,
                      icon: const Icon(Icons.photo_library),
                      iconSize: 40,
                      color: Colors.white,
                    ).animate()
                        .fadeIn(delay: 100.ms)
                        .scale(begin: const Offset(0.8, 0.8)),

                    // Capture Button
                    GestureDetector(
                      onTap: _isProcessing ? null : _captureAndAnalyze,
                      child: Container(
                        width: 80,
                        height: 80,
                        decoration: BoxDecoration(
                          shape: BoxShape.circle,
                          border: Border.all(color: Colors.white, width: 4),
                          color: Colors.orange,
                        ),
                        child: const Icon(
                          Icons.camera,
                          size: 40,
                          color: Colors.white,
                        ),
                      ).animate(onPlay: (controller) => controller.repeat())
                          .shimmer(duration: 2.seconds, delay: 1.seconds),
                    ),

                    // Spacer
                    const SizedBox(width: 40),
                  ],
                ),
              ),
            ),

          // Processing Overlay
          if (_isProcessing)
            const LoadingOverlay(message: 'Identifying Indian bird...'),
        ],
      ),
    );
  }
}