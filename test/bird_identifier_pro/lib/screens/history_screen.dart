import 'dart:io';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:flutter_animate/flutter_animate.dart';
import 'package:intl/intl.dart';
import '../config/app_theme.dart';
import '../services/database_service.dart';
import '../models/identification.dart';

class HistoryScreen extends StatefulWidget {
  const HistoryScreen({Key? key}) : super(key: key);

  @override
  State<HistoryScreen> createState() => _HistoryScreenState();
}

class _HistoryScreenState extends State<HistoryScreen> {
  List<Identification> _identifications = [];
  List<Identification> _filteredIdentifications = [];
  bool _isLoading = true;
  String _searchQuery = '';

  @override
  void initState() {
    super.initState();
    _loadHistory();
  }

  Future<void> _loadHistory() async {
    setState(() {
      _isLoading = true;
    });

    try {
      final db = DatabaseService.instance;
      final identifications = await db.getAll();

      setState(() {
        _identifications = identifications;
        _filteredIdentifications = identifications;
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _isLoading = false;
      });
      _showError('Failed to load history: $e');
    }
  }

  void _searchIdentifications(String query) {
    setState(() {
      _searchQuery = query;
      if (query.isEmpty) {
        _filteredIdentifications = _identifications;
      } else {
        _filteredIdentifications = _identifications
            .where((id) =>
        id.species.toLowerCase().contains(query.toLowerCase()) ||
            (id.location?.toLowerCase().contains(query.toLowerCase()) ?? false))
            .toList();
      }
    });
  }

  Future<void> _deleteIdentification(int id, int index) async {
    try {
      final db = DatabaseService.instance;
      await db.delete(id);

      setState(() {
        _identifications.removeWhere((item) => item.id == id);
        _filteredIdentifications.removeAt(index);
      });

      HapticFeedback.mediumImpact();

      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(
          content: Text('Deleted successfully'),
          behavior: SnackBarBehavior.floating,
        ),
      );
    } catch (e) {
      _showError('Failed to delete: $e');
    }
  }

  void _showError(String message) {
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
        title: const Text('Identification History'),
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(70),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: TextField(
              onChanged: _searchIdentifications,
              decoration: InputDecoration(
                hintText: 'Search by species or location...',
                prefixIcon: const Icon(Icons.search),
                filled: true,
                fillColor: Colors.white,
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                  borderSide: BorderSide.none,
                ),
              ),
            ),
          ),
        ),
      ),
      body: RefreshIndicator(
        onRefresh: _loadHistory,
        child: _isLoading
            ? const Center(
          child: CircularProgressIndicator(
            valueColor: AlwaysStoppedAnimation<Color>(AppTheme.primary),
          ),
        )
            : _filteredIdentifications.isEmpty
            ? _EmptyState(searchQuery: _searchQuery)
            : ListView.builder(
          padding: const EdgeInsets.all(16),
          itemCount: _filteredIdentifications.length,
          itemBuilder: (context, index) {
            final identification = _filteredIdentifications[index];
            return _HistoryCard(
              identification: identification,
              index: index,
              onDelete: () => _deleteIdentification(
                identification.id!,
                index,
              ),
            );
          },
        ),
      ),
    );
  }
}

class _HistoryCard extends StatelessWidget {
  final Identification identification;
  final int index;
  final VoidCallback onDelete;

  const _HistoryCard({
    required this.identification,
    required this.index,
    required this.onDelete,
  });

  @override
  Widget build(BuildContext context) {
    return Dismissible(
      key: Key(identification.id.toString()),
      direction: DismissDirection.endToStart,
      background: Container(
        alignment: Alignment.centerRight,
        padding: const EdgeInsets.only(right: 20),
        decoration: BoxDecoration(
          color: Colors.red,
          borderRadius: BorderRadius.circular(16),
        ),
        child: const Icon(
          Icons.delete,
          color: Colors.white,
          size: 32,
        ),
      ),
      onDismissed: (_) => onDelete(),
      child: Card(
        margin: const EdgeInsets.only(bottom: 12),
        elevation: 2,
        child: InkWell(
          onTap: () => _showDetails(context),
          borderRadius: BorderRadius.circular(16),
          child: Padding(
            padding: const EdgeInsets.all(16),
            child: Row(
              children: [
                // Thumbnail
                ClipRRect(
                  borderRadius: BorderRadius.circular(12),
                  child: Container(
                    width: 80,
                    height: 80,
                    color: AppTheme.primary.withOpacity(0.1),
                    child: identification.type == 'image'
                        ? Image.file(
                      File(identification.mediaPath),
                      fit: BoxFit.cover,
                      errorBuilder: (_, __, ___) => const Icon(
                        Icons.image_not_supported,
                        color: AppTheme.textSecondary,
                      ),
                    )
                        : const Icon(
                      Icons.music_note,
                      size: 40,
                      color: AppTheme.primary,
                    ),
                  ),
                ),

                const SizedBox(width: 16),

                // Details
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // Species Name
                      Text(
                        identification.species,
                        style: const TextStyle(
                          fontSize: 16,
                          fontWeight: FontWeight.bold,
                        ),
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                      ),

                      const SizedBox(height: 4),

                      // Confidence
                      Text(
                        'Confidence: ${(identification.confidence * 100).toStringAsFixed(1)}%',
                        style: TextStyle(
                          fontSize: 14,
                          color: AppTheme.accent,
                          fontWeight: FontWeight.w600,
                        ),
                      ),

                      const SizedBox(height: 4),

                      // Date
                      Text(
                        DateFormat('MMM dd, yyyy - HH:mm').format(
                          identification.timestamp,
                        ),
                        style: const TextStyle(
                          fontSize: 12,
                          color: AppTheme.textSecondary,
                        ),
                      ),

                      // Location
                      if (identification.location != null) ...[
                        const SizedBox(height: 2),
                        Row(
                          children: [
                            const Icon(
                              Icons.location_on,
                              size: 12,
                              color: AppTheme.textSecondary,
                            ),
                            const SizedBox(width: 4),
                            Expanded(
                              child: Text(
                                identification.location!,
                                style: const TextStyle(
                                  fontSize: 11,
                                  color: AppTheme.textSecondary,
                                ),
                                maxLines: 1,
                                overflow: TextOverflow.ellipsis,
                              ),
                            ),
                          ],
                        ),
                      ],
                    ],
                  ),
                ),

                // Type Icon
                Icon(
                  identification.type == 'image'
                      ? Icons.camera_alt
                      : Icons.mic,
                  color: AppTheme.primary,
                ),
              ],
            ),
          ),
        ),
      ).animate()
          .fadeIn(delay: (50 * index).ms, duration: 300.ms)
          .slideX(begin: -0.1, end: 0),
    );
  }

  void _showDetails(BuildContext context) {
    HapticFeedback.lightImpact();

    showModalBottomSheet(
      context: context,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (context) => Container(
        padding: const EdgeInsets.all(24),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              identification.species,
              style: Theme.of(context).textTheme.titleLarge,
            ),
            const SizedBox(height: 16),
            _DetailRow(
              icon: Icons.analytics,
              label: 'Confidence',
              value: '${(identification.confidence * 100).toStringAsFixed(1)}%',
            ),
            _DetailRow(
              icon: Icons.access_time,
              label: 'Date',
              value: DateFormat('MMM dd, yyyy - HH:mm').format(
                identification.timestamp,
              ),
            ),
            if (identification.location != null)
              _DetailRow(
                icon: Icons.location_on,
                label: 'Location',
                value: identification.location!,
              ),
            _DetailRow(
              icon: identification.type == 'image'
                  ? Icons.camera_alt
                  : Icons.mic,
              label: 'Type',
              value: identification.type == 'image'
                  ? 'Image'
                  : 'Audio',
            ),
            const SizedBox(height: 16),
            SizedBox(
              width: double.infinity,
              child: ElevatedButton(
                onPressed: () => Navigator.pop(context),
                child: const Text('Close'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

class _DetailRow extends StatelessWidget {
  final IconData icon;
  final String label;
  final String value;

  const _DetailRow({
    required this.icon,
    required this.label,
    required this.value,
  });

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 8),
      child: Row(
        children: [
          Icon(icon, size: 20, color: AppTheme.primary),
          const SizedBox(width: 12),
          Text(
            '$label: ',
            style: const TextStyle(
              fontWeight: FontWeight.bold,
            ),
          ),
          Expanded(
            child: Text(
              value,
              style: const TextStyle(
                color: AppTheme.textSecondary,
              ),
            ),
          ),
        ],
      ),
    );
  }
}

class _EmptyState extends StatelessWidget {
  final String searchQuery;

  const _EmptyState({required this.searchQuery});

  @override
  Widget build(BuildContext context) {
    return Center(
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Icon(
            searchQuery.isEmpty ? Icons.history : Icons.search_off,
            size: 100,
            color: AppTheme.textSecondary.withOpacity(0.5),
          ).animate()
              .fadeIn(duration: 600.ms)
              .scale(curve: Curves.easeOutBack),

          const SizedBox(height: 24),

          Text(
            searchQuery.isEmpty
                ? 'No identifications yet'
                : 'No results found',
            style: const TextStyle(
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: AppTheme.textSecondary,
            ),
          ),

          const SizedBox(height: 8),

          Text(
            searchQuery.isEmpty
                ? 'Start identifying birds to see your history'
                : 'Try a different search term',
            style: const TextStyle(
              fontSize: 14,
              color: AppTheme.textSecondary,
            ),
            textAlign: TextAlign.center,
          ),

          if (searchQuery.isEmpty) ...[
            const SizedBox(height: 32),
            ElevatedButton.icon(
              onPressed: () => Navigator.pushNamed(context, '/camera'),
              icon: const Icon(Icons.camera_alt),
              label: const Text('Start Identifying'),
            ),
          ],
        ],
      ),
    );
  }
}