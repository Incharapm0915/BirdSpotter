import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:intl/intl.dart';
import '../config/app_theme.dart';
import '../models/identification.dart';
import '../widgets/confidence_bar.dart';
import 'bird_detail_screen.dart';

class ResultsScreen extends StatelessWidget {
  const ResultsScreen({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final args = ModalRoute.of(context)!.settings.arguments as Map<String, dynamic>;
    final predictions = args['predictions'] as List<Prediction>;
    final identification = args['identification'] as Identification;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Identification Results'),
        actions: [
          IconButton(
            icon: const Icon(Icons.share),
            onPressed: () => _shareResults(context, identification, predictions),
          ),
        ],
      ),
      body: SingleChildScrollView(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Media Preview
            _MediaPreview(identification: identification),

            // Main Result Card
            Container(
              margin: const EdgeInsets.all(16),
              child: Card(
                elevation: 8,
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(20),
                ),
                child: Container(
                  decoration: BoxDecoration(
                    borderRadius: BorderRadius.circular(20),
                    gradient: LinearGradient(
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                      colors: [
                        Colors.white,
                        AppTheme.secondary.withOpacity(0.05),
                      ],
                    ),
                  ),
                  child: Padding(
                    padding: const EdgeInsets.all(24),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        // Species Name
                        Row(
                          children: [
                            Expanded(
                              child: Text(
                                predictions[0].label,
                                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                                  fontSize: 26,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                            Icon(
                              Icons.verified,
                              color: AppTheme.primary,
                              size: 28,
                            ),
                          ],
                        ).animate()
                            .fadeIn(duration: 400.ms)
                            .slideY(begin: 0.2, end: 0),

                        const SizedBox(height: 12),

                        // Confidence Badge
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 16,
                            vertical: 8,
                          ),
                          decoration: BoxDecoration(
                            gradient: LinearGradient(
                              colors: [
                                AppTheme.accent,
                                AppTheme.accent.withOpacity(0.7),
                              ],
                            ),
                            borderRadius: BorderRadius.circular(25),
                            boxShadow: [
                              BoxShadow(
                                color: AppTheme.accent.withOpacity(0.3),
                                blurRadius: 8,
                                offset: const Offset(0, 4),
                              ),
                            ],
                          ),
                          child: Row(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              const Icon(
                                Icons.analytics,
                                color: Colors.white,
                                size: 18,
                              ),
                              const SizedBox(width: 8),
                              Text(
                                'Confidence: ${(predictions[0].confidence * 100).toStringAsFixed(1)}%',
                                style: const TextStyle(
                                  fontSize: 16,
                                  fontWeight: FontWeight.bold,
                                  color: Colors.white,
                                ),
                              ),
                            ],
                          ),
                        ).animate()
                            .fadeIn(delay: 200.ms, duration: 400.ms)
                            .scale(begin: const Offset(0.8, 0.8)),

                        const SizedBox(height: 24),

                        // Learn More Button
                        SizedBox(
                          width: double.infinity,
                          child: ElevatedButton.icon(
                            onPressed: () {
                              Navigator.push(
                                context,
                                MaterialPageRoute(
                                  builder: (context) => BirdDetailScreen(
                                    birdName: predictions[0].label,
                                    confidence: predictions[0].confidence,
                                    imagePath: identification.mediaPath,
                                  ),
                                ),
                              );
                            },
                            icon: const Icon(Icons.info_outline, size: 22),
                            label: const Text(
                              'Learn More About This Bird',
                              style: TextStyle(fontSize: 16, fontWeight: FontWeight.w600),
                            ),
                            style: ElevatedButton.styleFrom(
                              backgroundColor: AppTheme.primary,
                              foregroundColor: Colors.white,
                              padding: const EdgeInsets.symmetric(vertical: 16),
                              shape: RoundedRectangleBorder(
                                borderRadius: BorderRadius.circular(12),
                              ),
                              elevation: 4,
                            ),
                          ),
                        ).animate()
                            .fadeIn(delay: 300.ms)
                            .slideY(begin: 0.2, end: 0),

                        const SizedBox(height: 24),
                        const Divider(),
                        const SizedBox(height: 16),

                        // Location & Time
                        if (identification.location != null) ...[
                          _InfoRow(
                            icon: Icons.location_on,
                            label: 'Location',
                            text: identification.location!,
                          ),
                          const SizedBox(height: 12),
                        ],

                        _InfoRow(
                          icon: Icons.access_time,
                          label: 'Date & Time',
                          text: DateFormat('MMM dd, yyyy - HH:mm').format(
                            identification.timestamp,
                          ),
                        ),

                        const SizedBox(height: 12),

                        _InfoRow(
                          icon: identification.type == 'image'
                              ? Icons.camera_alt
                              : Icons.mic,
                          label: 'Identification Type',
                          text: identification.type == 'image'
                              ? 'Image Recognition'
                              : 'Audio Recognition',
                        ),
                      ],
                    ),
                  ),
                ),
              ),
            ).animate()
                .fadeIn(delay: 100.ms, duration: 500.ms)
                .slideY(begin: 0.1, end: 0),

            // Top Predictions
            Container(
              margin: const EdgeInsets.symmetric(horizontal: 16),
              child: Card(
                child: Padding(
                  padding: const EdgeInsets.all(24),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        'Top Predictions',
                        style: Theme.of(context).textTheme.headlineSmall,
                      ),
                      const SizedBox(height: 16),

                      ...List.generate(
                        predictions.length,
                            (index) => ConfidenceBar(
                          label: predictions[index].label,
                          confidence: predictions[index].confidence,
                          isTopPrediction: index == 0,
                        ),
                      ),
                    ],
                  ),
                ),
              ),
            ).animate()
                .fadeIn(delay: 300.ms, duration: 500.ms)
                .slideY(begin: 0.1, end: 0),

            const SizedBox(height: 24),

            // Action Buttons
            Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  Expanded(
                    child: ElevatedButton.icon(
                      onPressed: () => Navigator.pushNamedAndRemoveUntil(
                        context,
                        '/home',
                            (route) => false,
                      ),
                      icon: const Icon(Icons.home),
                      label: const Text('Home'),
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppTheme.primary,
                      ),
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: () => Navigator.pushNamed(context, '/history'),
                      icon: const Icon(Icons.history),
                      label: const Text('View History'),
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }

  void _shareResults(
      BuildContext context,
      Identification identification,
      List<Prediction> predictions,
      ) {
    HapticFeedback.lightImpact();

    final shareText = '''
Bird Identified! 🦅

Species: ${predictions[0].label}
Confidence: ${(predictions[0].confidence * 100).toStringAsFixed(1)}%
Date: ${DateFormat('MMM dd, yyyy').format(identification.timestamp)}
${identification.location != null ? 'Location: ${identification.location}' : ''}

Identified with Bird Identifier Pro
    ''';

    Clipboard.setData(ClipboardData(text: shareText));

    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(
        content: Text('Results copied to clipboard!'),
        behavior: SnackBarBehavior.floating,
      ),
    );
  }
}

class _MediaPreview extends StatelessWidget {
  final Identification identification;

  const _MediaPreview({required this.identification});

  @override
  Widget build(BuildContext context) {
    return Container(
      height: 300,
      width: double.infinity,
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
          colors: [
            AppTheme.primary,
            AppTheme.primary.withOpacity(0.7),
          ],
        ),
      ),
      child: identification.type == 'image'
          ? Image.file(
        File(identification.mediaPath),
        fit: BoxFit.cover,
      ).animate()
          .fadeIn(duration: 600.ms)
          .scale(begin: const Offset(0.9, 0.9))
          : Center(
        child: Icon(
          Icons.music_note,
          size: 120,
          color: Colors.white.withOpacity(0.7),
        ).animate()
            .fadeIn(duration: 600.ms)
            .scale(curve: Curves.easeOutBack),
      ),
    );
  }
}

class _InfoRow extends StatelessWidget {
  final IconData icon;
  final String label;
  final String text;

  const _InfoRow({
    required this.icon,
    required this.label,
    required this.text,
  });

  @override
  Widget build(BuildContext context) {
    return Row(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Container(
          padding: const EdgeInsets.all(8),
          decoration: BoxDecoration(
            color: AppTheme.primary.withOpacity(0.1),
            borderRadius: BorderRadius.circular(8),
          ),
          child: Icon(
            icon,
            size: 20,
            color: AppTheme.primary,
          ),
        ),
        const SizedBox(width: 12),
        Expanded(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                label,
                style: const TextStyle(
                  fontSize: 12,
                  color: AppTheme.textSecondary,
                  fontWeight: FontWeight.w500,
                ),
              ),
              const SizedBox(height: 4),
              Text(
                text,
                style: Theme.of(context).textTheme.bodyMedium?.copyWith(
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
        ),
      ],
    );
  }
}