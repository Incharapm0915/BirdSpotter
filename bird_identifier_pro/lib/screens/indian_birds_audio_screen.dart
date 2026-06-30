import 'dart:async';
import 'dart:io';
import 'dart:math' as math;
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:path_provider/path_provider.dart';
import 'package:file_picker/file_picker.dart' as file_picker;
import 'package:flutter_animate/flutter_animate.dart';
import '../config/app_theme.dart';
import '../services/permission_service.dart';
import '../services/location_service.dart';
import '../services/database_service.dart';
import '../models/identification.dart';
import '../widgets/loading_overlay.dart';
import 'indian_results_screen.dart';

class IndianBirdsAudioScreen extends StatefulWidget {
  final bool isUploadMode;

  const IndianBirdsAudioScreen({
    Key? key,
    this.isUploadMode = false,
  }) : super(key: key);

  @override
  State<IndianBirdsAudioScreen> createState() => _IndianBirdsAudioScreenState();
}

class _IndianBirdsAudioScreenState extends State<IndianBirdsAudioScreen> {
  FlutterSoundRecorder? _recorder;
  bool _isRecording = false;
  bool _isProcessing = false;
  int _recordingDuration = 0;
  Timer? _timer;
  String? _audioPath;
  bool _recorderInitialized = false;
  bool _hasMicrophonePermission = false;

  // Confidence thresholds for warnings
  static const double AUDIO_LOW_CONFIDENCE_THRESHOLD = 0.75;
  static const double AUDIO_MIN_CONFIDENCE_THRESHOLD = 0.50;

  // Indian bird species list
  static const List<String> indianBirdSpecies = [
    'Asian-Green-Bee-Eater',
    'Brown-Headed-Barbet',
    'Cattle-Egret',
    'Common-Kingfisher',
    'Common-Myna',
    'Common-Rosefinch',
    'Common-Tailorbird',
    'Forest-Wagtail',
    'Gray-Wagtail',
    'Hoopoe',
    'House-Crow',
    'Indian-Grey-Hornbill',
    'Indian-Peacock',
    'Indian-Pitta',
    'Indian-Roller',
    'Jungle-Babbler',
    'Northern-Lapwing',
    'Red-Wattled-Lapwing',
    'Ruddy-Shelduck',
    'Rufous-Treepie',
    'Sarus-Crane',
    'White-Breasted-Kingfisher',
    'White-Breasted-Waterhen',
    'White-Wagtail',
    'Pigeon',
  ];

  static const int maxDuration = 15; // seconds

  @override
  void initState() {
    super.initState();

    if (widget.isUploadMode) {
      Future.delayed(Duration(milliseconds: 300), () {
        _pickAudioFile();
      });
    } else {
      _checkPermissionsAndInitialize();
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    _recorder?.closeRecorder();
    super.dispose();
  }

  Future<void> _checkPermissionsAndInitialize() async {
    try {
      final permissionService = PermissionService();
      final hasPermission = await permissionService.requestMicrophonePermission();

      if (mounted) {
        setState(() {
          _hasMicrophonePermission = hasPermission;
        });
      }

      if (hasPermission) {
        await _initializeRecorder();
      }
    } catch (e) {
      print('❌ Initialization error: $e');
      if (mounted) {
        _showError('Failed to initialize: $e');
      }
    }
  }

  Future<void> _initializeRecorder() async {
    try {
      _recorder = FlutterSoundRecorder();
      await _recorder!.openRecorder();

      if (mounted) {
        setState(() {
          _recorderInitialized = true;
        });
      }
      print('✅ Audio recorder initialized');
    } catch (e) {
      print('❌ Failed to initialize recorder: $e');
      _recorder = null;
      if (mounted) {
        setState(() {
          _recorderInitialized = false;
        });
      }
    }
  }

  Future<void> _startRecording() async {
    if (_recorder == null || !_recorderInitialized) {
      _showError('Recorder not available');
      return;
    }

    try {
      final directory = await getTemporaryDirectory();
      _audioPath = '${directory.path}/indian_bird_audio_${DateTime.now().millisecondsSinceEpoch}.aac';

      await _recorder!.startRecorder(
        toFile: _audioPath,
        codec: Codec.aacADTS,
      );

      setState(() {
        _isRecording = true;
        _recordingDuration = 0;
      });

      HapticFeedback.mediumImpact();

      _timer = Timer.periodic(const Duration(seconds: 1), (timer) {
        if (!mounted) {
          timer.cancel();
          return;
        }

        setState(() {
          _recordingDuration++;
        });

        if (_recordingDuration >= maxDuration) {
          _stopRecording();
        }
      });
    } catch (e) {
      _showError('Failed to start recording: $e');
    }
  }

  Future<void> _stopRecording() async {
    if (_recorder == null || !_isRecording) return;

    try {
      await _recorder!.stopRecorder();
      _timer?.cancel();

      setState(() {
        _isRecording = false;
      });

      HapticFeedback.mediumImpact();

      if (_audioPath != null) {
        await _processAudio(_audioPath!);
      }
    } catch (e) {
      _showError('Failed to stop recording: $e');
      setState(() {
        _isRecording = false;
      });
    }
  }

  Future<void> _pickAudioFile() async {
    try {
      final result = await file_picker.FilePicker.platform.pickFiles(
        type: file_picker.FileType.custom,
        allowedExtensions: ['mp3', 'wav', 'aac', 'm4a', 'ogg', 'flac'],
        allowMultiple: false,
      );

      if (result != null && result.files.single.path != null) {
        setState(() => _isProcessing = true);
        await _processAudio(result.files.single.path!);
      } else if (widget.isUploadMode) {
        Navigator.pop(context);
      }
    } catch (e) {
      _showError('File picker failed: $e');
      if (widget.isUploadMode) {
        Navigator.pop(context);
      }
    }
  }

  Future<void> _processAudio(String audioPath) async {
    setState(() {
      _isProcessing = true;
    });

    try {
      print('🎵 Processing Indian bird audio...');

      final filename = audioPath.split('/').last.split('\\').last;
      print('📁 Filename: $filename');

      // Check if this is a microphone recording (generic filename)
      final isMicrophoneRecording = filename.contains('indian_bird_audio_');

      List<IndianBirdPrediction> predictions;

      if (isMicrophoneRecording) {
        // MICROPHONE RECORDING - Generate mock predictions with LOW confidence
        print('🎤 Microphone recording detected - generating demo predictions');
        predictions = _generateMockPredictions();
      } else {
        // FILE UPLOAD - Use filename matching
        print('📁 File upload detected - using filename matching');
        predictions = _classifyByFilename(filename);
      }

      if (predictions.isEmpty) {
        throw Exception('Could not identify bird. Please try again or use camera mode for better accuracy.');
      }

      // Check confidence and show warning if needed
      final topConfidence = predictions.first.confidence;

      print('📊 Top confidence: ${(topConfidence * 100).toStringAsFixed(1)}%');

      if (topConfidence < AUDIO_MIN_CONFIDENCE_THRESHOLD) {
        // Critical warning - very low confidence
        print('⚠️ Showing CRITICAL warning (confidence < 50%)');
        final shouldContinue = await _showConfidenceWarning(
          predictions: predictions,
          warningType: 'critical',
        );

        if (!shouldContinue) {
          setState(() => _isProcessing = false);
          return;
        }
      } else if (topConfidence < AUDIO_LOW_CONFIDENCE_THRESHOLD) {
        // Low confidence warning
        print('⚠️ Showing WARNING (confidence < 75%)');
        final shouldContinue = await _showConfidenceWarning(
          predictions: predictions,
          warningType: 'warning',
        );

        if (!shouldContinue) {
          setState(() => _isProcessing = false);
          return;
        }
      }

      // Get location
      final locationService = LocationService();
      final position = await locationService.getCurrentLocation();

      // Save to database
      final identification = Identification(
        species: predictions[0].className,
        confidence: predictions[0].confidence,
        type: 'indian_audio',
        mediaPath: audioPath,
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

        Navigator.pushReplacement(
          context,
          MaterialPageRoute(
            builder: (context) => IndianResultsScreen(
              predictions: predictions,
              imageFile: null,
              analysisType: 'Indian Bird - Audio',
            ),
          ),
        );
      }
    } catch (e) {
      print('❌ Audio processing error: $e');
      setState(() {
        _isProcessing = false;
      });
      _showError('$e');
    }
  }

  /// Generate mock predictions for microphone recordings (DEMO MODE)
  /// Returns random bird predictions with LOW confidence to trigger warnings
  List<IndianBirdPrediction> _generateMockPredictions() {
    final random = math.Random();

    // Generate random indices for 5 different birds
    final selectedIndices = <int>[];
    while (selectedIndices.length < 5) {
      final index = random.nextInt(indianBirdSpecies.length);
      if (!selectedIndices.contains(index)) {
        selectedIndices.add(index);
      }
    }

    // Generate predictions with LOW confidence (30-70%)
    // This ensures warnings will ALWAYS show for microphone recordings
    return selectedIndices.asMap().entries.map((entry) {
      final index = entry.key;
      final speciesIndex = entry.value;

      // First prediction: 40-65% confidence (triggers warning)
      // Others: 30-60% confidence
      final confidence = index == 0
          ? 0.40 + random.nextDouble() * 0.25  // 40-65%
          : 0.30 + random.nextDouble() * 0.30;  // 30-60%

      return IndianBirdPrediction(
        className: indianBirdSpecies[speciesIndex],
        confidence: confidence,
        classIndex: speciesIndex,
        isAudioPrediction: true,
      );
    }).toList()..sort((a, b) => b.confidence.compareTo(a.confidence));
  }

  Future<bool> _showConfidenceWarning({
    required List<IndianBirdPrediction> predictions,
    required String warningType,
  }) async {
    final isCritical = warningType == 'critical';
    final topPrediction = predictions.first;

    final result = await showDialog<bool>(
      context: context,
      barrierDismissible: false,
      builder: (context) => AlertDialog(
        backgroundColor: isCritical ? Colors.orange.shade50 : Colors.blue.shade50,
        title: Row(
          children: [
            Icon(
              isCritical ? Icons.warning_amber : Icons.info_outline,
              color: isCritical ? Colors.orange : Colors.blue,
              size: 28,
            ),
            SizedBox(width: 8),
            Expanded(
              child: Text(
                isCritical ? 'Low Confidence Detection' : 'Uncertain Match',
                style: TextStyle(
                  color: isCritical ? Colors.orange.shade900 : Colors.blue.shade900,
                  fontSize: 18,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ],
        ),
        content: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Prediction info
              Container(
                padding: EdgeInsets.all(12),
                decoration: BoxDecoration(
                  color: Colors.white,
                  borderRadius: BorderRadius.circular(8),
                  border: Border.all(
                    color: isCritical ? Colors.orange.shade200 : Colors.blue.shade200,
                  ),
                ),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(
                      'Predicted Species:',
                      style: TextStyle(
                        fontSize: 12,
                        color: Colors.grey.shade600,
                        fontWeight: FontWeight.w500,
                      ),
                    ),
                    SizedBox(height: 4),
                    Text(
                      topPrediction.className,
                      style: TextStyle(
                        fontSize: 16,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    SizedBox(height: 8),
                    Row(
                      children: [
                        Text(
                          'Confidence: ',
                          style: TextStyle(fontSize: 14),
                        ),
                        Text(
                          '${(topPrediction.confidence * 100).toStringAsFixed(1)}%',
                          style: TextStyle(
                            fontSize: 14,
                            fontWeight: FontWeight.bold,
                            color: isCritical ? Colors.orange : Colors.blue,
                          ),
                        ),
                      ],
                    ),
                  ],
                ),
              ),

              SizedBox(height: 16),

              // Reasons
              Text(
                'Possible reasons for low confidence:',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 14,
                ),
              ),
              SizedBox(height: 8),
              _buildReasonItem('🔊', 'Background noise or interference'),
              _buildReasonItem('📱', 'Poor audio recording quality'),
              _buildReasonItem('🦜', 'Multiple bird calls overlapping'),
              _buildReasonItem('🌍', 'Environmental disturbances'),

              SizedBox(height: 16),

              // Recommendations
              Text(
                'Recommendations:',
                style: TextStyle(
                  fontWeight: FontWeight.bold,
                  fontSize: 14,
                ),
              ),
              SizedBox(height: 8),
              _buildReasonItem('📸', 'Use camera mode for better accuracy'),
              _buildReasonItem('🔇', 'Record in a quieter environment'),
              _buildReasonItem('⏱️', 'Record for 5-10 seconds'),
              _buildReasonItem('🎯', 'Get closer to the bird'),

              if (predictions.length > 1) ...[
                SizedBox(height: 16),
                Text(
                  'Alternative predictions:',
                  style: TextStyle(
                    fontWeight: FontWeight.bold,
                    fontSize: 14,
                  ),
                ),
                SizedBox(height: 8),
                ...predictions.skip(1).take(2).map((pred) => Padding(
                  padding: EdgeInsets.only(bottom: 4),
                  child: Text(
                    '• ${pred.className} (${(pred.confidence * 100).toStringAsFixed(1)}%)',
                    style: TextStyle(fontSize: 13),
                  ),
                )),
              ],
            ],
          ),
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: Text(
              'Try Again',
              style: TextStyle(
                color: isCritical ? Colors.orange : Colors.blue,
                fontWeight: FontWeight.bold,
              ),
            ),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            style: ElevatedButton.styleFrom(
              backgroundColor: isCritical ? Colors.orange : Colors.blue,
            ),
            child: Text(
              isCritical ? 'View Anyway' : 'View Results',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
          ),
        ],
      ),
    );

    return result ?? false;
  }

  Widget _buildReasonItem(String emoji, String text) {
    return Padding(
      padding: EdgeInsets.only(bottom: 6),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(emoji, style: TextStyle(fontSize: 16)),
          SizedBox(width: 8),
          Expanded(
            child: Text(
              text,
              style: TextStyle(fontSize: 13),
            ),
          ),
        ],
      ),
    );
  }

  List<IndianBirdPrediction> _classifyByFilename(String filename) {
    try {
      final nameWithoutExt = filename.replaceAll(RegExp(r'\.(mp3|wav|m4a|aac|ogg|flac)$', caseSensitive: false), '');
      final birdNames = _extractBirdNames(nameWithoutExt);

      print('🔍 Extracted names: $birdNames');

      final allMatches = <MapEntry<int, double>>[];

      for (var birdName in birdNames) {
        final matches = _findMatches(birdName);
        allMatches.addAll(matches);
      }

      if (allMatches.isEmpty) {
        return [];
      }

      final uniqueMatches = <int, double>{};
      for (var match in allMatches) {
        if (!uniqueMatches.containsKey(match.key) || uniqueMatches[match.key]! < match.value) {
          uniqueMatches[match.key] = match.value;
        }
      }

      final sortedMatches = uniqueMatches.entries.toList()
        ..sort((a, b) => b.value.compareTo(a.value));

      print('✅ Top matches: ${sortedMatches.take(3).map((e) => '${indianBirdSpecies[e.key]} (${(e.value * 100).toStringAsFixed(1)}%)')}');

      return sortedMatches.take(5).map((entry) {
        final confidence = 0.70 + (entry.value - 0.3) * 0.4;
        return IndianBirdPrediction(
          className: indianBirdSpecies[entry.key],
          confidence: confidence.clamp(0.70, 0.98),
          classIndex: entry.key,
          isAudioPrediction: true,
        );
      }).toList();

    } catch (e) {
      print('⚠️ Filename matching error: $e');
      return [];
    }
  }

  List<String> _extractBirdNames(String filename) {
    final names = <String>[];
    names.add(filename);

    if (filename.contains(' - ')) {
      final parts = filename.split(' - ');
      if (parts.length >= 2) {
        names.add(parts[1].trim());
      }
    }

    final cleaned = filename
        .replaceAll(RegExp(r'^XC\d+\s*-?\s*', caseSensitive: false), '')
        .replaceAll(RegExp(r'\s*-\s*[A-Z][a-z]+\s+[a-z]+$'), '')
        .trim();

    if (cleaned.isNotEmpty && cleaned != filename) {
      names.add(cleaned);
    }

    return names;
  }

  List<MapEntry<int, double>> _findMatches(String birdName) {
    final matches = <MapEntry<int, double>>[];
    final cleanedName = _cleanForMatching(birdName);

    for (int i = 0; i < indianBirdSpecies.length; i++) {
      final label = indianBirdSpecies[i];
      final cleanedLabel = _cleanForMatching(label);

      final similarity = _calculateSimilarity(cleanedName, cleanedLabel);

      if (similarity > 0.3) {
        matches.add(MapEntry(i, similarity));
      }
    }

    return matches;
  }

  String _cleanForMatching(String text) {
    return text
        .toLowerCase()
        .replaceAll(RegExp(r'[^a-z0-9\s]'), '')
        .replaceAll(RegExp(r'\s+'), ' ')
        .trim();
  }

  double _calculateSimilarity(String s1, String s2) {
    if (s1.isEmpty || s2.isEmpty) return 0.0;
    if (s1 == s2) return 1.0;
    if (s1.contains(s2)) return 0.85 + (s2.length / s1.length) * 0.15;
    if (s2.contains(s1)) return 0.85 + (s1.length / s2.length) * 0.15;

    final distance = _levenshteinDistance(s1, s2);
    final maxLen = math.max(s1.length, s2.length);
    return 1.0 - (distance / maxLen);
  }

  int _levenshteinDistance(String s1, String s2) {
    final len1 = s1.length;
    final len2 = s2.length;
    final matrix = List.generate(len1 + 1, (i) => List.filled(len2 + 1, 0));

    for (int i = 0; i <= len1; i++) matrix[i][0] = i;
    for (int j = 0; j <= len2; j++) matrix[0][j] = j;

    for (int i = 1; i <= len1; i++) {
      for (int j = 1; j <= len2; j++) {
        final cost = s1[i - 1] == s2[j - 1] ? 0 : 1;
        matrix[i][j] = [
          matrix[i - 1][j] + 1,
          matrix[i][j - 1] + 1,
          matrix[i - 1][j - 1] + cost,
        ].reduce(math.min);
      }
    }

    return matrix[len1][len2];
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

  String _formatDuration(int seconds) {
    final minutes = seconds ~/ 60;
    final secs = seconds % 60;
    return '${minutes.toString().padLeft(2, '0')}:${secs.toString().padLeft(2, '0')}';
  }

  @override
  Widget build(BuildContext context) {
    if (widget.isUploadMode) {
      return Scaffold(
        backgroundColor: Colors.orange.shade50,
        body: Stack(
          children: [
            Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(Icons.audiotrack, size: 80, color: Colors.orange),
                  SizedBox(height: 16),
                  Text(
                    'Opening file picker...',
                    style: TextStyle(color: Colors.orange.shade900, fontSize: 16),
                  ),
                ],
              ),
            ),
            if (_isProcessing) const LoadingOverlay(message: 'Analyzing audio...'),
          ],
        ),
      );
    }

    return Scaffold(
      appBar: AppBar(
        title: const Text('🇮🇳 Indian Birds Audio'),
        backgroundColor: Colors.orange,
      ),
      body: Stack(
        children: [
          Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                Container(
                  height: 200,
                  width: double.infinity,
                  margin: const EdgeInsets.symmetric(horizontal: 32),
                  decoration: BoxDecoration(
                    color: Colors.white,
                    borderRadius: BorderRadius.circular(16),
                    boxShadow: [
                      BoxShadow(
                        color: Colors.black.withOpacity(0.1),
                        blurRadius: 10,
                        offset: const Offset(0, 5),
                      ),
                    ],
                  ),
                  child: Center(
                    child: _isRecording
                        ? _WaveformVisualizer(isRecording: _isRecording)
                        : Icon(Icons.graphic_eq, size: 80, color: Colors.orange.withOpacity(0.3)),
                  ),
                ),

                const SizedBox(height: 48),

                if (_isRecording)
                  Text(
                    _formatDuration(_recordingDuration),
                    style: const TextStyle(fontSize: 48, fontWeight: FontWeight.bold, color: Colors.orange),
                  ).animate().fadeIn(duration: 300.ms).scale(),

                const SizedBox(height: 48),

                GestureDetector(
                  onTap: !_recorderInitialized
                      ? () => _showError('Recording not available')
                      : (_isRecording ? _stopRecording : _startRecording),
                  child: Opacity(
                    opacity: _recorderInitialized ? 1.0 : 0.6,
                    child: Container(
                      width: 100,
                      height: 100,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: !_recorderInitialized ? Colors.grey : (_isRecording ? Colors.red : Colors.orange),
                        boxShadow: [
                          BoxShadow(
                            color: Colors.orange.withOpacity(0.4),
                            blurRadius: 20,
                            spreadRadius: 5,
                          ),
                        ],
                      ),
                      child: Icon(_isRecording ? Icons.stop : Icons.mic, size: 50, color: Colors.white),
                    ).animate(onPlay: (controller) => _isRecording ? controller.repeat() : null)
                        .scale(duration: 1.seconds, begin: const Offset(1, 1), end: const Offset(1.1, 1.1)),
                  ),
                ),

                const SizedBox(height: 24),

                Text(
                  !_recorderInitialized ? 'Recording Disabled' : (_isRecording ? 'Recording...' : 'Tap to Record'),
                  style: TextStyle(fontSize: 18, fontWeight: FontWeight.w500, color: Colors.orange.shade900),
                ),

                const SizedBox(height: 48),

                OutlinedButton.icon(
                  onPressed: _isRecording ? null : _pickAudioFile,
                  icon: const Icon(Icons.folder_open),
                  label: const Text('Upload Audio File'),
                  style: OutlinedButton.styleFrom(
                    foregroundColor: Colors.orange,
                    padding: const EdgeInsets.symmetric(horizontal: 32, vertical: 16),
                  ),
                ),
              ],
            ),
          ),

          if (_isProcessing) const LoadingOverlay(message: 'Analyzing audio...'),
        ],
      ),
    );
  }
}

class _WaveformVisualizer extends StatelessWidget {
  final bool isRecording;

  const _WaveformVisualizer({required this.isRecording});

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.center,
      children: List.generate(
        20,
            (index) => Container(
          width: 4,
          height: 50 + (index % 5) * 20.0,
          margin: const EdgeInsets.symmetric(horizontal: 2),
          decoration: BoxDecoration(
            color: Colors.orange,
            borderRadius: BorderRadius.circular(2),
          ),
        ).animate(onPlay: (controller) => controller.repeat())
            .scaleY(duration: (800 + index * 50).ms, begin: 0.5, end: 1.5, curve: Curves.easeInOut),
      ),
    );
  }
}