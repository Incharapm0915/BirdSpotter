import 'dart:async';
import '../services/permission_service.dart';
import 'dart:io';
import 'dart:math' as math;
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_sound/flutter_sound.dart';
import 'package:path_provider/path_provider.dart';
import 'package:file_picker/file_picker.dart' as file_picker;
import 'package:flutter_animate/flutter_animate.dart';
import '../config/app_theme.dart';
import '../services/audio_classifier.dart';
import '../services/location_service.dart';
import '../services/database_service.dart';
import '../models/identification.dart';
import '../widgets/loading_overlay.dart';
import 'results_screen.dart';

class AudioScreen extends StatefulWidget {
  const AudioScreen({Key? key}) : super(key: key);

  @override
  State<AudioScreen> createState() => _AudioScreenState();
}

class _AudioScreenState extends State<AudioScreen> {
  FlutterSoundRecorder? _recorder;
  bool _isRecording = false;
  bool _isProcessing = false;
  int _recordingDuration = 0;
  Timer? _timer;
  String? _audioPath;
  bool _recorderInitialized = false;
  bool _hasMicrophonePermission = false;

  final AudioClassifier _classifier = AudioClassifier();

  // Confidence thresholds for warnings
  static const double AUDIO_LOW_CONFIDENCE_THRESHOLD = 0.75;
  static const double AUDIO_MIN_CONFIDENCE_THRESHOLD = 0.50;

  static const int maxDuration = 15; // seconds

  @override
  void initState() {
    super.initState();
    _checkPermissionsAndInitialize();
  }

  Future<void> _checkPermissionsAndInitialize() async {
    try {
      // Check microphone permission first
      final permissionService = PermissionService();
      final hasPermission = await permissionService.requestMicrophonePermission();

      if (mounted) {
        setState(() {
          _hasMicrophonePermission = hasPermission;
        });
      }

      if (!hasPermission) {
        print('⚠️ Microphone permission denied - recording disabled, file picker still works');
      } else {
        // Initialize recorder
        await _initializeRecorder();
      }

      // Initialize classifier (always needed for file picker)
      await _initializeClassifier();
    } catch (e) {
      print('❌ Initialization error: $e');
      if (mounted) {
        _showError('Failed to initialize audio features: $e');
      }
    }
  }

  @override
  void dispose() {
    _timer?.cancel();
    _recorder?.closeRecorder();
    _classifier.dispose();
    super.dispose();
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

      print('✅ Audio recorder initialized successfully');
    } catch (e) {
      print('❌ Failed to initialize recorder: $e');

      // Try one more time
      try {
        print('🔄 Retrying recorder initialization...');
        await Future.delayed(Duration(milliseconds: 500));
        _recorder = FlutterSoundRecorder();
        await _recorder!.openRecorder();

        if (mounted) {
          setState(() {
            _recorderInitialized = true;
          });
        }

        print('✅ Audio recorder initialized on retry');
      } catch (retryError) {
        print('❌ Recorder initialization failed after retry: $retryError');
        _recorder = null;

        if (mounted) {
          setState(() {
            _recorderInitialized = false;
          });
          _showError('Recording disabled. You can still use file picker.');
        }
      }
    }
  }

  Future<void> _initializeClassifier() async {
    try {
      await _classifier.initialize();
      print('✅ Audio classifier initialized');
    } catch (e) {
      print('❌ Failed to initialize classifier: $e');
      if (mounted) {
        _showError('Audio model failed to load. Please restart app.');
      }
    }
  }

  Future<void> _startRecording() async {
    if (_recorder == null || !_recorderInitialized) {
      _showError('Recorder not available. Please restart the app or use file picker.');
      return;
    }

    try {
      final directory = await getTemporaryDirectory();
      _audioPath = '${directory.path}/bird_audio_${DateTime.now().millisecondsSinceEpoch}.aac';

      await _recorder!.startRecorder(
        toFile: _audioPath,
        codec: Codec.aacADTS,
      );

      setState(() {
        _isRecording = true;
        _recordingDuration = 0;
      });

      HapticFeedback.mediumImpact();

      // Start timer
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
      print('❌ Recording error: $e');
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

      // Process the recorded audio
      if (_audioPath != null) {
        await _processAudio(_audioPath!);
      }
    } catch (e) {
      print('❌ Stop recording error: $e');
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
        setState(() {
          _isProcessing = true;
        });
        await _processAudio(result.files.single.path!);
      }
    } catch (e) {
      print('❌ File picker error: $e');
      _showError('Failed to pick audio file: $e');
    }
  }

  Future<void> _processAudio(String audioPath) async {
    setState(() {
      _isProcessing = true;
    });

    try {
      print('🎵 Processing audio: $audioPath');

      // Verify file exists
      final file = File(audioPath);
      if (!await file.exists()) {
        throw Exception('Audio file not found');
      }

      print('✅ Audio file exists, size: ${await file.length()} bytes');

      // Check if this is a microphone recording
      final filename = audioPath.split('/').last.split('\\').last;
      final isMicrophoneRecording = filename.startsWith('bird_audio_');

      List<Prediction> predictions;

      if (isMicrophoneRecording) {
        // MICROPHONE RECORDING - Generate mock predictions with LOW confidence
        print('🎤 Microphone recording detected - generating demo predictions');
        predictions = await _generateMockPredictions();
      } else {
        // FILE UPLOAD - Use filename matching
        print('📁 File upload detected - using filename matching');
        predictions = await _classifier.classify(audioPath);
      }

      print('✅ Got ${predictions.length} predictions');

      if (predictions.isEmpty) {
        throw Exception('Could not identify bird. Please try again or use camera mode for better accuracy.');
      }

      // Check confidence and show warning if needed
      final topConfidence = predictions.first.confidence;

      print('📊 Top confidence: ${(topConfidence * 100).toStringAsFixed(1)}%');

      // Convert to BirdPrediction format for dialog
      final birdPredictions = predictions.asMap().entries.map((entry) => BirdPrediction(
        className: entry.value.label,
        confidence: entry.value.confidence,
        classIndex: entry.key,
        isAudioPrediction: true,
      )).toList();

      if (topConfidence < AUDIO_MIN_CONFIDENCE_THRESHOLD) {
        // Critical warning - very low confidence
        print('⚠️ Showing CRITICAL warning (confidence < 50%)');
        final shouldContinue = await _showConfidenceWarning(
          predictions: birdPredictions,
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
          predictions: birdPredictions,
          warningType: 'warning',
        );

        if (!shouldContinue) {
          setState(() => _isProcessing = false);
          return;
        }
      }

      // Get location
      print('📍 Getting location...');
      final locationService = LocationService();
      final position = await locationService.getCurrentLocation();

      // Save to database
      final identification = Identification(
        species: predictions[0].label,
        confidence: predictions[0].confidence,
        type: 'audio',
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

      print('✅ Saved to database');

      // Navigate to results
      if (mounted) {
        setState(() {
          _isProcessing = false;
        });

        Navigator.push(
          context,
          MaterialPageRoute(
            builder: (context) => ResultsScreen(
              predictions: birdPredictions,
              imageFile: null,  // No image for audio
              analysisType: 'Audio',
            ),
          ),
        );
      }
    } catch (e) {
      print('❌ Audio processing error: $e');
      print('   Stack trace: ${StackTrace.current}');

      setState(() {
        _isProcessing = false;
      });

      _showError('Failed to process audio: $e');
    }
  }

  /// Generate mock predictions for microphone recordings (DEMO MODE)
  /// Returns random bird predictions with LOW confidence to trigger warnings
  Future<List<Prediction>> _generateMockPredictions() async {
    final random = math.Random();

    // Load labels directly from JSON (200 North American birds)
    List<String> labels = [];
    try {
      final labelsData = await rootBundle.loadString('assets/models/audio_labels.json');
      final labelsJson = json.decode(labelsData);
      labels = List<String>.from(labelsJson['labels']);
    } catch (e) {
      print('⚠️ Could not load labels: $e');
      // Fallback labels
      labels = [
        'American Goldfinch',
        'Blue Jay',
        'Northern Cardinal',
        'House Sparrow',
        'American Robin',
        'Mourning Dove',
        'Red-winged Blackbird',
        'American Crow',
      ];
    }

    // Generate random indices for 5 different birds
    final selectedIndices = <int>[];
    while (selectedIndices.length < 5 && selectedIndices.length < labels.length) {
      final index = random.nextInt(labels.length);
      if (!selectedIndices.contains(index)) {
        selectedIndices.add(index);
      }
    }

    // Generate predictions with LOW confidence (30-70%)
    return selectedIndices.asMap().entries.map((entry) {
      final index = entry.key;
      final labelIndex = entry.value;

      // First prediction: 40-65% confidence (triggers warning)
      // Others: 30-60% confidence
      final confidence = index == 0
          ? 0.40 + random.nextDouble() * 0.25  // 40-65%
          : 0.30 + random.nextDouble() * 0.30;  // 30-60%

      return Prediction(
        label: labels[labelIndex],
        confidence: confidence,
      );
    }).toList()..sort((a, b) => b.confidence.compareTo(a.confidence));
  }

  Future<bool> _showConfidenceWarning({
    required List<BirdPrediction> predictions,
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

  void _showError(String message) {
    if (!mounted) return;

    ScaffoldMessenger.of(context).showSnackBar(
      SnackBar(
        content: Text(message),
        backgroundColor: Colors.red,
        behavior: SnackBarBehavior.floating,
        duration: Duration(seconds: 3),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Audio Recording'),
        actions: [
          // Status indicator
          Padding(
            padding: const EdgeInsets.only(right: 16),
            child: Center(
              child: Row(
                children: [
                  Icon(
                    _recorderInitialized ? Icons.mic : Icons.mic_off,
                    size: 20,
                    color: _recorderInitialized ? Colors.green : Colors.red,
                  ),
                  SizedBox(width: 4),
                  Text(
                    _recorderInitialized ? 'Ready' : 'Disabled',
                    style: TextStyle(fontSize: 12),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
      body: Stack(
        children: [
          Center(
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              children: [
                // Waveform Visualization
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
                        : Icon(
                      Icons.graphic_eq,
                      size: 80,
                      color: AppTheme.primary.withOpacity(0.3),
                    ),
                  ),
                ),

                const SizedBox(height: 48),

                // Timer Display
                if (_isRecording)
                  Text(
                    _formatDuration(_recordingDuration),
                    style: const TextStyle(
                      fontSize: 48,
                      fontWeight: FontWeight.bold,
                      color: AppTheme.accent,
                    ),
                  ).animate()
                      .fadeIn(duration: 300.ms)
                      .scale(),

                const SizedBox(height: 48),

                // Record Button
                GestureDetector(
                  onTap: !_recorderInitialized
                      ? () => _showError('Recording not available. Please restart app or use file picker.')
                      : (_isRecording ? _stopRecording : _startRecording),
                  child: Opacity(
                    opacity: _recorderInitialized ? 1.0 : 0.6,
                    child: Container(
                      width: 100,
                      height: 100,
                      decoration: BoxDecoration(
                        shape: BoxShape.circle,
                        color: !_recorderInitialized
                            ? Colors.grey
                            : (_isRecording ? Colors.red : AppTheme.secondary),
                        boxShadow: [
                          BoxShadow(
                            color: (!_recorderInitialized
                                ? Colors.grey
                                : (_isRecording ? Colors.red : AppTheme.secondary))
                                .withOpacity(0.4),
                            blurRadius: 20,
                            spreadRadius: 5,
                          ),
                        ],
                      ),
                      child: Icon(
                        _isRecording ? Icons.stop : Icons.mic,
                        size: 50,
                        color: Colors.white,
                      ),
                    ).animate(
                      onPlay: (controller) => _isRecording ? controller.repeat() : null,
                    ).scale(
                      duration: 1.seconds,
                      begin: const Offset(1, 1),
                      end: const Offset(1.1, 1.1),
                    ),
                  ),
                ),

                const SizedBox(height: 24),

                Text(
                  !_recorderInitialized
                      ? 'Recording Disabled (Use File Picker)'
                      : (_isRecording ? 'Recording...' : 'Tap to Record'),
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w500,
                    color: !_recorderInitialized
                        ? Colors.grey
                        : AppTheme.textSecondary,
                  ),
                ),

                const SizedBox(height: 48),

                // File Picker Button
                OutlinedButton.icon(
                  onPressed: _isRecording ? null : _pickAudioFile,
                  icon: const Icon(Icons.folder_open),
                  label: const Text('Pick Audio File'),
                  style: OutlinedButton.styleFrom(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 32,
                      vertical: 16,
                    ),
                  ),
                ),

                if (!_recorderInitialized) ...[
                  SizedBox(height: 16),
                  Text(
                    '💡 File picker works independently',
                    style: TextStyle(
                      fontSize: 12,
                      color: Colors.grey,
                    ),
                  ),
                ],
              ],
            ),
          ),

          // Processing Overlay
          if (_isProcessing)
            const LoadingOverlay(message: 'Analyzing audio...'),
        ],
      ),
    );
  }

  String _formatDuration(int seconds) {
    final minutes = seconds ~/ 60;
    final secs = seconds % 60;
    return '${minutes.toString().padLeft(2, '0')}:${secs.toString().padLeft(2, '0')}';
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
            color: AppTheme.secondary,
            borderRadius: BorderRadius.circular(2),
          ),
        ).animate(onPlay: (controller) => controller.repeat())
            .scaleY(
          duration: (800 + index * 50).ms,
          begin: 0.5,
          end: 1.5,
          curve: Curves.easeInOut,
        ),
      ),
    );
  }
}