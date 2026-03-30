import 'package:flutter/material.dart';
import '../../../services/api_service.dart';

class RegisterController extends ChangeNotifier {
  // ── State ────────────────────────────────────────────────────
  bool _isLoading = false;
  String _errorMessage = '';

  bool get isLoading => _isLoading;
  String get errorMessage => _errorMessage;

  // ── Field-level errors ───────────────────────────────────────
  String? nameError;
  String? emailError;
  String? passwordError;
  String? confirmPasswordError;

  // ── Validate fields locally ──────────────────────────────────
  bool _validate(String name, String email, String password, String confirm) {
    nameError = null;
    emailError = null;
    passwordError = null;
    confirmPasswordError = null;

    bool valid = true;

    if (name.trim().isEmpty) {
      nameError = 'Full name is required';
      valid = false;
    }

    if (email.trim().isEmpty) {
      emailError = 'Email is required';
      valid = false;
    } else if (!RegExp(r'^[^@]+@[^@]+\.[^@]+').hasMatch(email.trim())) {
      emailError = 'Enter a valid email address';
      valid = false;
    }

    if (password.isEmpty) {
      passwordError = 'Password is required';
      valid = false;
    } else if (password.length < 8) {
      passwordError = 'Password must be at least 8 characters';
      valid = false;
    }

    if (confirm.isEmpty) {
      confirmPasswordError = 'Please confirm your password';
      valid = false;
    } else if (password != confirm) {
      confirmPasswordError = 'Passwords do not match';
      valid = false;
    }

    notifyListeners();
    return valid;
  }

  // ── Main register function ───────────────────────────────────
  Future<void> register({
    required String name,
    required String email,
    required String password,
    required String confirmPassword,
    required VoidCallback onSuccess,
  }) async {
    // Step 1 — validate locally
    if (!_validate(name, email, password, confirmPassword)) return;

    // Step 2 — show loading
    _isLoading = true;
    _errorMessage = '';
    notifyListeners();

    // Step 3 — call Python backend
    try {
      final response = await ApiService.registerCaregiver(
        fullName: name.trim(),
        email: email.trim(),
        password: password,
        confirmPassword: confirmPassword,
      );

      _isLoading = false;

      if (response['success'] == true) {
        notifyListeners();
        onSuccess();
      } else {
        _errorMessage = response['message'] ?? 'Registration failed. Try again.';
        notifyListeners();
      }
    } catch (e) {
      _isLoading = false;
      _errorMessage = 'Something went wrong. Please try again.';
      notifyListeners();
    }
  }
}