import 'dart:io';
import 'dart:typed_data';
import 'package:image/image.dart' as img;
import 'package:path_provider/path_provider.dart';

class ImageProcessingUtils {
  static Future<String> compressAndSaveImage(String imagePath) async {
    try {
      // Read image
      final imageBytes = File(imagePath).readAsBytesSync();
      img.Image? image = img.decodeImage(imageBytes);

      if (image == null) return imagePath;

      // Resize if too large
      if (image.width > 1024 || image.height > 1024) {
        image = img.copyResize(
          image,
          width: image.width > image.height ? 1024 : null,
          height: image.height > image.width ? 1024 : null,
        );
      }

      // Compress
      final compressedBytes = img.encodeJpg(image, quality: 85);

      // Save to app directory
      final directory = await getApplicationDocumentsDirectory();
      final fileName = 'compressed_${DateTime.now().millisecondsSinceEpoch}.jpg';
      final file = File('${directory.path}/$fileName');
      await file.writeAsBytes(compressedBytes);

      return file.path;
    } catch (e) {
      print('Error compressing image: $e');
      return imagePath;
    }
  }

  static Future<Uint8List?> getImageThumbnail(String imagePath) async {
    try {
      final imageBytes = File(imagePath).readAsBytesSync();
      img.Image? image = img.decodeImage(imageBytes);

      if (image == null) return null;

      // Create thumbnail
      final thumbnail = img.copyResize(image, width: 200);
      return Uint8List.fromList(img.encodeJpg(thumbnail, quality: 80));
    } catch (e) {
      print('Error creating thumbnail: $e');
      return null;
    }
  }
}
