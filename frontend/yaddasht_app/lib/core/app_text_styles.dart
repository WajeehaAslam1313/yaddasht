import 'package:flutter/material.dart';
import 'app_colors.dart';

class AppTextStyles {
  static const TextStyle heading = TextStyle(
    fontSize: 28,
    fontWeight: FontWeight.bold,
    color: AppColors.textDark,
  );

  static const TextStyle subtitle = TextStyle(
    fontSize: 16,
    color: AppColors.textGrey,
    height: 1.5,
  );

  static const TextStyle label = TextStyle(
    fontSize: 15,
    fontWeight: FontWeight.w600,
    color: AppColors.textDark,
  );

  static const TextStyle input = TextStyle(
    fontSize: 16,
    color: AppColors.textDark,
  );

  static const TextStyle error = TextStyle(
    fontSize: 13,
    color: AppColors.error,
  );

  static const TextStyle button = TextStyle(
    fontSize: 18,
    fontWeight: FontWeight.bold,
    color: AppColors.white,
  );

  static const TextStyle link = TextStyle(
    fontSize: 15,
    color: AppColors.primary,
    fontWeight: FontWeight.w600,
  );
}