import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../config/app_theme.dart';
import '../services/database_service.dart';
import '../models/identification.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({Key? key}) : super(key: key);

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  List<Identification> _recentIdentifications = [];

  @override
  void initState() {
    super.initState();
    _loadRecentIdentifications();
  }

  Future<void> _loadRecentIdentifications() async {
    try {
      final db = DatabaseService.instance;
      final all = await db.getAll();
      setState(() {
        _recentIdentifications = all.take(5).toList();
      });
    } catch (e) {
      print('Error loading recent identifications: $e');
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: CustomScrollView(
        slivers: [
          // App Bar with Hero Image
          SliverAppBar(
            expandedHeight: 280,
            pinned: true,
            flexibleSpace: FlexibleSpaceBar(
              title: const Text(
                'Chirp & Click',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 22,
                  shadows: [
                    Shadow(
                      color: Colors.black45,
                      blurRadius: 8,
                    ),
                  ],
                ),
              ),
              background: Stack(
                fit: StackFit.expand,
                children: [
                  Container(
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.topLeft,
                        end: Alignment.bottomRight,
                        colors: [
                          AppTheme.primary,
                          AppTheme.primary.withOpacity(0.8),
                          AppTheme.secondary.withOpacity(0.6),
                        ],
                      ),
                    ),
                  ),
                  // Animated bird icons background
                  Positioned(
                    right: -30,
                    bottom: -30,
                    child: Icon(
                      Icons.flutter_dash,
                      size: 220,
                      color: Colors.white.withOpacity(0.1),
                    ).animate(onPlay: (controller) => controller.repeat())
                        .shimmer(duration: 3.seconds, color: Colors.white.withOpacity(0.2)),
                  ),
                  Positioned(
                    left: -50,
                    top: 40,
                    child: Icon(
                      Icons.flutter_dash,
                      size: 140,
                      color: Colors.white.withOpacity(0.08),
                    ).animate(onPlay: (controller) => controller.repeat())
                        .shimmer(duration: 2.5.seconds, color: Colors.white.withOpacity(0.15)),
                  ),
                ],
              ),
            ),
          ),

          // Action Cards
          SliverToBoxAdapter(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const Text(
                    'Identify Birds',
                    style: TextStyle(
                      fontSize: 26,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    'Choose how you want to identify',
                    style: TextStyle(
                      fontSize: 14,
                      color: AppTheme.textSecondary,
                    ),
                  ),
                  const SizedBox(height: 20),

                  // 🆕 NEW: Indian Birds Featured Card
                  Container(
                    margin: EdgeInsets.only(bottom: 16),
                    child: Card(
                      elevation: 6,
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
                      child: InkWell(
                        onTap: () {
                          HapticFeedback.mediumImpact();
                          Navigator.pushNamed(context, '/indian_birds_menu');
                        },
                        borderRadius: BorderRadius.circular(16),
                        child: Container(
                          padding: const EdgeInsets.all(20),
                          decoration: BoxDecoration(
                            borderRadius: BorderRadius.circular(16),
                            gradient: LinearGradient(
                              begin: Alignment.topLeft,
                              end: Alignment.bottomRight,
                              colors: [
                                Colors.orange.shade400,
                                Colors.green.shade600,
                              ],
                            ),
                          ),
                          child: Row(
                            children: [
                              Container(
                                padding: EdgeInsets.all(12),
                                decoration: BoxDecoration(
                                  color: Colors.white.withOpacity(0.3),
                                  borderRadius: BorderRadius.circular(12),
                                ),
                                child: Text('🇮🇳', style: TextStyle(fontSize: 32)),
                              ),
                              SizedBox(width: 16),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    Text(
                                      'Indian Birds',
                                      style: TextStyle(
                                        fontSize: 22,
                                        fontWeight: FontWeight.bold,
                                        color: Colors.white,
                                      ),
                                    ),
                                    SizedBox(height: 4),
                                    Text(
                                      'Specialized 25+ Indian species',
                                      style: TextStyle(
                                        fontSize: 14,
                                        color: Colors.white70,
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                              Icon(
                                Icons.arrow_forward_ios,
                                color: Colors.white,
                                size: 20,
                              ),
                            ],
                          ),
                        ),
                      ),
                    ).animate()
                        .fadeIn(delay: 50.ms, duration: 400.ms)
                        .slideY(begin: 0.2, end: 0)
                        .shimmer(delay: 1.seconds, duration: 2.seconds, color: Colors.white.withOpacity(0.3)),
                  ),

                  // EXISTING: Original Action Buttons Grid (UNCHANGED)
                  GridView.count(
                    crossAxisCount: 2,
                    shrinkWrap: true,
                    physics: const NeverScrollableScrollPhysics(),
                    mainAxisSpacing: 16,
                    crossAxisSpacing: 16,
                    children: [
                      _ActionCard(
                        icon: Icons.camera_alt,
                        title: 'Camera',
                        color: AppTheme.primary,
                        onTap: () => Navigator.pushNamed(context, '/camera'),
                      ).animate()
                          .fadeIn(delay: 100.ms, duration: 400.ms)
                          .slideY(begin: 0.2, end: 0),

                      _ActionCard(
                        icon: Icons.mic,
                        title: 'Audio',
                        color: AppTheme.secondary,
                        onTap: () => Navigator.pushNamed(context, '/audio'),
                      ).animate()
                          .fadeIn(delay: 200.ms, duration: 400.ms)
                          .slideY(begin: 0.2, end: 0),

                      _ActionCard(
                        icon: Icons.history,
                        title: 'History',
                        color: AppTheme.accent,
                        onTap: () => Navigator.pushNamed(context, '/history'),
                      ).animate()
                          .fadeIn(delay: 300.ms, duration: 400.ms)
                          .slideY(begin: 0.2, end: 0),

                      _ActionCard(
                        icon: Icons.info_outline,
                        title: 'About',
                        color: Colors.teal,
                        onTap: () => _showAboutDialog(),
                      ).animate()
                          .fadeIn(delay: 400.ms, duration: 400.ms)
                          .slideY(begin: 0.2, end: 0),
                    ],
                  ),

                  const SizedBox(height: 32),

                  // EXISTING: Recent Identifications (UNCHANGED)
                  if (_recentIdentifications.isNotEmpty) ...[
                    const Text(
                      'Recent Identifications',
                      style: TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 16),

                    SizedBox(
                      height: 120,
                      child: ListView.builder(
                        scrollDirection: Axis.horizontal,
                        itemCount: _recentIdentifications.length,
                        itemBuilder: (context, index) {
                          final identification = _recentIdentifications[index];
                          return _RecentCard(
                            identification: identification,
                            index: index,
                          );
                        },
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  void _showAboutDialog() {
    showDialog(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('About Chirp & Click'),
        content: const Text(
          'Version 1.0.0\n\n'
              'A professional bird identification app using machine learning.\n\n'
              '• 200 North American birds (main model)\n'
              '• 25+ Indian birds (specialized model)\n'
              '• Dual-modal: Image & Audio identification\n\n'
              'Built with Flutter and TensorFlow Lite.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Close'),
          ),
        ],
      ),
    );
  }
}

// EXISTING: Action Card Widget (UNCHANGED)
class _ActionCard extends StatelessWidget {
  final IconData icon;
  final String title;
  final Color color;
  final VoidCallback onTap;

  const _ActionCard({
    required this.icon,
    required this.title,
    required this.color,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      elevation: 4,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: InkWell(
        onTap: () {
          HapticFeedback.mediumImpact();
          onTap();
        },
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
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                  color: Colors.white,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

// EXISTING: Recent Card Widget (UNCHANGED)
class _RecentCard extends StatelessWidget {
  final Identification identification;
  final int index;

  const _RecentCard({
    required this.identification,
    required this.index,
  });

  @override
  Widget build(BuildContext context) {
    return Container(
      width: 180,
      margin: const EdgeInsets.only(right: 12),
      child: Card(
        elevation: 2,
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Row(
                children: [
                  Icon(
                    identification.type == 'image'
                        ? Icons.camera_alt
                        : Icons.mic,
                    size: 16,
                    color: AppTheme.primary,
                  ),
                  const SizedBox(width: 4),
                  Text(
                    '${(identification.confidence * 100).toStringAsFixed(0)}%',
                    style: const TextStyle(
                      fontSize: 12,
                      fontWeight: FontWeight.bold,
                      color: AppTheme.accent,
                    ),
                  ),
                ],
              ),
              const SizedBox(height: 8),
              Text(
                identification.species,
                style: const TextStyle(
                  fontSize: 14,
                  fontWeight: FontWeight.bold,
                ),
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),
            ],
          ),
        ),
      ),
    ).animate()
        .fadeIn(delay: (100 * index).ms, duration: 400.ms)
        .slideX(begin: 0.2, end: 0);
  }
}