import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../models/bird_prediction.dart';
import '../widgets/glass_container.dart';
import '../widgets/confidence_indicator.dart';
import '../utils/constants.dart';
import 'bird_details_screen.dart';

class ResultsScreen extends StatelessWidget {
  final List<BirdPrediction> predictions;
  final String? imagePath;
  final String? audioPath;

  const ResultsScreen({
    Key? key,
    required this.predictions,
    this.imagePath,
    this.audioPath,
  }) : super(key: key);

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
              _buildHeader(context),
              Expanded(
                child: SingleChildScrollView(
                  padding: EdgeInsets.all(20),
                  child: Column(
                    children: [
                      if (imagePath != null) _buildImagePreview(),
                      SizedBox(height: 20),
                      _buildTopPrediction(context),
                      SizedBox(height: 20),
                      _buildAlternativePredictions(context),
                    ],
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildHeader(BuildContext context) {
    return Padding(
      padding: EdgeInsets.all(16),
      child: Row(
        children: [
          IconButton(
            icon: Icon(Icons.arrow_back, color: Colors.white),
            onPressed: () => Navigator.pop(context),
          ),
          Text(
            'Identification Results',
            style: TextStyle(
              color: Colors.white,
              fontSize: 20,
              fontWeight: FontWeight.bold,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildImagePreview() {
    return GlassContainer(
      height: 250,
      child: ClipRRect(
        borderRadius: BorderRadius.circular(20),
        child: Image.file(
          File(imagePath!),
          fit: BoxFit.cover,
        ),
      ),
    ).animate().fadeIn().scale();
  }

  Widget _buildTopPrediction(BuildContext context) {
    final topPred = predictions.first;

    return GestureDetector(
      onTap: () {
        Navigator.push(
          context,
          MaterialPageRoute(
            builder: (context) => BirdDetailsScreen(
              speciesName: topPred.speciesName,
              scientificName: topPred.scientificName,
            ),
          ),
        );
      },
      child: GlassContainer(
        padding: EdgeInsets.all(24),
        child: Column(
          children: [
            Row(
              children: [
                Icon(Icons.star, color: Colors.amber, size: 28),
                SizedBox(width: 8),
                Text(
                  'Top Match',
                  style: TextStyle(
                    color: Colors.white70,
                    fontSize: 14,
                  ),
                ),
              ],
            ),
            SizedBox(height: 16),
            Text(
              topPred.speciesName,
              style: TextStyle(
                color: Colors.white,
                fontSize: 28,
                fontWeight: FontWeight.bold,
              ),
              textAlign: TextAlign.center,
            ),
            SizedBox(height: 8),
            Text(
              topPred.scientificName,
              style: TextStyle(
                color: Colors.white70,
                fontSize: 16,
                fontStyle: FontStyle.italic,
              ),
            ),
            SizedBox(height: 20),
            ConfidenceIndicator(
              confidence: topPred.confidence,
              size: 120,
            ),
            SizedBox(height: 16),
            ElevatedButton.icon(
              onPressed: () {
                Navigator.push(
                  context,
                  MaterialPageRoute(
                    builder: (context) => BirdDetailsScreen(
                      speciesName: topPred.speciesName,
                      scientificName: topPred.scientificName,
                    ),
                  ),
                );
              },
              icon: Icon(Icons.info_outline),
              label: Text('View Details'),
              style: ElevatedButton.styleFrom(
                backgroundColor: Colors.white,
                foregroundColor: AppConstants.primaryGreen,
                padding: EdgeInsets.symmetric(horizontal: 32, vertical: 16),
                shape: RoundedRectangleBorder(
                  borderRadius: BorderRadius.circular(30),
                ),
              ),
            ),
          ],
        ),
      ),
    ).animate().fadeIn(delay: 200.ms).slideY();
  }

  Widget _buildAlternativePredictions(BuildContext context) {
    if (predictions.length <= 1) return SizedBox.shrink();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Padding(
          padding: EdgeInsets.only(left: 8, bottom: 12),
          child: Text(
            'Alternative Matches',
            style: TextStyle(
              color: Colors.white,
              fontSize: 18,
              fontWeight: FontWeight.bold,
            ),
          ),
        ),
        ...predictions.skip(1).map((pred) => _buildAlternativeCard(pred, context)).toList(),
      ],
    );
  }

  Widget _buildAlternativeCard(BirdPrediction prediction, BuildContext context) {
    return Container(
      margin: EdgeInsets.only(bottom: 12),
      child: GlassContainer(
        padding: EdgeInsets.all(16),
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    prediction.speciesName,
                    style: TextStyle(
                      color: Colors.white,
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  Text(
                    prediction.scientificName,
                    style: TextStyle(
                      color: Colors.white70,
                      fontSize: 12,
                      fontStyle: FontStyle.italic,
                    ),
                  ),
                ],
              ),
            ),
            ConfidenceIndicator(
              confidence: prediction.confidence,
              size: 50,
            ),
          ],
        ),
      ),
    ).animate().fadeIn().slideX();
  }
}
