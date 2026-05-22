#!/usr/bin/env python3
"""
睡眠ログアプリ セットアップスクリプト
使い方: クローンした sample/ ディレクトリで実行
  python3 setup_sleep_tracker.py
"""

import os
import subprocess

def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True) if os.path.dirname(path) else None
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"  ✓ {path}")

print("🌙 睡眠ログアプリ セットアップ開始...")
print()

# ────────────────────────────────────────
# pubspec.yaml
# ────────────────────────────────────────
write("pubspec.yaml", """\
name: sleep_tracker
description: 睡眠ログ追跡アプリ - 科学的な睡眠衛生に基づくチェックリストで快眠をサポート
publish_to: 'none'
version: 1.0.0+1

environment:
  sdk: '>=3.3.0 <4.0.0'

dependencies:
  flutter:
    sdk: flutter
  shared_preferences: ^2.3.3
  provider: ^6.1.2
  intl: ^0.19.0
  fl_chart: ^0.68.0
  uuid: ^4.4.0

dev_dependencies:
  flutter_test:
    sdk: flutter
  flutter_lints: ^4.0.0

flutter:
  uses-material-design: true
""")

write("analysis_options.yaml", """\
include: package:flutter_lints/flutter.yaml

linter:
  rules:
    prefer_const_constructors: true
    prefer_const_literals_to_create_immutables: true
    avoid_print: true
""")

# ────────────────────────────────────────
# models
# ────────────────────────────────────────
write("lib/models/sleep_log.dart", """\
import 'dart:convert';

class SleepLog {
  final String id;
  final DateTime date;
  final DateTime? bedtime;
  final DateTime? wakeTime;
  final int qualityRating; // 1-5
  final Map<String, bool> checklistResults;
  final String? notes;
  final DateTime createdAt;

  const SleepLog({
    required this.id,
    required this.date,
    this.bedtime,
    this.wakeTime,
    required this.qualityRating,
    required this.checklistResults,
    this.notes,
    required this.createdAt,
  });

  Duration? get sleepDuration {
    if (bedtime == null || wakeTime == null) return null;
    var wake = wakeTime!;
    if (wake.isBefore(bedtime!)) {
      wake = wake.add(const Duration(days: 1));
    }
    return wake.difference(bedtime!);
  }

  double get checklistScore {
    if (checklistResults.isEmpty) return 0;
    final checked = checklistResults.values.where((v) => v).length;
    return checked / checklistResults.length * 100;
  }

  int get checkedCount => checklistResults.values.where((v) => v).length;
  int get totalItems => checklistResults.length;

  SleepLog copyWith({
    String? id, DateTime? date, DateTime? bedtime, DateTime? wakeTime,
    int? qualityRating, Map<String, bool>? checklistResults,
    String? notes, DateTime? createdAt,
  }) {
    return SleepLog(
      id: id ?? this.id, date: date ?? this.date,
      bedtime: bedtime ?? this.bedtime, wakeTime: wakeTime ?? this.wakeTime,
      qualityRating: qualityRating ?? this.qualityRating,
      checklistResults: checklistResults ?? this.checklistResults,
      notes: notes ?? this.notes, createdAt: createdAt ?? this.createdAt,
    );
  }

  Map<String, dynamic> toJson() => {
    'id': id, 'date': date.toIso8601String(),
    'bedtime': bedtime?.toIso8601String(), 'wakeTime': wakeTime?.toIso8601String(),
    'qualityRating': qualityRating, 'checklistResults': checklistResults,
    'notes': notes, 'createdAt': createdAt.toIso8601String(),
  };

  factory SleepLog.fromJson(Map<String, dynamic> json) {
    return SleepLog(
      id: json['id'] as String,
      date: DateTime.parse(json['date'] as String),
      bedtime: json['bedtime'] != null ? DateTime.parse(json['bedtime'] as String) : null,
      wakeTime: json['wakeTime'] != null ? DateTime.parse(json['wakeTime'] as String) : null,
      qualityRating: json['qualityRating'] as int,
      checklistResults: Map<String, bool>.from(json['checklistResults'] as Map<String, dynamic>),
      notes: json['notes'] as String?,
      createdAt: DateTime.parse(json['createdAt'] as String),
    );
  }

  static SleepLog fromJsonString(String s) =>
      SleepLog.fromJson(jsonDecode(s) as Map<String, dynamic>);
  String toJsonString() => jsonEncode(toJson());
}
""")

write("lib/models/checklist_item.dart", """\
enum ChecklistCategory { beforeBed, daytime, morningResult }

class ChecklistItem {
  final String id;
  final String title;
  final String description;
  final ChecklistCategory category;

  const ChecklistItem({
    required this.id, required this.title,
    required this.description, required this.category,
  });
}
""")

# ────────────────────────────────────────
# data
# ────────────────────────────────────────
write("lib/data/checklist_data.dart", """\
// 睡眠衛生（Sleep Hygiene）科学に基づく独自作成のチェックリスト
import '../models/checklist_item.dart';

const List<ChecklistItem> defaultChecklistItems = [
  // ---- 就寝前チェック ----
  ChecklistItem(id: 'caffeine', title: 'カフェインを控えた',
    description: '就寝3時間前以降にコーヒー・緑茶・エナジードリンクなどを摂っていない',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'alcohol', title: 'アルコールを控えた',
    description: '就寝1時間前以降にアルコールを摂っていない（深い睡眠を妨げる）',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'meal_timing', title: '夕食のタイミングを守った',
    description: '就寝3時間前以降に重い食事・間食をしていない',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'screen_light', title: 'ブルーライトを避けた',
    description: '就寝1時間前以降にスマートフォン・PC・テレビの強い光を浴びていない',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'bath', title: '入浴した',
    description: '就寝1〜2時間前に38〜40℃のぬるめのお湯で10〜20分入浴した',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'dark_room', title: '寝室を暗くした',
    description: '遮光カーテンや眼帯などで寝室を十分に暗くした',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'room_temp', title: '寝室の室温を調整した',
    description: '寝室の室温を18〜22℃程度に調整した',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'mind_dump', title: '心配事を書き出した',
    description: '就寝前に明日の不安や気になることをノートや紙に書き出した',
    category: ChecklistCategory.beforeBed),
  // ---- 日中の行動チェック ----
  ChecklistItem(id: 'morning_light', title: '朝の光を浴びた',
    description: '起床後30分以内に日光または明るい光（2500ルクス以上）を浴びた',
    category: ChecklistCategory.daytime),
  ChecklistItem(id: 'wake_consistency', title: '起床時刻が一定だった',
    description: '昨日と今日の起床時刻のずれが30分以内に収まっている',
    category: ChecklistCategory.daytime),
  ChecklistItem(id: 'exercise', title: '日中に運動した',
    description: '日中に20分以上の軽い有酸素運動（ウォーキング等）をした',
    category: ChecklistCategory.daytime),
  ChecklistItem(id: 'nap', title: '仮眠は適切だった',
    description: '日中に仮眠をとった場合、午後3時前・20分以内に収めた',
    category: ChecklistCategory.daytime),
  // ---- 今朝の結果チェック ----
  ChecklistItem(id: 'sleep_duration', title: '十分な睡眠時間を確保した',
    description: '昨夜の睡眠時間は7〜9時間だった',
    category: ChecklistCategory.morningResult),
  ChecklistItem(id: 'wake_feeling', title: 'すっきりと目覚めた',
    description: '目覚めたとき、身体のだるさや強い眠気が少なかった',
    category: ChecklistCategory.morningResult),
];

extension ChecklistCategoryLabel on ChecklistCategory {
  String get label {
    switch (this) {
      case ChecklistCategory.beforeBed: return '就寝前チェック';
      case ChecklistCategory.daytime: return '日中の行動チェック';
      case ChecklistCategory.morningResult: return '今朝の結果チェック';
    }
  }
  String get emoji {
    switch (this) {
      case ChecklistCategory.beforeBed: return '🌙';
      case ChecklistCategory.daytime: return '☀️';
      case ChecklistCategory.morningResult: return '🌅';
    }
  }
}
""")

# ────────────────────────────────────────
# services
# ────────────────────────────────────────
write("lib/services/storage_service.dart", """\
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/sleep_log.dart';

class StorageService {
  static const _logsKey = 'sleep_logs';

  Future<List<SleepLog>> loadLogs() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getStringList(_logsKey) ?? [];
    return raw
        .map((s) => SleepLog.fromJson(jsonDecode(s) as Map<String, dynamic>))
        .toList()
      ..sort((a, b) => b.date.compareTo(a.date));
  }

  Future<void> saveLogs(List<SleepLog> logs) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setStringList(_logsKey, logs.map((l) => jsonEncode(l.toJson())).toList());
  }

  Future<void> addLog(SleepLog log) async {
    final logs = await loadLogs();
    logs.add(log);
    await saveLogs(logs);
  }

  Future<void> updateLog(SleepLog updated) async {
    final logs = await loadLogs();
    final idx = logs.indexWhere((l) => l.id == updated.id);
    if (idx >= 0) { logs[idx] = updated; await saveLogs(logs); }
  }

  Future<void> deleteLog(String id) async {
    final logs = await loadLogs();
    logs.removeWhere((l) => l.id == id);
    await saveLogs(logs);
  }
}
""")

# ────────────────────────────────────────
# providers
# ────────────────────────────────────────
write("lib/providers/sleep_provider.dart", """\
import 'package:flutter/foundation.dart';
import '../models/sleep_log.dart';
import '../services/storage_service.dart';

class SleepProvider extends ChangeNotifier {
  final StorageService _storage = StorageService();
  List<SleepLog> _logs = [];
  bool _isLoading = true;

  List<SleepLog> get logs => _logs;
  bool get isLoading => _isLoading;
  List<SleepLog> get recentLogs => _logs.take(7).toList();

  SleepLog? get todayLog {
    final today = DateTime.now();
    try {
      return _logs.firstWhere((l) =>
        l.date.year == today.year && l.date.month == today.month && l.date.day == today.day);
    } catch (_) { return null; }
  }

  double get averageQuality {
    if (_logs.isEmpty) return 0;
    return _logs.map((l) => l.qualityRating).reduce((a, b) => a + b) / _logs.length;
  }

  Duration? get averageSleepDuration {
    final wd = _logs.where((l) => l.sleepDuration != null).toList();
    if (wd.isEmpty) return null;
    final total = wd.map((l) => l.sleepDuration!.inMinutes).reduce((a, b) => a + b);
    return Duration(minutes: total ~/ wd.length);
  }

  Future<void> loadLogs() async {
    _isLoading = true; notifyListeners();
    _logs = await _storage.loadLogs();
    _isLoading = false; notifyListeners();
  }

  Future<void> addLog(SleepLog log) async {
    await _storage.addLog(log); _logs = await _storage.loadLogs(); notifyListeners();
  }

  Future<void> updateLog(SleepLog log) async {
    await _storage.updateLog(log); _logs = await _storage.loadLogs(); notifyListeners();
  }

  Future<void> deleteLog(String id) async {
    await _storage.deleteLog(id); _logs.removeWhere((l) => l.id == id); notifyListeners();
  }
}
""")

# ────────────────────────────────────────
# theme
# ────────────────────────────────────────
write("lib/theme/app_theme.dart", """\
import 'package:flutter/material.dart';

class AppTheme {
  static const _primary = Color(0xFF3D5A80);
  static const _secondary = Color(0xFF98C1D9);
  static const _accent = Color(0xFFE0A458);

  static ThemeData get dark => ThemeData(
    useMaterial3: true, brightness: Brightness.dark,
    colorScheme: ColorScheme.dark(primary: _primary, secondary: _secondary,
      tertiary: _accent, surface: const Color(0xFF1A1F2E), onSurface: Colors.white),
    scaffoldBackgroundColor: const Color(0xFF0F1520),
    appBarTheme: const AppBarTheme(backgroundColor: Color(0xFF1A1F2E), foregroundColor: Colors.white, elevation: 0),
    cardTheme: CardTheme(color: const Color(0xFF1A1F2E), elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16),
        side: const BorderSide(color: Color(0xFF2A3040), width: 1))),
    navigationBarTheme: NavigationBarThemeData(backgroundColor: const Color(0xFF1A1F2E),
      indicatorColor: _primary.withOpacity(0.3),
      labelTextStyle: WidgetStateProperty.all(const TextStyle(fontSize: 12, fontWeight: FontWeight.w500))),
    filledButtonTheme: FilledButtonThemeData(style: FilledButton.styleFrom(
      backgroundColor: _primary, foregroundColor: Colors.white,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14))),
    checkboxTheme: CheckboxThemeData(
      fillColor: WidgetStateProperty.resolveWith((s) =>
        s.contains(WidgetState.selected) ? _secondary : Colors.transparent),
      checkColor: WidgetStateProperty.all(const Color(0xFF0F1520)),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(4)),
      side: const BorderSide(color: Color(0xFF4A5568), width: 1.5)),
  );

  static ThemeData get light => ThemeData(
    useMaterial3: true, brightness: Brightness.light,
    colorScheme: ColorScheme.light(primary: _primary, secondary: _secondary,
      tertiary: _accent, surface: Colors.white, onSurface: const Color(0xFF1A202C)),
    scaffoldBackgroundColor: const Color(0xFFF7F9FC),
    appBarTheme: const AppBarTheme(backgroundColor: Colors.white, foregroundColor: Color(0xFF1A202C), elevation: 0),
    cardTheme: CardTheme(color: Colors.white, elevation: 0,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16),
        side: const BorderSide(color: Color(0xFFE2E8F0), width: 1))),
    navigationBarTheme: NavigationBarThemeData(backgroundColor: Colors.white,
      indicatorColor: _primary.withOpacity(0.15),
      labelTextStyle: WidgetStateProperty.all(const TextStyle(fontSize: 12, fontWeight: FontWeight.w500))),
    filledButtonTheme: FilledButtonThemeData(style: FilledButton.styleFrom(
      backgroundColor: _primary, foregroundColor: Colors.white,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12)),
      padding: const EdgeInsets.symmetric(horizontal: 24, vertical: 14))),
    checkboxTheme: CheckboxThemeData(
      fillColor: WidgetStateProperty.resolveWith((s) =>
        s.contains(WidgetState.selected) ? _primary : Colors.transparent),
      checkColor: WidgetStateProperty.all(Colors.white),
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(4)),
      side: const BorderSide(color: Color(0xFFCBD5E0), width: 1.5)),
  );
}
""")

# ────────────────────────────────────────
# widgets
# ────────────────────────────────────────
write("lib/widgets/quality_stars.dart", """\
import 'package:flutter/material.dart';

class QualityStars extends StatelessWidget {
  final int rating;
  final double size;
  final Color? activeColor;
  const QualityStars({super.key, required this.rating, this.size = 20, this.activeColor});

  @override
  Widget build(BuildContext context) {
    final color = activeColor ?? Theme.of(context).colorScheme.tertiary;
    return Row(mainAxisSize: MainAxisSize.min,
      children: List.generate(5, (i) => Icon(
        i < rating ? Icons.star_rounded : Icons.star_outline_rounded,
        size: size, color: i < rating ? color : color.withOpacity(0.3))));
  }
}

class QualityStarsSelector extends StatelessWidget {
  final int rating;
  final ValueChanged<int> onChanged;
  final double size;
  const QualityStarsSelector({super.key, required this.rating, required this.onChanged, this.size = 36});

  @override
  Widget build(BuildContext context) {
    final color = Theme.of(context).colorScheme.tertiary;
    return Row(mainAxisAlignment: MainAxisAlignment.center,
      children: List.generate(5, (i) => GestureDetector(
        onTap: () => onChanged(i + 1),
        child: Padding(padding: const EdgeInsets.symmetric(horizontal: 4),
          child: Icon(i < rating ? Icons.star_rounded : Icons.star_outline_rounded,
            size: size, color: i < rating ? color : color.withOpacity(0.35))))));
  }
}
""")

write("lib/widgets/checklist_section.dart", """\
import 'package:flutter/material.dart';
import '../models/checklist_item.dart';
import '../data/checklist_data.dart';

class ChecklistSection extends StatelessWidget {
  final ChecklistCategory category;
  final Map<String, bool> results;
  final ValueChanged<MapEntry<String, bool>> onChanged;
  const ChecklistSection({super.key, required this.category, required this.results, required this.onChanged});

  @override
  Widget build(BuildContext context) {
    final items = defaultChecklistItems.where((i) => i.category == category).toList();
    final theme = Theme.of(context);
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Padding(padding: const EdgeInsets.only(bottom: 8),
        child: Row(children: [
          Text(category.emoji, style: const TextStyle(fontSize: 18)),
          const SizedBox(width: 8),
          Text(category.label, style: theme.textTheme.titleSmall?.copyWith(
            color: theme.colorScheme.secondary, fontWeight: FontWeight.w700)),
        ])),
      ...items.map((item) {
        final checked = results[item.id] ?? false;
        return _ChecklistTile(item: item, isChecked: checked,
          onChanged: (v) => onChanged(MapEntry(item.id, v)));
      }),
      const SizedBox(height: 8),
    ]);
  }
}

class _ChecklistTile extends StatelessWidget {
  final ChecklistItem item;
  final bool isChecked;
  final ValueChanged<bool> onChanged;
  const _ChecklistTile({required this.item, required this.isChecked, required this.onChanged});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return InkWell(onTap: () => onChanged(!isChecked), borderRadius: BorderRadius.circular(12),
      child: Padding(padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 4),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Checkbox(value: isChecked, onChanged: (v) => onChanged(v ?? false)),
          const SizedBox(width: 4),
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            const SizedBox(height: 10),
            Text(item.title, style: theme.textTheme.bodyMedium?.copyWith(
              fontWeight: FontWeight.w600,
              decoration: isChecked ? TextDecoration.lineThrough : null,
              color: isChecked ? theme.colorScheme.onSurface.withOpacity(0.5) : null)),
            const SizedBox(height: 2),
            Text(item.description, style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurface.withOpacity(0.5), height: 1.4)),
          ])),
        ])));
  }
}
""")

write("lib/widgets/sleep_log_card.dart", """\
import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../models/sleep_log.dart';
import 'quality_stars.dart';

class SleepLogCard extends StatelessWidget {
  final SleepLog log;
  final VoidCallback? onTap;
  const SleepLogCard({super.key, required this.log, this.onTap});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final duration = log.sleepDuration;
    return Card(margin: const EdgeInsets.only(bottom: 12),
      child: InkWell(onTap: onTap, borderRadius: BorderRadius.circular(16),
        child: Padding(padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
              Text(DateFormat('M月d日 (E)', 'ja').format(log.date),
                style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
              QualityStars(rating: log.qualityRating, size: 18),
            ]),
            const SizedBox(height: 10),
            Row(children: [
              _Chip(icon: Icons.bedtime_rounded,
                label: log.bedtime != null ? DateFormat('HH:mm').format(log.bedtime!) : '--:--',
                color: theme.colorScheme.secondary),
              const SizedBox(width: 8), const Icon(Icons.arrow_forward, size: 14), const SizedBox(width: 8),
              _Chip(icon: Icons.wb_sunny_rounded,
                label: log.wakeTime != null ? DateFormat('HH:mm').format(log.wakeTime!) : '--:--',
                color: theme.colorScheme.tertiary),
              if (duration != null) ...[const SizedBox(width: 12),
                _Chip(icon: Icons.schedule_rounded,
                  label: '\${duration.inHours}h \${duration.inMinutes % 60}m',
                  color: theme.colorScheme.primary)],
            ]),
            const SizedBox(height: 10),
            _ProgressBar(score: log.checklistScore, checked: log.checkedCount, total: log.totalItems),
          ]))));
  }
}

class _Chip extends StatelessWidget {
  final IconData icon; final String label; final Color color;
  const _Chip({required this.icon, required this.label, required this.color});
  @override
  Widget build(BuildContext context) => Row(mainAxisSize: MainAxisSize.min, children: [
    Icon(icon, size: 14, color: color), const SizedBox(width: 4),
    Text(label, style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: color))]);
}

class _ProgressBar extends StatelessWidget {
  final double score; final int checked; final int total;
  const _ProgressBar({required this.score, required this.checked, required this.total});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final color = score >= 80 ? Colors.green : score >= 60 ? Colors.amber : Colors.redAccent;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
        Text('チェックスコア', style: theme.textTheme.bodySmall
          ?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.6))),
        Text('\$checked / \$total', style: theme.textTheme.bodySmall
          ?.copyWith(fontWeight: FontWeight.w700, color: color)),
      ]),
      const SizedBox(height: 4),
      ClipRRect(borderRadius: BorderRadius.circular(4),
        child: LinearProgressIndicator(
          value: total > 0 ? checked / total : 0,
          backgroundColor: theme.colorScheme.onSurface.withOpacity(0.1),
          valueColor: AlwaysStoppedAnimation(color), minHeight: 6)),
    ]);
  }
}
""")

# ────────────────────────────────────────
# screens (home, history, log_entry, stats)
# ────────────────────────────────────────
write("lib/screens/history_screen.dart", """\
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/sleep_provider.dart';
import '../widgets/sleep_log_card.dart';
import 'log_entry_screen.dart';

class HistoryScreen extends StatelessWidget {
  const HistoryScreen({super.key});
  @override
  Widget build(BuildContext context) {
    return Consumer<SleepProvider>(builder: (context, provider, _) {
      if (provider.isLoading) return const Center(child: CircularProgressIndicator());
      return Scaffold(
        appBar: AppBar(title: const Text('記録履歴',
          style: TextStyle(fontWeight: FontWeight.w800, fontSize: 22))),
        body: provider.logs.isEmpty
          ? const Center(child: Text('まだ記録がありません', style: TextStyle(color: Colors.grey)))
          : ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: provider.logs.length,
              itemBuilder: (context, index) {
                final log = provider.logs[index];
                return SleepLogCard(log: log,
                  onTap: () => Navigator.push(context,
                    MaterialPageRoute(builder: (_) => LogEntryScreen(existingLog: log)))
                    .then((_) => provider.loadLogs()));
              }),
      );
    });
  }
}
""")

# home_screen and log_entry_screen are long — write them from files
import sys

# Read existing files from the project directory
def read_or_default(path, default_content):
    """Try to read from local repo, fall back to embedded content."""
    script_dir = os.path.dirname(os.path.abspath(__file__)) if '__file__' in dir() else '.'
    # Try reading from common paths
    for base in ['.', script_dir]:
        full = os.path.join(base, path)
        if os.path.exists(full):
            with open(full, encoding='utf-8') as f:
                return f.read()
    return default_content

write("lib/screens/home_screen.dart", """\
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/intl.dart';
import '../providers/sleep_provider.dart';
import '../widgets/sleep_log_card.dart';
import '../widgets/quality_stars.dart';
import 'log_entry_screen.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    return Consumer<SleepProvider>(builder: (context, provider, _) {
      if (provider.isLoading) return const Center(child: CircularProgressIndicator());
      final today = provider.todayLog;
      final theme = Theme.of(context);
      return Scaffold(
        appBar: AppBar(
          title: const Text('睡眠ログ', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 22)),
          actions: [IconButton(icon: const Icon(Icons.info_outline_rounded),
            onPressed: () => showDialog(context: context, builder: (_) => AlertDialog(
              title: const Text('チェックリストについて'),
              content: const Text('本アプリのチェックリストは睡眠科学（サーカディアンリズム・睡眠衛生・睡眠圧）の一般的な科学的知見に基づき独自に作成したものです。特定の著作物の複製ではありません。'),
              actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('閉じる'))])))],
        ),
        body: RefreshIndicator(onRefresh: () => provider.loadLogs(),
          child: SingleChildScrollView(physics: const AlwaysScrollableScrollPhysics(),
            padding: const EdgeInsets.all(16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              _TodayCard(hasTodayLog: today != null, log: today),
              const SizedBox(height: 24),
              if (provider.logs.isNotEmpty) ...[
                _StatsRow(provider: provider),
                const SizedBox(height: 24),
                Text('最近の記録', style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
                const SizedBox(height: 12),
                ...provider.recentLogs.map((log) => SleepLogCard(log: log,
                  onTap: () => Navigator.push(context,
                    MaterialPageRoute(builder: (_) => LogEntryScreen(existingLog: log)))
                    .then((_) => provider.loadLogs()))),
              ] else _EmptyState(),
            ]))),
        floatingActionButton: FloatingActionButton.extended(
          onPressed: () => Navigator.push(context,
            MaterialPageRoute(builder: (_) => LogEntryScreen(existingLog: today)))
            .then((_) => provider.loadLogs()),
          icon: const Icon(Icons.add_rounded),
          label: Text(today != null ? '今日のログを編集' : '今日の睡眠を記録')),
      );
    });
  }
}

class _TodayCard extends StatelessWidget {
  final bool hasTodayLog; final dynamic log;
  const _TodayCard({required this.hasTodayLog, this.log});
  @override
  Widget build(BuildContext context) {
    final isDark = Theme.of(context).brightness == Brightness.dark;
    return Container(width: double.infinity, padding: const EdgeInsets.all(20),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: isDark ? [const Color(0xFF1E3A5F), const Color(0xFF2D1B69)]
                        : [const Color(0xFF3D5A80), const Color(0xFF5B4FCF)],
          begin: Alignment.topLeft, end: Alignment.bottomRight),
        borderRadius: BorderRadius.circular(20)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(DateFormat('yyyy年M月d日 (E)', 'ja').format(DateTime.now()),
          style: const TextStyle(color: Colors.white70, fontSize: 13, fontWeight: FontWeight.w500)),
        const SizedBox(height: 8),
        Text(hasTodayLog ? '今日のログ記録済み' : '今日のログを記録しよう',
          style: const TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w800)),
        if (hasTodayLog && log != null) ...[
          const SizedBox(height: 12),
          Row(children: [
            QualityStars(rating: log.qualityRating, size: 22, activeColor: Colors.amber),
            const SizedBox(width: 12),
            if (log.sleepDuration != null)
              Text('\${log.sleepDuration!.inHours}時間\${log.sleepDuration!.inMinutes % 60}分',
                style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w700, fontSize: 16)),
          ]),
          const SizedBox(height: 8),
          Text('チェック: \${log.checkedCount} / \${log.totalItems}項目',
            style: const TextStyle(color: Colors.white70, fontSize: 13)),
        ] else
          const Padding(padding: EdgeInsets.only(top: 8),
            child: Text('右下のボタンから記録できます',
              style: TextStyle(color: Colors.white60, fontSize: 13))),
      ]));
  }
}

class _StatsRow extends StatelessWidget {
  final SleepProvider provider;
  const _StatsRow({required this.provider});
  @override
  Widget build(BuildContext context) {
    final avg = provider.averageSleepDuration;
    final q = provider.averageQuality;
    return Row(children: [
      Expanded(child: _StatCard(label: '平均睡眠時間',
        value: avg != null ? '\${avg.inHours}h \${avg.inMinutes % 60}m' : '--',
        icon: Icons.schedule_rounded)),
      const SizedBox(width: 12),
      Expanded(child: _StatCard(label: '平均睡眠の質',
        value: q > 0 ? q.toStringAsFixed(1) : '--', icon: Icons.star_rounded)),
      const SizedBox(width: 12),
      Expanded(child: _StatCard(label: '記録日数',
        value: '\${provider.logs.length}日', icon: Icons.calendar_today_rounded)),
    ]);
  }
}

class _StatCard extends StatelessWidget {
  final String label, value; final IconData icon;
  const _StatCard({required this.label, required this.value, required this.icon});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(child: Padding(padding: const EdgeInsets.all(12),
      child: Column(children: [
        Icon(icon, size: 20, color: theme.colorScheme.primary),
        const SizedBox(height: 6),
        Text(value, style: theme.textTheme.titleMedium?.copyWith(
          fontWeight: FontWeight.w800, color: theme.colorScheme.primary)),
        const SizedBox(height: 2),
        Text(label, style: theme.textTheme.bodySmall?.copyWith(
          color: theme.colorScheme.onSurface.withOpacity(0.6), fontSize: 10),
          textAlign: TextAlign.center),
      ])));
  }
}

class _EmptyState extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Center(child: Padding(padding: const EdgeInsets.all(40),
      child: Column(children: [
        Icon(Icons.bedtime_rounded, size: 80, color: theme.colorScheme.primary.withOpacity(0.3)),
        const SizedBox(height: 16),
        Text('まだ記録がありません', style: theme.textTheme.titleMedium
          ?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.5))),
        const SizedBox(height: 8),
        Text('右下のボタンから今日の睡眠を記録しましょう', style: theme.textTheme.bodySmall
          ?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.4)),
          textAlign: TextAlign.center),
      ])));
  }
}
""")

write("lib/screens/log_entry_screen.dart", """\
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:uuid/uuid.dart';
import 'package:intl/intl.dart';
import '../models/sleep_log.dart';
import '../models/checklist_item.dart';
import '../data/checklist_data.dart';
import '../providers/sleep_provider.dart';
import '../widgets/quality_stars.dart';
import '../widgets/checklist_section.dart';

class LogEntryScreen extends StatefulWidget {
  final SleepLog? existingLog;
  const LogEntryScreen({super.key, this.existingLog});
  @override State<LogEntryScreen> createState() => _LogEntryScreenState();
}

class _LogEntryScreenState extends State<LogEntryScreen> {
  late DateTime _date;
  TimeOfDay? _bedtime, _wakeTime;
  late int _qualityRating;
  late Map<String, bool> _checklistResults;
  final _notesController = TextEditingController();
  bool _isSaving = false;

  @override
  void initState() {
    super.initState();
    final log = widget.existingLog;
    _date = log?.date ?? DateTime.now();
    _bedtime = log?.bedtime != null ? TimeOfDay.fromDateTime(log!.bedtime!) : null;
    _wakeTime = log?.wakeTime != null ? TimeOfDay.fromDateTime(log!.wakeTime!) : null;
    _qualityRating = log?.qualityRating ?? 3;
    _checklistResults = log?.checklistResults ??
        {for (final item in defaultChecklistItems) item.id: false};
    _notesController.text = log?.notes ?? '';
  }

  @override void dispose() { _notesController.dispose(); super.dispose(); }

  DateTime? _toDateTime(TimeOfDay? t, {bool nextDay = false}) {
    if (t == null) return null;
    final base = nextDay ? _date.add(const Duration(days: 1)) : _date;
    return DateTime(base.year, base.month, base.day, t.hour, t.minute);
  }

  DateTime? get _bedtimeDT => _toDateTime(_bedtime);
  DateTime? get _wakeTimeDT {
    if (_wakeTime == null) return null;
    final w = _toDateTime(_wakeTime), b = _bedtimeDT;
    if (b != null && w != null && w.isBefore(b)) return _toDateTime(_wakeTime, nextDay: true);
    return w;
  }

  Future<void> _pickTime(bool isBed) async {
    final picked = await showTimePicker(context: context,
      initialTime: isBed ? (_bedtime ?? const TimeOfDay(hour: 23, minute: 0))
                         : (_wakeTime ?? const TimeOfDay(hour: 7, minute: 0)),
      helpText: isBed ? '就寝時刻を選択' : '起床時刻を選択');
    if (picked != null) setState(() => isBed ? _bedtime = picked : _wakeTime = picked);
  }

  Future<void> _save() async {
    setState(() => _isSaving = true);
    final provider = context.read<SleepProvider>();
    final log = SleepLog(
      id: widget.existingLog?.id ?? const Uuid().v4(),
      date: _date, bedtime: _bedtimeDT, wakeTime: _wakeTimeDT,
      qualityRating: _qualityRating, checklistResults: Map.from(_checklistResults),
      notes: _notesController.text.trim().isEmpty ? null : _notesController.text.trim(),
      createdAt: widget.existingLog?.createdAt ?? DateTime.now());
    if (widget.existingLog != null) await provider.updateLog(log);
    else await provider.addLog(log);
    if (mounted) Navigator.pop(context);
  }

  Future<void> _delete() async {
    final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(
      title: const Text('削除の確認'), content: const Text('このログを削除しますか？'),
      actions: [
        TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('キャンセル')),
        TextButton(onPressed: () => Navigator.pop(context, true),
          child: const Text('削除', style: TextStyle(color: Colors.redAccent))),
      ]));
    if (ok == true && mounted) {
      await context.read<SleepProvider>().deleteLog(widget.existingLog!.id);
      if (mounted) Navigator.pop(context);
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final isEditing = widget.existingLog != null;
    return Scaffold(
      appBar: AppBar(title: Text(isEditing ? 'ログを編集' : '睡眠を記録'),
        actions: [if (isEditing) IconButton(
          icon: const Icon(Icons.delete_outline_rounded, color: Colors.redAccent),
          onPressed: _delete)]),
      body: SingleChildScrollView(padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          _Card(title: '記録日', child: InkWell(
            onTap: () async {
              final p = await showDatePicker(context: context, initialDate: _date,
                firstDate: DateTime.now().subtract(const Duration(days: 365)),
                lastDate: DateTime.now());
              if (p != null) setState(() => _date = p);
            },
            borderRadius: BorderRadius.circular(8),
            child: Row(children: [
              Icon(Icons.calendar_today_rounded, color: theme.colorScheme.primary),
              const SizedBox(width: 12),
              Text(DateFormat('yyyy年M月d日 (E)', 'ja').format(_date),
                style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w600)),
              const Spacer(),
              Icon(Icons.chevron_right, color: theme.colorScheme.onSurface.withOpacity(0.4)),
            ]))),
          const SizedBox(height: 16),
          _Card(title: '睡眠時間', child: Row(children: [
            Expanded(child: _TimeBtn(label: '就寝', time: _bedtime,
              icon: Icons.bedtime_rounded, color: theme.colorScheme.secondary,
              onTap: () => _pickTime(true))),
            Padding(padding: const EdgeInsets.symmetric(horizontal: 12),
              child: Icon(Icons.arrow_forward, color: theme.colorScheme.onSurface.withOpacity(0.4))),
            Expanded(child: _TimeBtn(label: '起床', time: _wakeTime,
              icon: Icons.wb_sunny_rounded, color: theme.colorScheme.tertiary,
              onTap: () => _pickTime(false))),
            if (_bedtime != null && _wakeTime != null) ...[
              const SizedBox(width: 12),
              _DurationBadge(bedtime: _bedtimeDT!, wakeTime: _wakeTimeDT!),
            ],
          ])),
          const SizedBox(height: 16),
          _Card(title: '睡眠の質', child: Column(children: [
            QualityStarsSelector(rating: _qualityRating,
              onChanged: (v) => setState(() => _qualityRating = v)),
            const SizedBox(height: 6),
            Text(['', '最悪', '悪い', '普通', '良い', '最高'][_qualityRating],
              style: theme.textTheme.bodySmall?.copyWith(
                color: theme.colorScheme.onSurface.withOpacity(0.6))),
          ])),
          const SizedBox(height: 16),
          _Card(title: '睡眠衛生チェックリスト', child: Column(
            children: ChecklistCategory.values.map((cat) => ChecklistSection(
              category: cat, results: _checklistResults,
              onChanged: (e) => setState(() => _checklistResults[e.key] = e.value))).toList())),
          const SizedBox(height: 16),
          _Card(title: 'メモ（任意）', child: TextField(controller: _notesController,
            maxLines: 3, decoration: const InputDecoration(
              hintText: '気になったことや特記事項を記録...', border: InputBorder.none, isDense: true))),
          const SizedBox(height: 24),
          SizedBox(width: double.infinity, child: FilledButton(
            onPressed: _isSaving ? null : _save,
            child: _isSaving
              ? const SizedBox(height: 20, width: 20,
                  child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
              : Text(isEditing ? '更新する' : '記録する',
                  style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)))),
          const SizedBox(height: 32),
        ])),
    );
  }
}

class _Card extends StatelessWidget {
  final String title; final Widget child;
  const _Card({required this.title, required this.child});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(child: Padding(padding: const EdgeInsets.all(16),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(title, style: theme.textTheme.labelLarge?.copyWith(
          color: theme.colorScheme.onSurface.withOpacity(0.6),
          fontWeight: FontWeight.w700, letterSpacing: 0.5)),
        const SizedBox(height: 12), child])));
  }
}

class _TimeBtn extends StatelessWidget {
  final String label; final TimeOfDay? time;
  final IconData icon; final Color color; final VoidCallback onTap;
  const _TimeBtn({required this.label, required this.time, required this.icon,
    required this.color, required this.onTap});
  @override
  Widget build(BuildContext context) {
    return GestureDetector(onTap: onTap,
      child: Container(padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 16),
        decoration: BoxDecoration(color: color.withOpacity(0.1),
          borderRadius: BorderRadius.circular(12), border: Border.all(color: color.withOpacity(0.3))),
        child: Column(children: [
          Icon(icon, color: color, size: 20), const SizedBox(height: 4),
          Text(label, style: TextStyle(fontSize: 11, color: color, fontWeight: FontWeight.w500)),
          const SizedBox(height: 2),
          Text(time != null ? time!.format(context) : '--:--',
            style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800, color: color)),
        ])));
  }
}

class _DurationBadge extends StatelessWidget {
  final DateTime bedtime, wakeTime;
  const _DurationBadge({required this.bedtime, required this.wakeTime});
  @override
  Widget build(BuildContext context) {
    final diff = wakeTime.difference(bedtime);
    final h = diff.inHours; final m = diff.inMinutes % 60;
    final color = (h >= 7 && h <= 9) ? Colors.green : Colors.amber;
    return Container(padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 8),
      decoration: BoxDecoration(color: color.withOpacity(0.1),
        borderRadius: BorderRadius.circular(8), border: Border.all(color: color.withOpacity(0.3))),
      child: Column(children: [
        Text('\${h}h\${m}m', style: TextStyle(fontWeight: FontWeight.w800, color: color, fontSize: 15)),
        Text(h >= 7 && h <= 9 ? '理想的' : h < 7 ? '不足' : '過多',
          style: TextStyle(fontSize: 10, color: color)),
      ]));
  }
}
""")

write("lib/screens/stats_screen.dart", """\
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:fl_chart/fl_chart.dart';
import 'package:intl/intl.dart';
import '../providers/sleep_provider.dart';
import '../models/sleep_log.dart';

class StatsScreen extends StatelessWidget {
  const StatsScreen({super.key});
  @override
  Widget build(BuildContext context) {
    return Consumer<SleepProvider>(builder: (context, provider, _) {
      if (provider.isLoading) return const Center(child: CircularProgressIndicator());
      final logs = provider.logs.take(14).toList().reversed.toList();
      return Scaffold(
        appBar: AppBar(title: const Text('統計', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 22))),
        body: logs.isEmpty
          ? const Center(child: Text('統計を表示するには記録が必要です', style: TextStyle(color: Colors.grey)))
          : SingleChildScrollView(padding: const EdgeInsets.all(16),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                _Summary(provider: provider),
                const SizedBox(height: 20),
                _ChartCard(title: '睡眠時間（過去14日）', child: _DurationChart(logs: logs)),
                const SizedBox(height: 16),
                _ChartCard(title: '睡眠の質（過去14日）', child: _QualityChart(logs: logs)),
                const SizedBox(height: 16),
                _ChartCard(title: 'チェックスコア（過去14日）', child: _ChecklistChart(logs: logs)),
                const SizedBox(height: 16),
                _BreakdownCard(logs: logs),
              ])));
    });
  }
}

class _Summary extends StatelessWidget {
  final SleepProvider provider;
  const _Summary({required this.provider});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final avg = provider.averageSleepDuration;
    final q = provider.averageQuality;
    final recent = provider.logs.take(7).toList();
    final score = recent.isEmpty ? 0.0
        : recent.map((l) => l.checklistScore).reduce((a, b) => a + b) / recent.length;
    return Row(children: [
      _Tile(label: '平均睡眠時間',
        value: avg != null ? '\${avg.inHours}h\${avg.inMinutes % 60}m' : '--',
        color: theme.colorScheme.secondary, icon: Icons.schedule_rounded),
      const SizedBox(width: 12),
      _Tile(label: '平均睡眠の質', value: q > 0 ? q.toStringAsFixed(1) : '--',
        color: theme.colorScheme.tertiary, icon: Icons.star_rounded),
      const SizedBox(width: 12),
      _Tile(label: '平均チェック率',
        value: recent.isNotEmpty ? '\${score.toStringAsFixed(0)}%' : '--',
        color: theme.colorScheme.primary, icon: Icons.check_circle_rounded),
    ]);
  }
}

class _Tile extends StatelessWidget {
  final String label, value; final Color color; final IconData icon;
  const _Tile({required this.label, required this.value, required this.color, required this.icon});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Expanded(child: Card(child: Padding(padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 10),
      child: Column(children: [
        Icon(icon, color: color, size: 22), const SizedBox(height: 6),
        Text(value, style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16, color: color)),
        const SizedBox(height: 2),
        Text(label, style: theme.textTheme.bodySmall?.copyWith(
          fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.55)),
          textAlign: TextAlign.center),
      ]))));
  }
}

class _ChartCard extends StatelessWidget {
  final String title; final Widget child;
  const _ChartCard({required this.title, required this.child});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(child: Padding(padding: const EdgeInsets.all(16),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(title, style: theme.textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
        const SizedBox(height: 16),
        SizedBox(height: 160, child: child),
      ])));
  }
}

class _DurationChart extends StatelessWidget {
  final List<SleepLog> logs;
  const _DurationChart({required this.logs});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final wd = logs.where((l) => l.sleepDuration != null).toList();
    if (wd.isEmpty) return const Center(child: Text('データなし'));
    return BarChart(BarChartData(
      alignment: BarChartAlignment.spaceAround, maxY: 12,
      barGroups: wd.asMap().entries.map((e) {
        final h = e.value.sleepDuration!.inMinutes / 60.0;
        final color = (h >= 7 && h <= 9) ? Colors.green : Colors.amber;
        return BarChartGroupData(x: e.key, barRods: [BarChartRodData(toY: h, color: color, width: 14,
          borderRadius: const BorderRadius.vertical(top: Radius.circular(4)))]);
      }).toList(),
      extraLinesData: ExtraLinesData(horizontalLines: [
        HorizontalLine(y: 7, color: Colors.green.withOpacity(0.5), strokeWidth: 1, dashArray: [4, 4]),
        HorizontalLine(y: 9, color: Colors.green.withOpacity(0.5), strokeWidth: 1, dashArray: [4, 4]),
      ]),
      titlesData: FlTitlesData(
        rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        bottomTitles: AxisTitles(sideTitles: SideTitles(showTitles: true,
          getTitlesWidget: (v, _) {
            final i = v.toInt(); if (i >= wd.length) return const SizedBox();
            return Text(DateFormat('M/d').format(wd[i].date),
              style: TextStyle(fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
          })),
        leftTitles: AxisTitles(sideTitles: SideTitles(showTitles: true, reservedSize: 28,
          getTitlesWidget: (v, _) {
            if (v % 3 != 0) return const SizedBox();
            return Text('\${v.toInt()}h', style: TextStyle(fontSize: 10,
              color: theme.colorScheme.onSurface.withOpacity(0.5)));
          }))),
      gridData: FlGridData(show: true, horizontalInterval: 3, drawVerticalLine: false,
        getDrawingHorizontalLine: (v) => FlLine(color: theme.colorScheme.onSurface.withOpacity(0.08), strokeWidth: 1)),
      borderData: FlBorderData(show: false), barTouchData: BarTouchData(enabled: false)));
  }
}

class _QualityChart extends StatelessWidget {
  final List<SleepLog> logs;
  const _QualityChart({required this.logs});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final spots = logs.asMap().entries.map((e) => FlSpot(e.key.toDouble(), e.value.qualityRating.toDouble())).toList();
    return LineChart(LineChartData(minY: 0, maxY: 5,
      lineBarsData: [LineChartBarData(spots: spots, color: theme.colorScheme.tertiary, barWidth: 2.5,
        isCurved: true,
        dotData: FlDotData(show: true, getDotPainter: (_, __, ___, ____) =>
          FlDotCirclePainter(radius: 4, color: theme.colorScheme.tertiary, strokeWidth: 0)),
        belowBarData: BarAreaData(show: true, color: theme.colorScheme.tertiary.withOpacity(0.1)))],
      titlesData: FlTitlesData(
        rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        bottomTitles: AxisTitles(sideTitles: SideTitles(showTitles: true,
          getTitlesWidget: (v, _) {
            final i = v.toInt(); if (i >= logs.length || i % 3 != 0) return const SizedBox();
            return Text(DateFormat('M/d').format(logs[i].date),
              style: TextStyle(fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
          })),
        leftTitles: AxisTitles(sideTitles: SideTitles(showTitles: true, reservedSize: 20,
          getTitlesWidget: (v, _) {
            if (v != v.roundToDouble()) return const SizedBox();
            return Text('\${v.toInt()}', style: TextStyle(fontSize: 10,
              color: theme.colorScheme.onSurface.withOpacity(0.5)));
          }))),
      gridData: FlGridData(show: true, horizontalInterval: 1, drawVerticalLine: false,
        getDrawingHorizontalLine: (v) => FlLine(color: theme.colorScheme.onSurface.withOpacity(0.08), strokeWidth: 1)),
      borderData: FlBorderData(show: false)));
  }
}

class _ChecklistChart extends StatelessWidget {
  final List<SleepLog> logs;
  const _ChecklistChart({required this.logs});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final spots = logs.asMap().entries.map((e) => FlSpot(e.key.toDouble(), e.value.checklistScore)).toList();
    return LineChart(LineChartData(minY: 0, maxY: 100,
      lineBarsData: [LineChartBarData(spots: spots, color: theme.colorScheme.primary, barWidth: 2.5,
        isCurved: true,
        dotData: FlDotData(show: true, getDotPainter: (_, __, ___, ____) =>
          FlDotCirclePainter(radius: 4, color: theme.colorScheme.primary, strokeWidth: 0)),
        belowBarData: BarAreaData(show: true, color: theme.colorScheme.primary.withOpacity(0.1)))],
      titlesData: FlTitlesData(
        rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        bottomTitles: AxisTitles(sideTitles: SideTitles(showTitles: true,
          getTitlesWidget: (v, _) {
            final i = v.toInt(); if (i >= logs.length || i % 3 != 0) return const SizedBox();
            return Text(DateFormat('M/d').format(logs[i].date),
              style: TextStyle(fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
          })),
        leftTitles: AxisTitles(sideTitles: SideTitles(showTitles: true, reservedSize: 28,
          getTitlesWidget: (v, _) {
            if (v % 50 != 0) return const SizedBox();
            return Text('\${v.toInt()}%', style: TextStyle(fontSize: 10,
              color: theme.colorScheme.onSurface.withOpacity(0.5)));
          }))),
      gridData: FlGridData(show: true, horizontalInterval: 25, drawVerticalLine: false,
        getDrawingHorizontalLine: (v) => FlLine(color: theme.colorScheme.onSurface.withOpacity(0.08), strokeWidth: 1)),
      borderData: FlBorderData(show: false)));
  }
}

class _BreakdownCard extends StatelessWidget {
  final List<SleepLog> logs;
  const _BreakdownCard({required this.logs});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final stats = <String, List<bool>>{};
    for (final log in logs) {
      for (final e in log.checklistResults.entries) {
        stats.putIfAbsent(e.key, () => []).add(e.value);
      }
    }
    final sorted = stats.entries.toList()
      ..sort((a, b) {
        final ar = a.value.where((v) => v).length / a.value.length;
        final br = b.value.where((v) => v).length / b.value.length;
        return ar.compareTo(br);
      });
    if (sorted.isEmpty) return const SizedBox();
    return Card(child: Padding(padding: const EdgeInsets.all(16),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text('項目別達成率（低い順）',
          style: theme.textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
        const SizedBox(height: 12),
        ...sorted.take(7).map((e) {
          final rate = e.value.where((v) => v).length / e.value.length;
          final color = rate >= 0.8 ? Colors.green : rate >= 0.6 ? Colors.amber : Colors.redAccent;
          return Padding(padding: const EdgeInsets.only(bottom: 10),
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                Expanded(child: Text(e.key, style: theme.textTheme.bodySmall
                  ?.copyWith(fontWeight: FontWeight.w500))),
                Text('\${(rate * 100).toStringAsFixed(0)}%',
                  style: TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: color)),
              ]),
              const SizedBox(height: 4),
              ClipRRect(borderRadius: BorderRadius.circular(4),
                child: LinearProgressIndicator(value: rate,
                  backgroundColor: theme.colorScheme.onSurface.withOpacity(0.1),
                  valueColor: AlwaysStoppedAnimation(color), minHeight: 5)),
            ]));
        }),
      ])));
  }
}
""")

# ────────────────────────────────────────
# main.dart
# ────────────────────────────────────────
write("lib/main.dart", """\
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:intl/date_symbol_data_local.dart';
import 'providers/sleep_provider.dart';
import 'screens/home_screen.dart';
import 'screens/history_screen.dart';
import 'screens/stats_screen.dart';
import 'theme/app_theme.dart';

void main() async {
  WidgetsFlutterBinding.ensureInitialized();
  await initializeDateFormatting('ja');
  runApp(const SleepTrackerApp());
}

class SleepTrackerApp extends StatelessWidget {
  const SleepTrackerApp({super.key});
  @override
  Widget build(BuildContext context) {
    return ChangeNotifierProvider(
      create: (_) => SleepProvider()..loadLogs(),
      child: MaterialApp(
        title: '睡眠ログ', debugShowCheckedModeBanner: false,
        theme: AppTheme.light, darkTheme: AppTheme.dark, themeMode: ThemeMode.system,
        home: const MainShell()));
  }
}

class MainShell extends StatefulWidget {
  const MainShell({super.key});
  @override State<MainShell> createState() => _MainShellState();
}

class _MainShellState extends State<MainShell> {
  int _i = 0;
  static const _screens = [HomeScreen(), HistoryScreen(), StatsScreen()];
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: IndexedStack(index: _i, children: _screens),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _i, onDestinationSelected: (i) => setState(() => _i = i),
        destinations: const [
          NavigationDestination(icon: Icon(Icons.home_outlined), selectedIcon: Icon(Icons.home_rounded), label: 'ホーム'),
          NavigationDestination(icon: Icon(Icons.history_outlined), selectedIcon: Icon(Icons.history_rounded), label: '履歴'),
          NavigationDestination(icon: Icon(Icons.bar_chart_outlined), selectedIcon: Icon(Icons.bar_chart_rounded), label: '統計'),
        ]));
  }
}
""")

print()
print("✅ ファイル作成完了！")
print()
print("次のステップ:")
print("  1. flutter pub get")
print("  2. flutter run")
print("  3. git add . && git commit -m 'feat: 睡眠ログアプリ初期実装'")
print("  4. git push -u origin claude/sleep-tracking-app-xxn48")
