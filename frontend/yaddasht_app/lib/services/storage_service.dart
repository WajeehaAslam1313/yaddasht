// ============================================================
// storage_service.dart
// Saves small pieces of data on the device locally.
// We use this to remember if the user is logged in.
// ============================================================

import 'package:shared_preferences/shared_preferences.dart';

class StorageService {
  // Key names — like variable names for stored data
  static const String _tokenKey = 'auth_token';
  static const String _userIdKey = 'user_id';
  static const String _fullNameKey = 'full_name';
  static const String _hasPatientKey = 'has_patient_profile';

  // ── Save login data ─────────────────────────────────────────
  static Future<void> saveLoginData({
    required String token,
    required String userId,
    required String fullName,
    required bool hasPatientProfile,
  }) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_tokenKey, token);
    await prefs.setString(_userIdKey, userId);
    await prefs.setString(_fullNameKey, fullName);
    await prefs.setBool(_hasPatientKey, hasPatientProfile);
  }

  // ── Get saved token ─────────────────────────────────────────
  static Future<String?> getToken() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_tokenKey);
  }

  // ── Get saved user ID ───────────────────────────────────────
  static Future<String?> getUserId() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_userIdKey);
  }

  // ── Get full name ───────────────────────────────────────────
  static Future<String?> getFullName() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getString(_fullNameKey);
  }

  // ── Check if user is logged in ──────────────────────────────
  static Future<bool> isLoggedIn() async {
    final token = await getToken();
    return token != null && token.isNotEmpty;
  }

  // ── Check if patient profile exists ────────────────────────
  static Future<bool> hasPatientProfile() async {
    final prefs = await SharedPreferences.getInstance();
    return prefs.getBool(_hasPatientKey) ?? false;
  }

  // ── Clear all data on logout ────────────────────────────────
  static Future<void> clearAll() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.clear();
    print('✅ Local storage cleared');
  }
}