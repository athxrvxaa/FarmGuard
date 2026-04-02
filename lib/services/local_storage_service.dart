import 'package:hive_flutter/hive_flutter.dart';
import '../models/prediction_result.dart';

class LocalStorageService {
  static const String _scanBox = 'scan_history';
  static const int _maxStoredScans = 200;

  static Future<void> init() async {
    await Hive.initFlutter();
    await Hive.openBox<Map>(_scanBox);
  }

  static Box<Map> get _box => Hive.box<Map>(_scanBox);

  /// Save scan result locally (offline-first)
  static Future<void> saveScan(PredictionResult result, {String? imagePath}) async {
    final scanMap = {
      'diseaseClass': result.diseaseClass,
      'diseaseName': result.diseaseName,
      'crop': result.crop,
      'confidence': result.confidence,
      'severity': result.severity,
      'description': result.description,
      'preventionTips': result.preventionTips,
      'date': result.date,
      'imagePath': imagePath,
      'timestamp': DateTime.now().millisecondsSinceEpoch,
      'synced': false,
    };

    await _box.add(scanMap);

    // Keep only the latest N scans to save storage
    if (_box.length > _maxStoredScans) {
      await _box.deleteAt(0);
    }
  }

  /// Get all locally stored scans, newest first
  static List<Map> getAllScans() {
    final scans = _box.values.toList();
    scans.sort((a, b) =>
        (b['timestamp'] as int).compareTo(a['timestamp'] as int));
    return scans;
  }

  /// Convert stored map back to PredictionResult
  static PredictionResult mapToResult(Map scanMap) {
    return PredictionResult(
      diseaseClass: scanMap['diseaseClass'] ?? '',
      diseaseName: scanMap['diseaseName'] ?? 'Unknown',
      crop: scanMap['crop'] ?? 'Unknown',
      confidence: (scanMap['confidence'] ?? 0.0).toDouble(),
      severity: scanMap['severity'] ?? 'Unknown',
      description: scanMap['description'] ?? '',
      preventionTips: List<String>.from(scanMap['preventionTips'] ?? []),
      date: scanMap['date'] ?? '',
    );
  }

  /// Get scan stats for dashboard
  static Map<String, int> getStats() {
    final all = _box.values.toList();
    int healthy = 0, diseased = 0;
    final Map<String, int> diseaseCounts = {};

    for (final scan in all) {
      final severity = scan['severity'] as String? ?? '';
      if (severity == 'Healthy') {
        healthy++;
      } else {
        diseased++;
        final disease = scan['diseaseClass'] as String? ?? 'unknown';
        diseaseCounts[disease] = (diseaseCounts[disease] ?? 0) + 1;
      }
    }

    return {
      'total': all.length,
      'healthy': healthy,
      'diseased': diseased,
    };
  }

  /// Mark scans as synced after Firebase upload
  static Future<void> markSynced(int key) async {
    final scan = _box.get(key);
    if (scan != null) {
      final updated = Map<String, dynamic>.from(scan);
      updated['synced'] = true;
      await _box.put(key, updated);
    }
  }

  static Future<void> clearAll() async => await _box.clear();
}
