import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../config/app_theme.dart';
import '../services/permission_service.dart';
import '../services/image_classifier.dart';
import '../services/audio_classifier.dart';

class SplashScreen extends StatefulWidget {
  const SplashScreen({Key? key}) : super(key: key);

  @override
  State<SplashScreen> createState() => _SplashScreenState();
}

class _SplashScreenState extends State<SplashScreen> {
  @override
  void initState() {
    super.initState();
    _initialize();
  }

  Future<void> _initialize() async {
    try {
      // Initialize services
      final imageClassifier = ImageClassifier();
      await imageClassifier.initialize();

      final audioClassifier = AudioClassifier();
      await audioClassifier.initialize();

      // Request permissions
      final permissionService = PermissionService();
      await permissionService.requestAllPermissions();

      // Wait for splash animation
      await Future.delayed(const Duration(seconds: 2));

      // Navigate to home
      if (mounted) {
        Navigator.of(context).pushReplacementNamed('/home');
      }
    } catch (e) {
      print('Initialization error: $e');
      // Show error dialog
      if (mounted) {
        showDialog(
          context: context,
          builder: (context) => AlertDialog(
            title: const Text('Initialization Error'),
            content: Text('Failed to initialize app: $e'),
            actions: [
              TextButton(
                onPressed: () => Navigator.of(context).pop(),
                child: const Text('OK'),
              ),
            ],
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: AppTheme.primary,
      body: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            // Bird Icon
            Icon(
              Icons.flutter_dash,
              size: 120,
              color: Colors.white,
            ).animate()
                .fadeIn(duration: 600.ms)
                .scale(duration: 600.ms, curve: Curves.easeOutBack)
                .then()
                .shimmer(duration: 1.seconds, color: AppTheme.secondary),

            const SizedBox(height: 24),

            // App Title
            Text(
              'Bird Identifier Pro',
              style: const TextStyle(
                fontSize: 32,
                fontWeight: FontWeight.bold,
                color: Colors.white,
              ),
            ).animate()
                .fadeIn(delay: 300.ms, duration: 600.ms)
                .slideY(begin: 0.3, end: 0),

            const SizedBox(height: 48),

            // Loading Indicator
            const CircularProgressIndicator(
              valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
            ).animate(onPlay: (controller) => controller.repeat())
                .fadeIn(delay: 600.ms),
          ],
        ),
      ),
    );
  }
}