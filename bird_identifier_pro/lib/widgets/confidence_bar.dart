import 'package:flutter/material.dart';
import 'package:flutter_animate/flutter_animate.dart';
import '../config/app_theme.dart';

class ConfidenceBar extends StatelessWidget {
  final String label;
  final double confidence;
  final bool isTopPrediction;

  const ConfidenceBar({
    Key? key,
    required this.label,
    required this.confidence,
    this.isTopPrediction = false,
  }) : super(key: key);

  @override
  Widget build(BuildContext context) {
    final percentage = (confidence * 100).toStringAsFixed(1);

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              Expanded(
                child: Text(
                  label,
                  style: TextStyle(
                    fontSize: isTopPrediction ? 18 : 14,
                    fontWeight: isTopPrediction ? FontWeight.bold : FontWeight.w500,
                    color: isTopPrediction ? AppTheme.primary : AppTheme.textPrimary,
                  ),
                ),
              ),
              Text(
                '$percentage%',
                style: TextStyle(
                  fontSize: isTopPrediction ? 18 : 14,
                  fontWeight: FontWeight.bold,
                  color: isTopPrediction ? AppTheme.accent : AppTheme.textSecondary,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(8),
            child: LinearProgressIndicator(
              value: confidence,
              minHeight: isTopPrediction ? 12 : 8,
              backgroundColor: Colors.grey[200],
              valueColor: AlwaysStoppedAnimation<Color>(
                isTopPrediction ? AppTheme.accent : AppTheme.secondary,
              ),
            ).animate().scaleX(
              duration: 800.ms,
              curve: Curves.easeOutCubic,
              begin: 0,
              end: 1,
            ),
          ),
        ],
      ),
    );
  }
}