import 'package:flutter/material.dart';
class AppTheme {
  static const _p = Color(0xFF3D5A80), _s = Color(0xFF98C1D9), _a = Color(0xFFE0A458);
  static ThemeData get dark => ThemeData(useMaterial3: true, brightness: Brightness.dark,
    colorScheme: ColorScheme.dark(primary: _p, secondary: _s, tertiary: _a,
      surface: const Color(0xFF1A1F2E), onSurface: Colors.white),
    scaffoldBackgroundColor: const Color(0xFF0F1520),
    appBarTheme: const AppBarTheme(backgroundColor: Color(0xFF1A1F2E), foregroundColor: Colors.white, elevation: 0),
    cardTheme: CardThemeData(color: const Color(0xFF1A1F2E), elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16),
        side: const BorderSide(color: Color(0xFF2A3040)))),
    navigationBarTheme: NavigationBarThemeData(backgroundColor: const Color(0xFF1A1F2E),
      indicatorColor: _p.withOpacity(0.3),
      labelTextStyle: WidgetStateProperty.all(const TextStyle(fontSize: 12, fontWeight: FontWeight.w500))),
    filledButtonTheme: FilledButtonThemeData(style: FilledButton.styleFrom(backgroundColor: _p,
      foregroundColor: Colors.white, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14))),
    checkboxTheme: CheckboxThemeData(
      fillColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? _s : Colors.transparent),
      checkColor: WidgetStateProperty.all(const Color(0xFF0F1520)),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(4)),
      side: const BorderSide(color: Color(0xFF4A5568), width: 1.5)));
  static ThemeData get light => ThemeData(useMaterial3: true, brightness: Brightness.light,
    colorScheme: ColorScheme.light(primary: _p, secondary: _s, tertiary: _a,
      surface: Colors.white, onSurface: const Color(0xFF1A202C)),
    scaffoldBackgroundColor: const Color(0xFFF7F9FC),
    appBarTheme: const AppBarTheme(backgroundColor: Colors.white, foregroundColor: Color(0xFF1A202C), elevation: 0),
    cardTheme: CardThemeData(color: Colors.white, elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16),
        side: const BorderSide(color: Color(0xFFE2E8F0)))),
    navigationBarTheme: NavigationBarThemeData(backgroundColor: Colors.white,
      indicatorColor: _p.withOpacity(0.15),
      labelTextStyle: WidgetStateProperty.all(const TextStyle(fontSize: 12, fontWeight: FontWeight.w500))),
    filledButtonTheme: FilledButtonThemeData(style: FilledButton.styleFrom(backgroundColor: _p,
      foregroundColor: Colors.white, shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14))),
    checkboxTheme: CheckboxThemeData(
      fillColor: WidgetStateProperty.resolveWith((s) => s.contains(WidgetState.selected) ? _p : Colors.transparent),
      checkColor: WidgetStateProperty.all(Colors.white),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(4)),
      side: const BorderSide(color: Color(0xFFCBD5E0), width: 1.5)));
}
