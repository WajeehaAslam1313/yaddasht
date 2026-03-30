import 'package:flutter/material.dart';
import '../../../services/api_service.dart';

class ForgotPasswordController extends ChangeNotifier {
  bool _isLoading = false;
  bool _emailSent = false;
  String _errorMessage = '';
  String? emailError;

  bool get isLoading => _isLoading;
  bool get emailSent => _emailSent;
  String get errorMessage => _errorMessage;

  Future<void> sendResetEmail(String email) async {
    // Validate
    emailError = null;
    if (email.trim().isEmpty) {
      emailError = 'Email is required';
      notifyListeners();
      return;
    }

    _isLoading = true;
    _errorMessage = '';
    notifyListeners();

    try {
      final response = await ApiService.forgotPassword(email: email.trim());
      _isLoading = false;

      if (response['success'] == true) {
        _emailSent = true;
      } else {
        _errorMessage = response['message'] ?? 'Failed to send reset email.';
      }
      notifyListeners();
    } catch (e) {
      _isLoading = false;
      _errorMessage = 'Something went wrong. Please try again.';
      notifyListeners();
    }
  }
}