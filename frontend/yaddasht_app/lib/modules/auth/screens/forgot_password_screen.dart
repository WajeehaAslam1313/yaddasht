import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../controllers/forgot_password_controller.dart';
import '../../../core/app_colors.dart';
import '../../../core/app_text_styles.dart';

class ForgotPasswordScreen extends StatefulWidget {
  const ForgotPasswordScreen({super.key});

  @override
  State<ForgotPasswordScreen> createState() => _ForgotPasswordScreenState();
}

class _ForgotPasswordScreenState extends State<ForgotPasswordScreen> {
  final _emailController = TextEditingController();

  @override
  void dispose() {
    _emailController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (_) => ForgotPasswordController(),
      child: Consumer<ForgotPasswordController>(
        builder: (context, controller, _) {
          return Scaffold(
            backgroundColor: AppColors.background,
            appBar: AppBar(
              backgroundColor: AppColors.background,
              elevation: 0,
              leading: IconButton(
                icon: const Icon(Icons.arrow_back_ios,
                    color: AppColors.textDark),
                onPressed: () => Navigator.pop(context),
              ),
              title: const Text('Reset Password',
                  style: TextStyle(
                      color: AppColors.textDark,
                      fontWeight: FontWeight.bold)),
            ),
            body: Padding(
              padding: const EdgeInsets.all(24.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  const SizedBox(height: 20),

                  // ── Icon ──────────────────────────────────
                  Center(
                    child: Container(
                      width: 80,
                      height: 80,
                      decoration: BoxDecoration(
                        color: AppColors.primary.withOpacity(0.1),
                        shape: BoxShape.circle,
                      ),
                      child: const Icon(Icons.lock_reset,
                          color: AppColors.primary, size: 40),
                    ),
                  ),

                  const SizedBox(height: 24),

                  // ── If email sent — show success ──────────
                  if (controller.emailSent) ...[
                    Center(
                      child: Column(
                        children: [
                          const Icon(Icons.check_circle,
                              color: AppColors.success, size: 60),
                          const SizedBox(height: 16),
                          const Text('Reset Email Sent!',
                              style: AppTextStyles.heading,
                              textAlign: TextAlign.center),
                          const SizedBox(height: 12),
                          Text(
                            'Check ${_emailController.text} for a password reset link.',
                            style: AppTextStyles.subtitle,
                            textAlign: TextAlign.center,
                          ),
                          const SizedBox(height: 32),
                          SizedBox(
                            width: double.infinity,
                            height: 56,
                            child: ElevatedButton(
                              onPressed: () => Navigator.pop(context),
                              style: ElevatedButton.styleFrom(
                                backgroundColor: AppColors.primary,
                                shape: RoundedRectangleBorder(
                                    borderRadius:
                                        BorderRadius.circular(12)),
                              ),
                              child: const Text('Back to Login',
                                  style: AppTextStyles.button),
                            ),
                          )
                        ],
                      ),
                    )
                  ] else ...[
                    // ── Form ─────────────────────────────────
                    const Text('Forgot Password?',
                        style: AppTextStyles.heading),
                    const SizedBox(height: 8),
                    const Text(
                      'Enter your email and we\'ll send you a reset link.',
                      style: AppTextStyles.subtitle,
                    ),
                    const SizedBox(height: 32),

                    // Error message
                    if (controller.errorMessage.isNotEmpty)
                      Container(
                        padding: const EdgeInsets.all(12),
                        margin: const EdgeInsets.only(bottom: 16),
                        decoration: BoxDecoration(
                          color: AppColors.error.withOpacity(0.1),
                          border: Border.all(color: AppColors.error),
                          borderRadius: BorderRadius.circular(8),
                        ),
                        child: Text(controller.errorMessage,
                            style: AppTextStyles.error),
                      ),

                    // Email field
                    const Text('Email Address', style: AppTextStyles.label),
                    const SizedBox(height: 8),
                    Container(
                      decoration: BoxDecoration(
                        color: AppColors.white,
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(
                          color: controller.emailError != null
                              ? AppColors.error
                              : AppColors.inputBorder,
                        ),
                      ),
                      child: TextField(
                        controller: _emailController,
                        keyboardType: TextInputType.emailAddress,
                        style: AppTextStyles.input,
                        decoration: InputDecoration(
                          hintText: 'Enter your email',
                          hintStyle: const TextStyle(
                              color: AppColors.textLight),
                          prefixIcon: const Icon(Icons.email_outlined,
                              color: AppColors.textGrey),
                          border: InputBorder.none,
                          contentPadding: const EdgeInsets.symmetric(
                              horizontal: 16, vertical: 16),
                        ),
                      ),
                    ),
                    if (controller.emailError != null)
                      Padding(
                        padding: const EdgeInsets.only(top: 4, left: 4),
                        child: Text(controller.emailError!,
                            style: AppTextStyles.error),
                      ),

                    const SizedBox(height: 32),

                    // Send button
                    SizedBox(
                      width: double.infinity,
                      height: 56,
                      child: ElevatedButton(
                        onPressed: controller.isLoading
                            ? null
                            : () => controller
                                .sendResetEmail(_emailController.text),
                        style: ElevatedButton.styleFrom(
                          backgroundColor: AppColors.primary,
                          shape: RoundedRectangleBorder(
                              borderRadius: BorderRadius.circular(12)),
                        ),
                        child: controller.isLoading
                            ? const SizedBox(
                                width: 24,
                                height: 24,
                                child: CircularProgressIndicator(
                                    color: Colors.white, strokeWidth: 2))
                            : const Text('Send Reset Link',
                                style: AppTextStyles.button),
                      ),
                    ),
                  ],
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}