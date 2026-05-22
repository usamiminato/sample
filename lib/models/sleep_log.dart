import 'dart:convert';

class SleepLog {
  final String id;
  final DateTime date;
  final DateTime? bedtime;
  final DateTime? wakeTime;
  final int qualityRating;
  final Map<String, bool> checklistResults;
  final String? notes;
  final DateTime createdAt;

  const SleepLog({required this.id, required this.date, this.bedtime, this.wakeTime,
    required this.qualityRating, required this.checklistResults, this.notes, required this.createdAt});

  Duration? get sleepDuration {
    if (bedtime == null || wakeTime == null) return null;
    var wake = wakeTime!;
    if (wake.isBefore(bedtime!)) wake = wake.add(const Duration(days: 1));
    return wake.difference(bedtime!);
  }
  double get checklistScore {
    if (checklistResults.isEmpty) return 0;
    return checklistResults.values.where((v) => v).length / checklistResults.length * 100;
  }
  int get checkedCount => checklistResults.values.where((v) => v).length;
  int get totalItems => checklistResults.length;

  SleepLog copyWith({String? id, DateTime? date, DateTime? bedtime, DateTime? wakeTime,
    int? qualityRating, Map<String, bool>? checklistResults, String? notes, DateTime? createdAt}) {
    return SleepLog(id: id ?? this.id, date: date ?? this.date, bedtime: bedtime ?? this.bedtime,
      wakeTime: wakeTime ?? this.wakeTime, qualityRating: qualityRating ?? this.qualityRating,
      checklistResults: checklistResults ?? this.checklistResults, notes: notes ?? this.notes,
      createdAt: createdAt ?? this.createdAt);
  }

  Map<String, dynamic> toJson() => {'id': id, 'date': date.toIso8601String(),
    'bedtime': bedtime?.toIso8601String(), 'wakeTime': wakeTime?.toIso8601String(),
    'qualityRating': qualityRating, 'checklistResults': checklistResults,
    'notes': notes, 'createdAt': createdAt.toIso8601String()};

  factory SleepLog.fromJson(Map<String, dynamic> json) => SleepLog(
    id: json['id'] as String, date: DateTime.parse(json['date'] as String),
    bedtime: json['bedtime'] != null ? DateTime.parse(json['bedtime'] as String) : null,
    wakeTime: json['wakeTime'] != null ? DateTime.parse(json['wakeTime'] as String) : null,
    qualityRating: json['qualityRating'] as int,
    checklistResults: Map<String, bool>.from(json['checklistResults'] as Map<String, dynamic>),
    notes: json['notes'] as String?, createdAt: DateTime.parse(json['createdAt'] as String));

  String toJsonString() => jsonEncode(toJson());
}
