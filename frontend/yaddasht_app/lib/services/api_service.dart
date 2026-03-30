import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  static const String baseUrl = 'http://127.0.0.1:8000';

  // ── REGISTER ───────────────────────────────────────────────
  static Future<Map<String, dynamic>> registerCaregiver({
    required String fullName,
    required String email,
    required String password,
    required String confirmPassword,
  }) async {
    try {
      final response = await http
          .post(
            Uri.parse('$baseUrl/auth/register'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({
              'full_name': fullName,
              'email': email,
              'password': password,
              'confirm_password': confirmPassword,
            }),
          )
          .timeout(const Duration(seconds: 15));

      final data = jsonDecode(response.body);
      return {'statusCode': response.statusCode, ...data};
    } catch (e) {
      return {
        'statusCode': 0,
        'success': false,
        'message': 'Cannot connect to server. Make sure Python backend is running.',
        'user_id': '',
      };
    }
  }

  // ── LOGIN ───────────────────────────────────────────────────
  static Future<Map<String, dynamic>> loginCaregiver({
    required String email,
    required String password,
  }) async {
    try {
      final response = await http
          .post(
            Uri.parse('$baseUrl/auth/login'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({
              'email': email,
              'password': password,
            }),
          )
          .timeout(const Duration(seconds: 15));

      final data = jsonDecode(response.body);
      return {'statusCode': response.statusCode, ...data};
    } catch (e) {
      return {
        'statusCode': 0,
        'success': false,
        'message': 'Cannot connect to server. Make sure Python backend is running.',
        'token': '',
        'user_id': '',
        'has_patient_profile': false,
        'full_name': '',
      };
    }
  }

  // ── FORGOT PASSWORD ─────────────────────────────────────────
  static Future<Map<String, dynamic>> forgotPassword({
    required String email,
  }) async {
    try {
      final response = await http
          .post(
            Uri.parse('$baseUrl/auth/forgot-password'),
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({'email': email}),
          )
          .timeout(const Duration(seconds: 15));

      final data = jsonDecode(response.body);
      return {'statusCode': response.statusCode, ...data};
    } catch (e) {
      return {
        'statusCode': 0,
        'success': false,
        'message': 'Cannot connect to server.',
      };
    }
  }
}