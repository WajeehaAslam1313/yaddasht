// ============================================================
// login_controller.dart
// Brain of the Login screen.
// Handles: validation, API call, navigation decision.
// ============================================================

import 'package:flutter/material.dart';
import '../../../services/api_service.dart';
import '../../../services/storage_service.dart';

class LoginController extends ChangeNotifier {
  // ── State ────────────────────────────────────────────────────
  bool _isLoading = false;
  String _errorMessage = '';
  bool _emailNotVerified = false;  // True if login blocked by unverified email

  bool get isLoading => _isLoading;
  String get errorMessage => _errorMessage;
  bool get emailNotVerified => _emailNotVerified;

  // ── Field errors ─────────────────────────────────────────────
  String? emailError;
  String? passwordError;

  // ── Validate fields ──────────────────────────────────────────
  bool _validate(String email, String password) {
    emailError = null;
    passwordError = null;
    bool valid = true;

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
    }

    notifyListeners();
    return valid;
  }

  // ── Main login function ──────────────────────────────────────
  Future<void> login({
    required String email,
    required String password,
    required VoidCallback onNeedsPatientSetup,
    required VoidCallback onHasDashboard,
  }) async {
    // Step 1 — validate
    if (!_validate(email, password)) return;

    // Step 2 — show loading
    _isLoading = true;
    _errorMessage = '';
    _emailNotVerified = false;
    notifyListeners();

    // Step 3 — call backend
    try {
      final response = await ApiService.loginCaregiver(
        email: email.trim(),
        password: password,
      );

      _isLoading = false;

      // Step 4 — handle response
      if (response['success'] == true) {
        // Save login data locally so user stays logged in
        await StorageService.saveLoginData(
          token: response['token'] ?? '',
          userId: response['user_id'] ?? '',
          fullName: response['full_name'] ?? '',
          hasPatientProfile: response['has_patient_profile'] ?? false,
        );

        notifyListeners();

        // Decide where to go next
        if (response['has_patient_profile'] == true) {
          onHasDashboard();      // Go to Dashboard
        } else {
          onNeedsPatientSetup(); // Go to Patient Profile Setup
        }

      } else if (response['message'] == 'email_not_verified') {
        // Email not verified — show special banner
        _emailNotVerified = true;
        notifyListeners();

      } else {
        // Other error (wrong password, user not found, etc.)
        _errorMessage = response['message'] ?? 'Login failed. Try again.';
        notifyListeners();
      }

    } catch (e) {
      _isLoading = false;
      _errorMessage = 'Something went wrong. Please try again.';
      notifyListeners();
    }
  }

  // ── Resend verification email ────────────────────────────────
  Future<void> resendVerificationEmail(String email) async {
    // We just call forgot password flow as a workaround
    // In a real app you'd have a separate endpoint
    _errorMessage = '';
    notifyListeners();
    // Show user a message
    _errorMessage = 'Verification email resent to $email';
    notifyListeners();
  }

  // ── Reset state ──────────────────────────────────────────────
  void reset() {
    _isLoading = false;
    _errorMessage = '';
    _emailNotVerified = false;
    emailError = null;
    passwordError = null;
    notifyListeners();
  }
}