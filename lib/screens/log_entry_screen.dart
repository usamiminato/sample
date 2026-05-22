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
  @override State<LogEntryScreen> createState() => _State();
}
class _State extends State<LogEntryScreen> {
  late DateTime _date; TimeOfDay? _bed, _wake; late int _q;
  late Map<String, bool> _checks; final _notes = TextEditingController(); bool _saving = false;
  @override void initState() {
    super.initState(); final l = widget.existingLog;
    _date = l?.date ?? DateTime.now();
    _bed = l?.bedtime != null ? TimeOfDay.fromDateTime(l!.bedtime!) : null;
    _wake = l?.wakeTime != null ? TimeOfDay.fromDateTime(l!.wakeTime!) : null;
    _q = l?.qualityRating ?? 3;
    _checks = l?.checklistResults ?? {for (final i in defaultChecklistItems) i.id: false};
    _notes.text = l?.notes ?? '';
  }
  @override void dispose() { _notes.dispose(); super.dispose(); }
  DateTime? _dt(TimeOfDay? t, {bool next = false}) {
    if (t == null) return null;
    final b = next ? _date.add(const Duration(days: 1)) : _date;
    return DateTime(b.year, b.month, b.day, t.hour, t.minute);
  }
  DateTime? get _bedDT => _dt(_bed);
  DateTime? get _wakeDT { if (_wake == null) return null; final w = _dt(_wake), b = _bedDT; return (b != null && w != null && w.isBefore(b)) ? _dt(_wake, next: true) : w; }
  Future<void> _pick(bool isBed) async {
    final p = await showTimePicker(context: context,
      initialTime: isBed ? (_bed ?? const TimeOfDay(hour: 23, minute: 0)) : (_wake ?? const TimeOfDay(hour: 7, minute: 0)),
      helpText: isBed ? '就寝時刻を選択' : '起床時刻を選択');
    if (p != null) setState(() => isBed ? _bed = p : _wake = p);
  }
  Future<void> _save() async {
    setState(() => _saving = true); final prov = context.read<SleepProvider>();
    final log = SleepLog(id: widget.existingLog?.id ?? const Uuid().v4(), date: _date,
      bedtime: _bedDT, wakeTime: _wakeDT, qualityRating: _q, checklistResults: Map.from(_checks),
      notes: _notes.text.trim().isEmpty ? null : _notes.text.trim(),
      createdAt: widget.existingLog?.createdAt ?? DateTime.now());
    if (widget.existingLog != null) await prov.updateLog(log); else await prov.addLog(log);
    if (mounted) Navigator.pop(context);
  }
  Future<void> _delete() async {
    final ok = await showDialog<bool>(context: context, builder: (_) => AlertDialog(
      title: const Text('削除の確認'), content: const Text('このログを削除しますか？'),
      actions: [TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('キャンセル')),
        TextButton(onPressed: () => Navigator.pop(context, true), child: const Text('削除', style: TextStyle(color: Colors.redAccent)))]));
    if (ok == true && mounted) { await context.read<SleepProvider>().deleteLog(widget.existingLog!.id); if (mounted) Navigator.pop(context); }
  }
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context); final editing = widget.existingLog != null;
    return Scaffold(
      appBar: AppBar(title: Text(editing ? 'ログを編集' : '睡眠を記録'),
        actions: [if (editing) IconButton(icon: const Icon(Icons.delete_outline_rounded, color: Colors.redAccent), onPressed: _delete)]),
      body: SingleChildScrollView(padding: const EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        _Card('記録日', InkWell(onTap: () async {
          final p = await showDatePicker(context: context, initialDate: _date,
            firstDate: DateTime.now().subtract(const Duration(days: 365)), lastDate: DateTime.now());
          if (p != null) setState(() => _date = p);
        }, borderRadius: BorderRadius.circular(8), child: Row(children: [
          Icon(Icons.calendar_today_rounded, color: theme.colorScheme.primary), const SizedBox(width: 12),
          Text(DateFormat('yyyy年M月d日 (E)', 'ja').format(_date), style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w600)),
          const Spacer(), Icon(Icons.chevron_right, color: theme.colorScheme.onSurface.withOpacity(0.4))]))),
        const SizedBox(height: 16),
        _Card('睡眠時間', Row(children: [
          Expanded(child: _TimeBtn('就寝', _bed, Icons.bedtime_rounded, theme.colorScheme.secondary, () => _pick(true))),
          Padding(padding: const EdgeInsets.symmetric(horizontal: 12), child: Icon(Icons.arrow_forward, color: theme.colorScheme.onSurface.withOpacity(0.4))),
          Expanded(child: _TimeBtn('起床', _wake, Icons.wb_sunny_rounded, theme.colorScheme.tertiary, () => _pick(false))),
          if (_bed != null && _wake != null) ...[const SizedBox(width: 12), _DurBadge(_bedDT!, _wakeDT!)]])),
        const SizedBox(height: 16),
        _Card('睡眠の質', Column(children: [
          QualityStarsSelector(rating: _q, onChanged: (v) => setState(() => _q = v)),
          const SizedBox(height: 6),
          Text(['', '最悪', '悪い', '普通', '良い', '最高'][_q], style: theme.textTheme.bodySmall?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.6)))])),
        const SizedBox(height: 16),
        _Card('睡眠衛生チェックリスト', Column(children: ChecklistCategory.values.map((cat) =>
          ChecklistSection(category: cat, results: _checks,
            onChanged: (e) => setState(() => _checks[e.key] = e.value))).toList())),
        const SizedBox(height: 16),
        _Card('メモ（任意）', TextField(controller: _notes, maxLines: 3,
          decoration: const InputDecoration(hintText: '気になったことや特記事項...', border: InputBorder.none, isDense: true))),
        const SizedBox(height: 24),
        SizedBox(width: double.infinity, child: FilledButton(onPressed: _saving ? null : _save,
          child: _saving ? const SizedBox(height: 20, width: 20, child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
            : Text(editing ? '更新する' : '記録する', style: const TextStyle(fontSize: 16, fontWeight: FontWeight.w700)))),
        const SizedBox(height: 32)])));
  }
}
class _Card extends StatelessWidget {
  final String title; final Widget child;
  const _Card(this.title, this.child);
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(child: Padding(padding: const EdgeInsets.all(16), child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Text(title, style: theme.textTheme.labelLarge?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.6), fontWeight: FontWeight.w700)),
      const SizedBox(height: 12), child])));
  }
}
class _TimeBtn extends StatelessWidget {
  final String label; final TimeOfDay? time; final IconData icon; final Color color; final VoidCallback onTap;
  const _TimeBtn(this.label, this.time, this.icon, this.color, this.onTap);
  @override
  Widget build(BuildContext context) => GestureDetector(onTap: onTap,
    child: Container(padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 16),
      decoration: BoxDecoration(color: color.withOpacity(0.1), borderRadius: BorderRadius.circular(12), border: Border.all(color: color.withOpacity(0.3))),
      child: Column(children: [Icon(icon, color: color, size: 20), const SizedBox(height: 4),
        Text(label, style: TextStyle(fontSize: 11, color: color, fontWeight: FontWeight.w500)), const SizedBox(height: 2),
        Text(time != null ? time!.format(context) : '--:--',
          style: Theme.of(context).textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800, color: color))])));
}
class _DurBadge extends StatelessWidget {
  final DateTime bedtime, wakeTime;
  const _DurBadge(this.bedtime, this.wakeTime);
  @override
  Widget build(BuildContext context) {
    final diff = wakeTime.difference(bedtime); final h = diff.inHours; final m = diff.inMinutes % 60;
    final c = (h >= 7 && h <= 9) ? Colors.green : Colors.amber;
    return Container(padding: const EdgeInsets.symmetric(vertical: 6, horizontal: 8),
      decoration: BoxDecoration(color: c.withOpacity(0.1), borderRadius: BorderRadius.circular(8), border: Border.all(color: c.withOpacity(0.3))),
      child: Column(children: [
        Text('\${h}h\${m}m', style: TextStyle(fontWeight: FontWeight.w800, color: c, fontSize: 15)),
        Text(h >= 7 && h <= 9 ? '理想的' : h < 7 ? '不足' : '過多', style: TextStyle(fontSize: 10, color: c))]));
  }
}
