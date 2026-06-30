import 'package:sqflite/sqflite.dart';
import 'package:path/path.dart';
import '../models/identification.dart';

class DatabaseService {
  static final DatabaseService instance = DatabaseService._init();
  static Database? _database;

  DatabaseService._init();

  Future<Database> get database async {
    if (_database != null) return _database!;
    _database = await _initDB('bird_identifications.db');
    return _database!;
  }

  Future<Database> _initDB(String filePath) async {
    final dbPath = await getDatabasesPath();
    final path = join(dbPath, filePath);

    return await openDatabase(
      path,
      version: 1,
      onCreate: _createDB,
    );
  }

  Future<void> _createDB(Database db, int version) async {
    await db.execute('''
      CREATE TABLE identifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        species TEXT NOT NULL,
        confidence REAL NOT NULL,
        type TEXT NOT NULL,
        media_path TEXT NOT NULL,
        latitude REAL,
        longitude REAL,
        location TEXT,
        timestamp TEXT NOT NULL,
        notes TEXT
      )
    ''');
  }

  Future<int> insert(Identification identification) async {
    final db = await database;
    return await db.insert('identifications', identification.toMap());
  }

  Future<List<Identification>> getAll() async {
    final db = await database;
    final result = await db.query(
      'identifications',
      orderBy: 'timestamp DESC',
    );
    return result.map((map) => Identification.fromMap(map)).toList();
  }

  Future<List<Identification>> search(String query) async {
    final db = await database;
    final result = await db.query(
      'identifications',
      where: 'species LIKE ? OR location LIKE ?',
      whereArgs: ['%$query%', '%$query%'],
      orderBy: 'timestamp DESC',
    );
    return result.map((map) => Identification.fromMap(map)).toList();
  }

  Future<List<Identification>> filterByDate(DateTime start, DateTime end) async {
    final db = await database;
    final result = await db.query(
      'identifications',
      where: 'timestamp BETWEEN ? AND ?',
      whereArgs: [start.toIso8601String(), end.toIso8601String()],
      orderBy: 'timestamp DESC',
    );
    return result.map((map) => Identification.fromMap(map)).toList();
  }

  Future<int> delete(int id) async {
    final db = await database;
    return await db.delete(
      'identifications',
      where: 'id = ?',
      whereArgs: [id],
    );
  }

  Future<void> close() async {
    final db = await database;
    await db.close();
  }
}