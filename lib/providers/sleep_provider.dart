import 'package:flutter/foundation.dart';
import '../models/sleep_log.dart';
import '../services/storage_service.dart';

class SleepProvider extends ChangeNotifier {
  final _storage = StorageService();
  List<SleepLog> _logs = [];
  bool _isLoading = true;
  List<SleepLog> get logs => _logs;
  bool get isLoading => _isLoading;
  List<SleepLog> get recentLogs => _logs.take(7).toList();
  SleepLog? get todayLog {
    final t = DateTime.now();
    try { return _logs.firstWhere((l) => l.date.year == t.year && l.date.month == t.month && l.date.day == t.day); }
    catch (_) { return null; }
  }
  double get averageQuality => _logs.isEmpty ? 0 :
    _logs.map((l) => l.qualityRating).reduce((a, b) => a + b) / _logs.length;
  Duration? get averageSleepDuration {
    final wd = _logs.where((l) => l.sleepDuration != null).toList();
    if (wd.isEmpty) return null;
    return Duration(minutes: wd.map((l) => l.sleepDuration!.inMinutes).reduce((a, b) => a + b) ~/ wd.length);
  }
  Future<void> loadLogs() async { _isLoading = true; notifyListeners(); _logs = await _storage.loadLogs(); _isLoading = false; notifyListeners(); }
  Future<void> addLog(SleepLog l) async { await _storage.addLog(l); _logs = await _storage.loadLogs(); notifyListeners(); }
  Future<void> updateLog(SleepLog l) async { await _storage.updateLog(l); _logs = await _storage.loadLogs(); notifyListeners(); }
  Future<void> deleteLog(String id) async { await _storage.deleteLog(id); _logs.removeWhere((l) => l.id == id); notifyListeners(); }
}
