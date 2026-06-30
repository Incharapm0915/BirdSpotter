import 'dart:convert';
import 'package:http/http.dart' as http;

class WikipediaService {
  static const String baseUrl = 'https://en.wikipedia.org/w/api.php';

  /// Get bird information from Wikipedia
  Future<BirdWikiInfo?> getBirdInfo(String birdName) async {
    try {
      // Clean bird name for search
      final searchName = birdName.trim();

      // Get page summary
      final summaryUrl = Uri.parse(
        '$baseUrl?action=query&format=json&prop=extracts|pageimages|info&exintro=1&explaintext=1&piprop=thumbnail&pithumbsize=500&inprop=url&titles=$searchName',
      );

      final response = await http.get(summaryUrl);

      if (response.statusCode != 200) {
        print('Wikipedia API error: ${response.statusCode}');
        return null;
      }

      final data = json.decode(response.body);
      final pages = data['query']['pages'] as Map<String, dynamic>;

      if (pages.isEmpty) return null;

      final pageData = pages.values.first;

      // Extract information
      final title = pageData['title'] as String?;
      final extract = pageData['extract'] as String?;
      final thumbnail = pageData['thumbnail']?['source'] as String?;
      final pageUrl = pageData['fullurl'] as String?;

      if (title == null || extract == null) return null;

      // Get additional images
      final images = await _getPageImages(title);

      return BirdWikiInfo(
        title: title,
        summary: extract,
        thumbnailUrl: thumbnail,
        pageUrl: pageUrl ?? '',
        images: images,
      );

    } catch (e) {
      print('Error fetching Wikipedia info: $e');
      return null;
    }
  }

  /// Get multiple images from Wikipedia page
  Future<List<String>> _getPageImages(String title) async {
    try {
      final imagesUrl = Uri.parse(
        '$baseUrl?action=query&format=json&prop=images&titles=$title&imlimit=10',
      );

      final response = await http.get(imagesUrl);

      if (response.statusCode != 200) return [];

      final data = json.decode(response.body);
      final pages = data['query']['pages'] as Map<String, dynamic>;

      if (pages.isEmpty) return [];

      final pageData = pages.values.first;
      final imagesList = pageData['images'] as List<dynamic>?;

      if (imagesList == null) return [];

      final imageUrls = <String>[];

      // Get actual image URLs
      for (var img in imagesList.take(5)) {
        final imgTitle = img['title'] as String;

        // Skip non-image files
        if (!imgTitle.toLowerCase().contains('.jpg') &&
            !imgTitle.toLowerCase().contains('.png') &&
            !imgTitle.toLowerCase().contains('.jpeg')) {
          continue;
        }

        final url = await _getImageUrl(imgTitle);
        if (url != null) {
          imageUrls.add(url);
        }
      }

      return imageUrls;

    } catch (e) {
      print('Error fetching images: $e');
      return [];
    }
  }

  /// Get actual URL of an image file
  Future<String?> _getImageUrl(String imageTitle) async {
    try {
      final url = Uri.parse(
        '$baseUrl?action=query&format=json&prop=imageinfo&iiprop=url&titles=$imageTitle',
      );

      final response = await http.get(url);

      if (response.statusCode != 200) return null;

      final data = json.decode(response.body);
      final pages = data['query']['pages'] as Map<String, dynamic>;

      if (pages.isEmpty) return null;

      final pageData = pages.values.first;
      final imageInfo = pageData['imageinfo'] as List<dynamic>?;

      if (imageInfo == null || imageInfo.isEmpty) return null;

      return imageInfo[0]['url'] as String?;

    } catch (e) {
      return null;
    }
  }
}

class BirdWikiInfo {
  final String title;
  final String summary;
  final String? thumbnailUrl;
  final String pageUrl;
  final List<String> images;

  BirdWikiInfo({
    required this.title,
    required this.summary,
    this.thumbnailUrl,
    required this.pageUrl,
    this.images = const [],
  });
}