import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/sleep_log.dart';

class StorageService {
  static const _key = 'sleep_logs';
  Future<List<SleepLog>> loadLogs() async {
    final prefs = await SharedPreferences.getInstance();
    return (prefs.getStringList(_key) ?? [])
        .map((s) => SleepLog.fromJson(jsonDecode(s) as Map<String, dynamic>))
        .toList()..sort((a, b) => b.date.compareTo(a.date));
  }
  Future<void> saveLogs(List<SleepLog> logs) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setStringList(_key, logs.map((l) => jsonEncode(l.toJson())).toList());
  }
  Future<void> addLog(SleepLog log) async { final l = await loadLogs(); l.add(log); await saveLogs(l); }
  Future<void> updateLog(SleepLog u) async {
    final l = await loadLogs(); final i = l.indexWhere((x) => x.id == u.id);
    if (i >= 0) { l[i] = u; await saveLogs(l); }
  }
  Future<void> deleteLog(String id) async {
    final l = await loadLogs(); l.removeWhere((x) => x.id == id); await saveLogs(l);
  }
}
