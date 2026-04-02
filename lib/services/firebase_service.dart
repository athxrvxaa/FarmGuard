import 'dart:convert';
import 'package:http/http.dart' as http;
import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import '../models/prediction_result.dart';

class FirebaseService {
  static const String _baseUrl =
      'https://us-central1-farmguard-ai.cloudfunctions.net';

  static final FirebaseFirestore _db = FirebaseFirestore.instance;
  static final FirebaseAuth _auth = FirebaseAuth.instance;

  static String? get currentUserId => _auth.currentUser?.uid;

  /// Save a scan result to Firestore (with optional GPS coords)
  static Future<void> saveScan(
    PredictionResult result, {
    double? latitude,
    double? longitude,
  }) async {
    final userId = currentUserId;
    if (userId == null) return;

    try {
      await _db.collection('scans').add({
        'userId': userId,
        'diseaseClass': result.diseaseClass,
        'diseaseName': result.diseaseName,
        'crop': result.crop,
        'confidence': result.confidence,
        'severity': result.severity,
        'latitude': latitude,
        'longitude': longitude,
        'timestamp': FieldValue.serverTimestamp(),
        'synced': true,
      });
    } catch (e) {
      // Fail silently — offline mode, will sync later
      print('Firebase sync error (will retry): $e');
    }
  }

  /// Fetch scan history for current user
  static Future<List<Map<String, dynamic>>> getUserScans({int limit = 20}) async {
    final userId = currentUserId;
    if (userId == null) return [];

    try {
      final snapshot = await _db
          .collection('scans')
          .where('userId', isEqualTo: userId)
          .orderBy('timestamp', descending: true)
          .limit(limit)
          .get();

      return snapshot.docs.map((doc) {
        final data = doc.data();
        data['id'] = doc.id;
        return data;
      }).toList();
    } catch (e) {
      print('Error fetching scans: $e');
      return [];
    }
  }

  /// Get regional disease outbreak data for heatmap
  static Future<Map<String, dynamic>> getRegionalStats(String region) async {
    try {
      final response = await http.get(
        Uri.parse('$_baseUrl/get_regional_stats?region=$region'),
      );
      if (response.statusCode == 200) {
        return json.decode(response.body) as Map<String, dynamic>;
      }
    } catch (e) {
      print('Error fetching regional stats: $e');
    }
    return {};
  }

  /// Sign in anonymously (for MVP — replace with Google/phone auth later)
  static Future<UserCredential?> signInAnonymously() async {
    try {
      return await _auth.signInAnonymously();
    } catch (e) {
      print('Auth error: $e');
      return null;
    }
  }
}
