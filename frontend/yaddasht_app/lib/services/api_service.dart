import 'dart:convert';
import 'package:http/http.dart' as http;

class ApiService {
  // For Android emulator use 10.0.2.2
  // For real phone, replace with your PC's IP like: http://192.168.1.5:8000
  // For Windows desktop, use localhost
  static const String baseUrl = 'http://127.0.0.1:8000';

  static Future<Map<String, dynamic>> registerCaregiver({
    required String fullName,
    required String email,
    required String password,
    required String confirmPassword,
  }) async {
    try {
      final url = Uri.parse('$baseUrl/auth/register');

      final response = await http
          .post(
            url,
            headers: {'Content-Type': 'application/json'},
            body: jsonEncode({
              'full_name': fullName,
              'email': email,
              'password': password,
              'confirm_password': confirmPassword,
            }),
          )
          .timeout(
            const Duration(seconds: 15),
            onTimeout: () =>
                throw Exception('Server timeout. Is the backend running?'),
          );

      final data = jsonDecode(response.body);
      return {
        'statusCode': response.statusCode,
        ...data,
      };
    } catch (e) {
      return {
        'statusCode': 0,
        'success': false,
        'message': 'Cannot connect to server. Make sure Python backend is running.',
        'user_id': '',
      };
    }
  }
}