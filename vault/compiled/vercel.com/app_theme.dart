// Auto-compiled by UI/UX Radar Bot (Clean-Room Design Tokens from vercel.com)
import 'package:flutter/material.dart';

class AppDesignTokens {
  static const Color bg = Color(0xFFFFFFFF);
  static const Color surface = Color(0xFFFAFAFA);
  static const Color textPrimary = Color(0xFF000000);
  static const Color textMuted = Color(0xFFEAEAEA);
  static const Color accent = Color(0xFFDE2670);
  static const String fontFamily = 'Geist Mono';

  static ThemeData buildTheme() {
    return ThemeData(
      brightness: Brightness.light,
      scaffoldBackgroundColor: bg,
      fontFamily: fontFamily,
      colorScheme: const ColorScheme(
        brightness: Brightness.light,
        primary: accent,
        onPrimary: Colors.white,
        secondary: accent,
        onSecondary: Colors.white,
        error: Color(0xFFEF4444),
        onError: Colors.white,
        surface: surface,
        onSurface: textPrimary,
      ),
    );
  }
}
