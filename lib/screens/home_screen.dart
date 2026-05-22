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
  Widget build(BuildContext context) => Consumer<SleepProvider>(builder: (context, p, _) {
    if (p.isLoading) return const Center(child: CircularProgressIndicator());
    final today = p.todayLog; final theme = Theme.of(context);
    return Scaffold(
      appBar: AppBar(
        title: const Text('睡眠ログ', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 22)),
        actions: [IconButton(icon: const Icon(Icons.info_outline_rounded), onPressed: () =>
          showDialog(context: context, builder: (_) => AlertDialog(
            title: const Text('チェックリストについて'),
            content: const Text('本アプリのチェックリストは睡眠科学の一般的な科学的知見に基づき独自に作成したものです。特定の著作物の複製ではありません。'),
            actions: [TextButton(onPressed: () => Navigator.pop(context), child: const Text('閉じる'))])))]),
      body: RefreshIndicator(onRefresh: () => p.loadLogs(),
        child: SingleChildScrollView(physics: const AlwaysScrollableScrollPhysics(),
          padding: const EdgeInsets.all(16),
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            _TodayCard(today: today),
            const SizedBox(height: 24),
            if (p.logs.isNotEmpty) ...[
              _StatsRow(p: p), const SizedBox(height: 24),
              Text('最近の記録', style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w700)),
              const SizedBox(height: 12),
              ...p.recentLogs.map((log) => SleepLogCard(log: log,
                onTap: () => Navigator.push(context, MaterialPageRoute(builder: (_) => LogEntryScreen(existingLog: log)))
                  .then((_) => p.loadLogs()))),
            ] else _EmptyState(),
          ]))),
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => Navigator.push(context,
          MaterialPageRoute(builder: (_) => LogEntryScreen(existingLog: today)))
          .then((_) => p.loadLogs()),
        icon: const Icon(Icons.add_rounded),
        label: Text(today != null ? '今日のログを編集' : '今日の睡眠を記録')));
  });
}

class _TodayCard extends StatelessWidget {
  final dynamic today;
  const _TodayCard({this.today});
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
          style: const TextStyle(color: Colors.white70, fontSize: 13)),
        const SizedBox(height: 8),
        Text(today != null ? '今日のログ記録済み' : '今日のログを記録しよう',
          style: const TextStyle(color: Colors.white, fontSize: 22, fontWeight: FontWeight.w800)),
        if (today != null) ...[
          const SizedBox(height: 12),
          Row(children: [
            QualityStars(rating: today.qualityRating, size: 22, activeColor: Colors.amber),
            const SizedBox(width: 12),
            if (today.sleepDuration != null)
              Text('\${today.sleepDuration!.inHours}時間\${today.sleepDuration!.inMinutes % 60}分',
                style: const TextStyle(color: Colors.white, fontWeight: FontWeight.w700, fontSize: 16))]),
          const SizedBox(height: 8),
          Text('チェック: \${today.checkedCount} / \${today.totalItems}項目',
            style: const TextStyle(color: Colors.white70, fontSize: 13)),
        ] else const Padding(padding: EdgeInsets.only(top: 8),
          child: Text('右下のボタンから記録できます', style: TextStyle(color: Colors.white60, fontSize: 13))),
      ]));
  }
}

class _StatsRow extends StatelessWidget {
  final SleepProvider p;
  const _StatsRow({required this.p});
  @override
  Widget build(BuildContext context) {
    final avg = p.averageSleepDuration; final q = p.averageQuality;
    return Row(children: [
      Expanded(child: _StatCard('平均睡眠時間', avg != null ? '\${avg.inHours}h \${avg.inMinutes%60}m' : '--', Icons.schedule_rounded)),
      const SizedBox(width: 12),
      Expanded(child: _StatCard('平均睡眠の質', q > 0 ? q.toStringAsFixed(1) : '--', Icons.star_rounded)),
      const SizedBox(width: 12),
      Expanded(child: _StatCard('記録日数', '\${p.logs.length}日', Icons.calendar_today_rounded)),
    ]);
  }
}
class _StatCard extends StatelessWidget {
  final String label, value; final IconData icon;
  const _StatCard(this.label, this.value, this.icon);
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(child: Padding(padding: const EdgeInsets.all(12), child: Column(children: [
      Icon(icon, size: 20, color: theme.colorScheme.primary), const SizedBox(height: 6),
      Text(value, style: theme.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.w800, color: theme.colorScheme.primary)),
      const SizedBox(height: 2),
      Text(label, style: theme.textTheme.bodySmall?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.6), fontSize: 10), textAlign: TextAlign.center)])));
  }
}
class _EmptyState extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Center(child: Padding(padding: const EdgeInsets.all(40), child: Column(children: [
      Icon(Icons.bedtime_rounded, size: 80, color: theme.colorScheme.primary.withOpacity(0.3)),
      const SizedBox(height: 16),
      Text('まだ記録がありません', style: theme.textTheme.titleMedium?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.5))),
      const SizedBox(height: 8),
      Text('右下のボタンから今日の睡眠を記録しましょう', style: theme.textTheme.bodySmall?.copyWith(color: theme.colorScheme.onSurface.withOpacity(0.4)), textAlign: TextAlign.center)])));
  }
}
