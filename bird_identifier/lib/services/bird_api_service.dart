import 'dart:convert';
import 'dart:io';
import 'package:http/http.dart' as http;
import '../models/bird_prediction.dart';

class BirdApiService {
  // iNaturalist API for bird photo identification
  Future<List<BirdPrediction>> identifyBirdFromImage(String imagePath) async {
    try {
      print('📸 Uploading image to iNaturalist API...');

      final url = Uri.parse('https://api.inaturalist.org/v1/computervision/score_image');
      var request = http.MultipartRequest('POST', url);

      // Add image file
      request.files.add(await http.MultipartFile.fromPath('image', imagePath));

      // Add parameters
      request.fields['taxon_id'] = '3'; // Birds only (Aves)

      // Send request
      var response = await request.send();
      var responseData = await response.stream.bytesToString();
      var jsonData = json.decode(responseData);

      print('✅ API Response received');

      List<BirdPrediction> predictions = [];

      if (jsonData['results'] != null) {
        for (var result in jsonData['results']) {
          // Only include birds
          if (result['taxon']['iconic_taxon_name'] == 'Aves' ||
              result['taxon']['ancestor_ids'].contains(3)) {

            predictions.add(BirdPrediction(
              speciesName: result['taxon']['preferred_common_name'] ??
                  result['taxon']['name'],
              scientificName: result['taxon']['name'],
              confidence: (result['combined_score'] as num).toDouble(),
              classIndex: result['taxon']['id'],
              timestamp: DateTime.now(),
              imagePath: imagePath,
            ));
          }
        }
      }

      print('🐦 Found ${predictions.length} bird species');
      return predictions.take(5).toList();

    } catch (e) {
      print('❌ Error identifying bird: $e');
      rethrow;
    }
  }

  // Get bird sounds from Xeno-canto
  Future<List<String>> getBirdSounds(String scientificName) async {
    try {
      print('🎵 Fetching sounds for: $scientificName');

      final url = Uri.parse(
          'https://xeno-canto.org/api/2/recordings?query=${Uri.encodeComponent(scientificName)}'
      );

      final response = await http.get(url);

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        List<String> soundUrls = [];

        if (data['recordings'] != null) {
          for (var recording in data['recordings'].take(3)) {
            soundUrls.add(recording['file']);
          }
        }

        print('🎵 Found ${soundUrls.length} sounds');
        return soundUrls;
      }

      return [];
    } catch (e) {
      print('Error fetching sounds: $e');
      return [];
    }
  }

  // Get bird information from Wikipedia
  Future<Map<String, dynamic>> getBirdInfo(String commonName) async {
    try {
      print('📚 Fetching info for: $commonName');

      final url = Uri.parse(
          'https://en.wikipedia.org/api/rest_v1/page/summary/${Uri.encodeComponent(commonName)}'
      );

      final response = await http.get(url);

      if (response.statusCode == 200) {
        final data = json.decode(response.body);

        return {
          'description': data['extract'] ?? 'No description available',
          'image': data['thumbnail']?['source'] ?? '',
          'url': data['content_urls']?['desktop']?['page'] ?? '',
        };
      }

      return {
        'description': 'Information not available',
        'image': '',
        'url': '',
      };
    } catch (e) {
      print('Error fetching info: $e');
      return {
        'description': 'Information not available',
        'image': '',
        'url': '',
      };
    }
  }

  // Get bird photos from iNaturalist
  Future<List<String>> getBirdPhotos(String scientificName) async {
    try {
      final url = Uri.parse(
          'https://api.inaturalist.org/v1/taxa/autocomplete?q=${Uri.encodeComponent(scientificName)}&iconic_taxa=Aves'
      );

      final response = await http.get(url);

      if (response.statusCode == 200) {
        final data = json.decode(response.body);
        List<String> photoUrls = [];

        if (data['results'] != null && data['results'].isNotEmpty) {
          var taxon = data['results'][0];
          if (taxon['default_photo'] != null) {
            photoUrls.add(taxon['default_photo']['medium_url']);
          }

          if (taxon['taxon_photos'] != null) {
            for (var photo in taxon['taxon_photos'].take(5)) {
              photoUrls.add(photo['photo']['medium_url']);
            }
          }
        }

        return photoUrls;
      }

      return [];
    } catch (e) {
      print('Error fetching photos: $e');
      return [];
    }
  }
}
