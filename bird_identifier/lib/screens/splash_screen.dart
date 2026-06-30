import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../utils/constants.dart';
import 'home_screen.dart';
import '../services/image_classifier_service.dart';
import '../services/audio_classifier_service.dart';

class SplashScreen extends StatefulWidget {
  const SplashScreen({Key? key}) : super(key: key);

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  double _progress = 0.0;
  String _statusMessage = 'Initializing...';

  @override
  void initState() {
    super.initState();
    _initializeApp();
  }

  Future<void> _initializeApp() async {
    final imageClassifier = ImageClassifierService();
    final audioClassifier = AudioClassifierService();

    setState(() {
      _progress = 0.3;
      _statusMessage = 'Loading AI models...';
    });

    await Future.delayed(Duration(milliseconds: 500));

    try {
      await imageClassifier.initialize();
      setState(() {
        _progress = 0.6;
        _statusMessage = 'Loading image model...';
      });
    } catch (e) {
      print('Error loading image classifier: $e');
    }

    await Future.delayed(Duration(milliseconds: 500));

    try {
      await audioClassifier.initialize();
      setState(() {
        _progress = 0.9;
        _statusMessage = 'Loading audio model...';
      });
    } catch (e) {
      print('Error loading audio classifier: $e');
    }

    await Future.delayed(Duration(milliseconds: 500));

    setState(() {
      _progress = 1.0;
      _statusMessage = 'Ready!';
    });

    await Future.delayed(Duration(milliseconds: 500));

    if (mounted) {
      Navigator.of(context).pushReplacement(
        MaterialPageRoute(builder: (context) => HomeScreen()),
      );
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
          child: Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  width: 120,
                  height: 120,
                  decoration: BoxDecoration(
                    color: Colors.white.withOpacity(0.2),
                    shape: BoxShape.circle,
                  ),
                  child: Icon(
                    Icons.yard_outlined,
                    size: 80,
                    color: Colors.white,
                  ),
                )
                    .animate()
                    .scale(duration: 600.ms)
                    .then()
                    .shimmer(duration: 1200.ms),

                SizedBox(height: 40),

                Text(
                  'Bird Identifier',
                  style: TextStyle(
                    fontSize: 32,
                    fontWeight: FontWeight.bold,
                    color: Colors.white,
                  ),
                ).animate().fadeIn(delay: 300.ms).slideY(),

                SizedBox(height: 8),

                Text(
                  'AI-Powered Recognition',
                  style: TextStyle(
                    fontSize: 16,
                    color: Colors.white70,
                  ),
                ).animate().fadeIn(delay: 500.ms),

                SizedBox(height: 60),

                Padding(
                  padding: EdgeInsets.symmetric(horizontal: 60),
                  child: Column(
                    children: [
                      ClipRRect(
                        borderRadius: BorderRadius.circular(10),
                        child: LinearProgressIndicator(
                          value: _progress,
                          minHeight: 8,
                          backgroundColor: Colors.white.withOpacity(0.3),
                          valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                        ),
                      ),
                      SizedBox(height: 16),
                      Text(
                        _statusMessage,
                        style: TextStyle(
                          color: Colors.white70,
                          fontSize: 14,
                        ),
                      ),
                    ],
                  ),
                ).animate().fadeIn(delay: 700.ms),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
