import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../config/app_theme.dart';

class IndianBirdsMenuScreen extends StatelessWidget {
  const IndianBirdsMenuScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Indian Birds'),
        centerTitle: true,
      ),
      body: CustomScrollView(
        slivers: [
          // Header
          SliverToBoxAdapter(
            child: Container(
              padding: const EdgeInsets.all(24),
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                  colors: [
                    Colors.orange.shade400,
                    Colors.green.shade600,
                    Colors.white,
                  ],
                ),
              ),
              child: Column(
                children: [
                  const Icon(
                    Icons.flutter_dash,
                    size: 80,
                    color: Colors.white,
                  ).animate()
                      .fadeIn(duration: 600.ms)
                      .scale(curve: Curves.easeOutBack),

                  const SizedBox(height: 16),

                  const Text(
                    '🇮🇳 Indian Birds Identification',
                    style: TextStyle(
                      fontSize: 24,
                      fontWeight: FontWeight.bold,
                      color: Colors.white,
                    ),
                    textAlign: TextAlign.center,
                  ).animate()
                      .fadeIn(delay: 200.ms)
                      .slideY(begin: 0.3, end: 0),

                  const SizedBox(height: 8),

                  const Text(
                    'Identify 25+ Indian bird species',
                    style: TextStyle(
                      fontSize: 16,
                      color: Colors.white70,
                    ),
                  ).animate()
                      .fadeIn(delay: 300.ms),
                ],
              ),
            ),
          ),

          // Content
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const SizedBox(height: 16),

                  // Image Identification Section
                  const Text(
                    '📸 Image Identification',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 12),

                  Row(
                    children: [
                      Expanded(
                        child: _MethodCard(
                          icon: Icons.camera_alt,
                          title: 'Take Photo',
                          subtitle: 'Use camera',
                          color: Colors.blue,
                          onTap: () {
                            HapticFeedback.mediumImpact();
                            Navigator.pushNamed(context, '/indian_camera');
                          },
                        ).animate()
                            .fadeIn(delay: 100.ms)
                            .slideX(begin: -0.2, end: 0),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: _MethodCard(
                          icon: Icons.photo_library,
                          title: 'From Gallery',
                          subtitle: 'Upload image',
                          color: Colors.purple,
                          onTap: () {
                            HapticFeedback.mediumImpact();
                            Navigator.pushNamed(context, '/indian_gallery');
                          },
                        ).animate()
                            .fadeIn(delay: 200.ms)
                            .slideX(begin: 0.2, end: 0),
                      ),
                    ],
                  ),

                  const SizedBox(height: 32),

                  // Audio Identification Section
                  const Text(
                    '🎵 Audio Identification',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 12),

                  Row(
                    children: [
                      Expanded(
                        child: _MethodCard(
                          icon: Icons.mic,
                          title: 'Record Audio',
                          subtitle: 'Bird call',
                          color: Colors.red,
                          onTap: () {
                            HapticFeedback.mediumImpact();
                            Navigator.pushNamed(context, '/indian_audio_record');
                          },
                        ).animate()
                            .fadeIn(delay: 300.ms)
                            .slideX(begin: -0.2, end: 0),
                      ),
                      const SizedBox(width: 12),
                      Expanded(
                        child: _MethodCard(
                          icon: Icons.audiotrack,
                          title: 'Upload Audio',
                          subtitle: 'From files',
                          color: Colors.orange,
                          onTap: () {
                            HapticFeedback.mediumImpact();
                            Navigator.pushNamed(context, '/indian_audio_upload');
                          },
                        ).animate()
                            .fadeIn(delay: 400.ms)
                            .slideX(begin: 0.2, end: 0),
                      ),
                    ],
                  ),

                  const SizedBox(height: 32),

                  // Info Card
                  Container(
                    padding: const EdgeInsets.all(16),
                    decoration: BoxDecoration(
                      color: Colors.blue.shade50,
                      borderRadius: BorderRadius.circular(12),
                      border: Border.all(color: Colors.blue.shade200),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Icon(Icons.info_outline, color: Colors.blue.shade700),
                            const SizedBox(width: 8),
                            Text(
                              'About Indian Birds Mode',
                              style: TextStyle(
                                fontSize: 16,
                                fontWeight: FontWeight.bold,
                                color: Colors.blue.shade900,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 12),
                        Text(
                          '• Specialized AI model trained on 25+ Indian bird species\n'
                              '• Higher accuracy for regional birds\n'
                              '• Includes species information and habitat details\n'
                              '• Works offline once models are loaded',
                          style: TextStyle(
                            fontSize: 14,
                            color: Colors.blue.shade800,
                            height: 1.5,
                          ),
                        ),
                      ],
                    ),
                  ).animate()
                      .fadeIn(delay: 500.ms)
                      .slideY(begin: 0.2, end: 0),

                  const SizedBox(height: 24),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _MethodCard extends StatelessWidget {
  final IconData icon;
  final String title;
  final String subtitle;
  final Color color;
  final VoidCallback onTap;

  const _MethodCard({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(16),
        child: Container(
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            borderRadius: BorderRadius.circular(16),
            gradient: LinearGradient(
              begin: Alignment.topLeft,
              end: Alignment.bottomRight,
              colors: [
                color,
                color.withOpacity(0.7),
              ],
            ),
          ),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(icon, size: 48, color: Colors.white),
              const SizedBox(height: 12),
              Text(
                title,
                style: const TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.bold,
                  color: Colors.white,
                ),
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 4),
              Text(
                subtitle,
                style: const TextStyle(
                  fontSize: 12,
                  color: Colors.white70,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}