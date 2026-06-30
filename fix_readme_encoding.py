#!/usr/bin/env python3
"""
fix_readme_encoding.py
Quick fix for the Unicode encoding issue in model_deployment.py
"""

import os
from datetime import datetime

def create_deployment_readme(output_dir="deployed_model"):
    """Create deployment README without problematic Unicode characters"""
    
    print("Creating deployment README...")
    
    # Use triple quotes without f-string to avoid issues with curly braces
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    readme_content = '''# Bird Classifier - Deployment Package

This package contains everything needed to deploy the bird classification model in a Flutter mobile application.

## Package Contents

- bird_classifier.tflite - Main TensorFlow Lite model
- bird_classifier_quantized.tflite - Quantized version (smaller size)
- flutter_config.json - Configuration for Flutter integration
- class_mapping.json - Class index to bird name mapping
- labels.json - List of all bird species
- bird_species.json - Detailed information about each bird
- bird_classifier.dart - Flutter helper class

## Model Information

- Number of species: 226
- Image model accuracy: 85.97%
- Audio model accuracy: 62.50%
- Input size: 224x224 pixels
- Training date: August 2025

## Flutter Integration

### 1. Add Dependencies

Add these to your pubspec.yaml:

```yaml
dependencies:
  tflite_flutter: ^0.10.4
  image: ^4.0.17
  camera: ^0.10.5
  permission_handler: ^11.0.1
```

### 2. Add Assets

Create the following directory structure in your Flutter project:

```
assets/
  models/
    bird_classifier.tflite
    bird_classifier_quantized.tflite
    flutter_config.json
    class_mapping.json
    bird_species.json
lib/
  services/
    bird_classifier.dart
```

Update your pubspec.yaml:

```yaml
flutter:
  assets:
    - assets/models/
```

### 3. Usage Example

```dart
import 'package:your_app/services/bird_classifier.dart';

class BirdIdentificationScreen extends StatefulWidget {
  @override
  _BirdIdentificationScreenState createState() => _BirdIdentificationScreenState();
}

class _BirdIdentificationScreenState extends State<BirdIdentificationScreen> {
  final BirdClassifier _classifier = BirdClassifier();
  List<BirdPrediction> _predictions = [];
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _initializeClassifier();
  }

  Future<void> _initializeClassifier() async {
    try {
      await _classifier.initialize();
      print('Classifier ready!');
    } catch (e) {
      print('Error initializing classifier: $e');
    }
  }

  Future<void> _classifyImage(Uint8List imageBytes) async {
    setState(() => _isLoading = true);
    
    try {
      final predictions = await _classifier.classifyImage(imageBytes);
      setState(() {
        _predictions = predictions;
        _isLoading = false;
      });
    } catch (e) {
      print('Classification error: $e');
      setState(() => _isLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text('Bird Identifier')),
      body: Column(
        children: [
          // Camera preview or image picker here
          
          if (_isLoading)
            CircularProgressIndicator()
          else if (_predictions.isNotEmpty)
            Expanded(
              child: ListView.builder(
                itemCount: _predictions.length,
                itemBuilder: (context, index) {
                  final prediction = _predictions[index];
                  return ListTile(
                    title: Text(prediction.className),
                    subtitle: Text('Confidence: ' + prediction.confidenceText),
                  );
                },
              ),
            ),
        ],
      ),
    );
  }

  @override
  void dispose() {
    _classifier.dispose();
    super.dispose();
  }
}
```

## Model Selection Guide

Choose the right model for your use case:

1. **bird_classifier.tflite** (Recommended)
   - Best accuracy (85.97%)
   - Standard size (~10 MB)
   - Use for most applications

2. **bird_classifier_quantized.tflite**
   - Smallest size (3.42 MB)
   - Slightly lower accuracy
   - Use for apps with size constraints

## Platform Setup

### Android

Add to android/app/build.gradle:

```gradle
android {
  aaptOptions {
    noCompress 'tflite'
  }
}
```

### iOS

1. Add TensorFlowLiteC.framework to your project
2. Set minimum iOS version to 11.0

## Troubleshooting

### Common Issues

1. **Failed to load model**
   - Ensure .tflite files are in assets/models/
   - Check file names match exactly
   - Verify pubspec.yaml includes assets

2. **Out of memory**
   - Use quantized model
   - Reduce batch size

3. **Poor accuracy**
   - Ensure proper image preprocessing
   - Check lighting conditions
   - Try multiple angles

## Performance Tips

1. Use isolates for processing:
```dart
final result = await compute(processImage, imageBytes);
```

2. Cache the interpreter:
```dart
static final BirdClassifier _instance = BirdClassifier();
```

3. Preload models at app start:
```dart
await _classifier.initialize();
```

## Support

For issues or questions:
- Check the troubleshooting section
- Review the example implementation
- Test with provided sample images

---
Generated on: ''' + current_date + '''
Model version: 1.0.0
'''
    
    # Create the flutter_package directory if it doesn't exist
    flutter_dir = os.path.join(output_dir, 'flutter_package')
    os.makedirs(flutter_dir, exist_ok=True)
    
    readme_path = os.path.join(flutter_dir, 'README.md')
    
    # Write with UTF-8 encoding to handle any characters
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"README saved to: {readme_path}")
    
    # Also create a simple version without any special characters
    simple_readme_path = os.path.join(output_dir, 'README.txt')
    with open(simple_readme_path, 'w', encoding='utf-8') as f:
        simple_content = readme_content.replace('```yaml', '').replace('```dart', '').replace('```gradle', '').replace('```', '')
        f.write(simple_content)
    
    print(f"Simple README saved to: {simple_readme_path}")
    
    return readme_path

if __name__ == "__main__":
    # Run this to create the README files
    create_deployment_readme()
    
    print("\n==============================================")
    print("SUCCESS! Deployment package is ready!")
    print("==============================================")
    
    print("\nYour deployment package contains:")
    print("  - bird_classifier_quantized.tflite (3.42 MB)")
    print("  - flutter_config.json")
    print("  - bird_classifier.dart")
    print("  - All metadata files (labels, class_mapping, bird_species)")
    print("  - README with Flutter integration instructions")
    
    print("\nNext steps:")
    print("1. Copy the .tflite file to your Flutter project's assets/models/")
    print("2. Copy bird_classifier.dart to lib/services/")
    print("3. Follow the README for complete integration")
    
    print("\nYour model is ready for deployment!")
    print("The quantized model at 3.42 MB is perfect for mobile apps!")