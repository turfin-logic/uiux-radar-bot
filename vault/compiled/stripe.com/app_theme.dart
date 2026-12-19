// Auto-compiled by UI/UX Radar Bot (Clean-Room Design Tokens from stripe.com)
import 'package:flutter/material.dart';

class AppDesignTokens {
  static const Color bg = Color(0xFF000000);
  static const Color surface = Color(0xFF010202);
  static const Color textPrimary = Color(0xFFFFFFFF);
  static const Color textMuted = Color(0xFFEE30FB);
  static const Color accent = Color(0xFFFFD601);
  static const String fontFamily = 'sohne-var';

  static ThemeData buildTheme() {
    return ThemeData(
      brightness: Brightness.dark,
      scaffoldBackgroundColor: bg,
      fontFamily: fontFamily,
      colorScheme: const ColorScheme(
        brightness: Brightness.dark,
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
