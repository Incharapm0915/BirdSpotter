import 'dart:async';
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

  final AudioClassifier _classifier = AudioClassifier();
  static const int maxDuration = 15; // seconds

  @override
  void initState() {
    super.initState();
    _initializeRecorder();
    _initializeClassifier();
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
    } catch (e) {
      _showError('Failed to initialize recorder: $e');
    }
  }

  Future<void> _initializeClassifier() async {
    try {
      await _classifier.initialize();
    } catch (e) {
      _showError('Failed to initialize classifier: $e');
    }
  }

  Future<void> _startRecording() async {
    if (_recorder == null) return;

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

      // Process the recorded audio
      if (_audioPath != null) {
        await _processAudio(_audioPath!);
      }
    } catch (e) {
      _showError('Failed to stop recording: $e');
    }
  }

  Future<void> _pickAudioFile() async {
    try {
      final result = await file_picker.FilePicker.platform.pickFiles(
        type: file_picker.FileType.audio,
      );

      if (result != null && result.files.single.path != null) {
        setState(() {
          _isProcessing = true;
        });
        await _processAudio(result.files.single.path!);
      }
    } catch (e) {
      _showError('Failed to pick audio file: $e');
    }
  }

  Future<void> _processAudio(String audioPath) async {
    setState(() {
      _isProcessing = true;
    });

    try {
      // Classify audio
      final predictions = await _classifier.classify(audioPath);

      if (predictions.isEmpty) {
        throw Exception('No predictions returned');
      }

      // Get location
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

      // Navigate to results
      if (mounted) {
        setState(() {
          _isProcessing = false;
        });

        Navigator.pushNamed(
          context,
          '/results',
          arguments: {
            'predictions': predictions,
            'identification': identification,
          },
        );
      }
    } catch (e) {
      setState(() {
        _isProcessing = false;
      });
      _showError('Failed to process audio: $e');
    }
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

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Audio Recording'),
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
                  onTap: _isRecording ? _stopRecording : _startRecording,
                  child: Container(
                    width: 100,
                    height: 100,
                    decoration: BoxDecoration(
                      shape: BoxShape.circle,
                      color: _isRecording ? Colors.red : AppTheme.secondary,
                      boxShadow: [
                        BoxShadow(
                          color: (_isRecording ? Colors.red : AppTheme.secondary)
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

                const SizedBox(height: 24),

                Text(
                  _isRecording ? 'Recording...' : 'Tap to Record',
                  style: const TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.w500,
                    color: AppTheme.textSecondary,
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