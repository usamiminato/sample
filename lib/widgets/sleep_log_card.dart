import 'package:flutter/material.dart';
import 'package:intl/intl.dart';
import '../models/sleep_log.dart';
import 'quality_stars.dart';

class SleepLogCard extends StatelessWidget {
  final SleepLog log; final VoidCallback? onTap;
  const SleepLogCard({super.key, required this.log, this.onTap});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context); final dur = log.sleepDuration;
    return Card(margin: const EdgeInsets.only(bottom: 12),
      child: InkWell(onTap: onTap, borderRadius: BorderRadius.circular(16),
        child: Padding(padding: const EdgeInsets.all(16), child: Column(
          crossAxisAlignment: CrossAxisAlignment.start, children: [
            Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
              Text(DateFormat('M月d日 (E)', 'ja').format(log.date),
                style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
              QualityStars(rating: log.qualityRating, size: 18)]),
            const SizedBox(height: 10),
            Row(children: [
              _Chip(Icons.bedtime_rounded, log.bedtime != null ? DateFormat('HH:mm').format(log.bedtime!) : '--:--', theme.colorScheme.secondary),
              const SizedBox(width: 8), const Icon(Icons.arrow_forward, size: 14), const SizedBox(width: 8),
              _Chip(Icons.wb_sunny_rounded, log.wakeTime != null ? DateFormat('HH:mm').format(log.wakeTime!) : '--:--', theme.colorScheme.tertiary),
              if (dur != null) ...[const SizedBox(width: 12),
                _Chip(Icons.schedule_rounded, '\${dur.inHours}h \${dur.inMinutes % 60}m', theme.colorScheme.primary)],
            ]),
            const SizedBox(height: 10),
            _Bar(score: log.checklistScore, checked: log.checkedCount, total: log.totalItems),
          ]))));
  }
}
class _Chip extends StatelessWidget {
  final IconData icon; final String label; final Color color;
  const _Chip(this.icon, this.label, this.color);
  @override Widget build(BuildContext context) => Row(mainAxisSize: MainAxisSize.min, children: [
    Icon(icon, size: 14, color: color), const SizedBox(width: 4),
    Text(label, style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: color))]);
}
class _Bar extends StatelessWidget {
  final double score; final int checked, total;
  const _Bar({required this.score, required this.checked, required this.total});
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final c = score >= 80 ? Colors.green : score >= 60 ? Colors.amber : Colors.redAccent;
    return Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
      Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
        Text('チェックスコア', style: theme.textTheme.bodySmall?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.6))),
        Text('\$checked / \$total', style: theme.textTheme.bodySmall?.copyWith(fontWeight: FontWeight.w700, color: c))]),
      const SizedBox(height: 4),
      ClipRRect(borderRadius: BorderRadius.circular(4), child: LinearProgressIndicator(
        value: total > 0 ? checked / total : 0,
        backgroundColor: theme.colorScheme.onSurface.withOpacity(0.1),
        valueColor: AlwaysStoppedAnimation(c), minHeight: 6))]);
  }
}
