import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'config/app_theme.dart';
import 'screens/splash_screen.dart';
import 'screens/home_screen.dart';
import 'screens/camera_screen.dart';
import 'screens/audio_screen.dart';
import 'screens/history_screen.dart';
// 🆕 NEW: Indian Birds imports
import 'screens/indian_birds_menu_screen.dart';
import 'screens/indian_birds_camera_screen.dart';
import 'screens/indian_birds_audio_screen.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();

  // Set preferred orientations
  SystemChrome.setPreferredOrientations([
    DeviceOrientation.portraitUp,
    DeviceOrientation.portraitDown,
  ]);

  // Set system UI overlay style
  SystemChrome.setSystemUIOverlayStyle(
    const SystemUiOverlayStyle(
      statusBarColor: Colors.transparent,
      statusBarIconBrightness: Brightness.dark,
      systemNavigationBarColor: Colors.white,
      systemNavigationBarIconBrightness: Brightness.dark,
    ),
  );

  runApp(const BirdIdentifierProApp());
}

class BirdIdentifierProApp extends StatelessWidget {
  const BirdIdentifierProApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Chirp & Click',
      debugShowCheckedModeBanner: false,
      theme: AppTheme.lightTheme,

      // Initial route
      initialRoute: '/',

      // Routes
      routes: {
        // EXISTING routes (UNCHANGED)
        '/': (context) => const SplashScreen(),
        '/home': (context) => const HomeScreen(),
        '/camera': (context) => const CameraScreen(),
        '/audio': (context) => const AudioScreen(),
        '/history': (context) => const HistoryScreen(),

        // 🆕 NEW: Indian Birds routes
        '/indian_birds_menu': (context) => const IndianBirdsMenuScreen(),
        '/indian_camera': (context) => const IndianBirdsCameraScreen(isGalleryMode: false),
        '/indian_gallery': (context) => const IndianBirdsCameraScreen(isGalleryMode: true),
        '/indian_audio_record': (context) => const IndianBirdsAudioScreen(isUploadMode: false),
        '/indian_audio_upload': (context) => const IndianBirdsAudioScreen(isUploadMode: true),
      },

      // Handle unknown routes
      onUnknownRoute: (settings) {
        return MaterialPageRoute(
          builder: (context) => Scaffold(
            appBar: AppBar(title: const Text('Error')),
            body: const Center(
              child: Text('Page not found'),
            ),
          ),
        );
      },
    );
  }
}