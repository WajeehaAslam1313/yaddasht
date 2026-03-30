import 'package:flutter/material.dart';
import 'modules/auth/screens/register_screen.dart';
import 'core/app_colors.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  runApp(const ForgetMeNotApp());
}

class ForgetMeNotApp extends StatelessWidget {
  const ForgetMeNotApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'ForgetMeNot',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        colorScheme: ColorScheme.fromSeed(seedColor: AppColors.primary),
        useMaterial3: true,
      ),
      home: const RegisterScreen(),
    );
  }
}