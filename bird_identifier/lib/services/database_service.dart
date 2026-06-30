import 'package:sqflite/sqflite.dart';
import 'package:path/path.dart';
import '../models/bird_prediction.dart';
import '../models/identification_history.dart';
import '../utils/constants.dart';

class DatabaseService {
  static final DatabaseService _instance = DatabaseService._internal();
  factory DatabaseService() => _instance;
  DatabaseService._internal();

  Database? _database;

  Future<Database> get database async {
    if (_database != null) return _database!;
    _database = await _initDatabase();
    return _database!;
  }

  Future<Database> _initDatabase() async {
    String path = join(await getDatabasesPath(), AppConstants.dbName);

    return await openDatabase(
      path,
      version: AppConstants.dbVersion,
      onCreate: _onCreate,
    );
  }

  Future<void> _onCreate(Database db, int version) async {
    await db.execute('''
      CREATE TABLE identifications(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        species_name TEXT NOT NULL,
        scientific_name TEXT,
        confidence REAL NOT NULL,
        class_index INTEGER NOT NULL,
        timestamp TEXT NOT NULL,
        image_path TEXT,
        audio_path TEXT,
        latitude REAL,
        longitude REAL
      )
    ''');
  }

  Future<int> insertIdentification(IdentificationHistory history) async {
    final db = await database;
    return await db.insert('identifications', history.toMap());
  }

  Future<List<IdentificationHistory>> getAllIdentifications() async {
    final db = await database;
    final List<Map<String, dynamic>> maps = await db.query(
      'identifications',
      orderBy: 'timestamp DESC',
    );

    return List.generate(maps.length, (i) {
      return IdentificationHistory.fromMap(maps[i]);
    });
  }

  Future<List<IdentificationHistory>> getRecentIdentifications(int limit) async {
    final db = await database;
    final List<Map<String, dynamic>> maps = await db.query(
      'identifications',
      orderBy: 'timestamp DESC',
      limit: limit,
    );

    return List.generate(maps.length, (i) {
      return IdentificationHistory.fromMap(maps[i]);
    });
  }

  Future<int> deleteIdentification(int id) async {
    final db = await database;
    return await db.delete(
      'identifications',
      where: 'id = ?',
      whereArgs: [id],
    );
  }

  Future<int> clearAllHistory() async {
    final db = await database;
    return await db.delete('identifications');
  }

  Future<Map<String, int>> getStatistics() async {
    final db = await database;
    final count = Sqflite.firstIntValue(
        await db.rawQuery('SELECT COUNT(*) FROM identifications')
    ) ?? 0;

    final uniqueSpecies = Sqflite.firstIntValue(
        await db.rawQuery('SELECT COUNT(DISTINCT species_name) FROM identifications')
    ) ?? 0;

    return {
      'total_identifications': count,
      'unique_species': uniqueSpecies,
    };
  }
}
