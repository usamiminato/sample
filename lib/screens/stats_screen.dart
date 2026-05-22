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
    return Consumer<SleepProvider>(
      builder: (context, provider, _) {
        if (provider.isLoading) {
          return const Center(child: CircularProgressIndicator());
        }
        final logs = provider.logs.take(14).toList().reversed.toList();
        return Scaffold(
          appBar: AppBar(
            title: const Text('統計',
                style: TextStyle(fontWeight: FontWeight.w800, fontSize: 22)),
          ),
          body: logs.isEmpty
              ? const Center(
                  child: Text('統計を表示するには記録が必要です',
                      style: TextStyle(color: Colors.grey)))
              : SingleChildScrollView(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _SummaryCards(provider: provider),
                      const SizedBox(height: 20),
                      _ChartCard(title: '睡眠時間（過去14日）', child: _DurationChart(logs: logs)),
                      const SizedBox(height: 16),
                      _ChartCard(title: '睡眠の質（過去14日）', child: _QualityChart(logs: logs)),
                      const SizedBox(height: 16),
                      _ChartCard(title: 'チェックスコア（過去14日）', child: _ChecklistChart(logs: logs)),
                      const SizedBox(height: 16),
                      _BreakdownCard(logs: logs),
                    ],
                  ),
                ),
        );
      },
    );
  }
}

class _SummaryCards extends StatelessWidget {
  final SleepProvider provider;
  const _SummaryCards({required this.provider});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final avg = provider.averageSleepDuration;
    final q = provider.averageQuality;
    final recent = provider.logs.take(7).toList();
    final score = recent.isEmpty
        ? 0.0
        : recent.map((l) => l.checklistScore).reduce((a, b) => a + b) / recent.length;
    return Row(children: [
      _Tile(
          label: '平均睡眠時間',
          value: avg != null ? '${avg.inHours}h${avg.inMinutes % 60}m' : '--',
          color: theme.colorScheme.secondary,
          icon: Icons.schedule_rounded),
      const SizedBox(width: 12),
      _Tile(
          label: '平均睡眠の質',
          value: q > 0 ? q.toStringAsFixed(1) : '--',
          color: theme.colorScheme.tertiary,
          icon: Icons.star_rounded),
      const SizedBox(width: 12),
      _Tile(
          label: '平均チェック率',
          value: recent.isNotEmpty ? '${score.toStringAsFixed(0)}%' : '--',
          color: theme.colorScheme.primary,
          icon: Icons.check_circle_rounded),
    ]);
  }
}

class _Tile extends StatelessWidget {
  final String label, value;
  final Color color;
  final IconData icon;
  const _Tile({required this.label, required this.value, required this.color, required this.icon});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Expanded(
      child: Card(
        child: Padding(
          padding: const EdgeInsets.symmetric(vertical: 14, horizontal: 10),
          child: Column(children: [
            Icon(icon, color: color, size: 22),
            const SizedBox(height: 6),
            Text(value,
                style: TextStyle(fontWeight: FontWeight.w800, fontSize: 16, color: color)),
            const SizedBox(height: 2),
            Text(label,
                style: theme.textTheme.bodySmall
                    ?.copyWith(fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.55)),
                textAlign: TextAlign.center),
          ]),
        ),
      ),
    );
  }
}

class _ChartCard extends StatelessWidget {
  final String title;
  final Widget child;
  const _ChartCard({required this.title, required this.child});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(title, style: theme.textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
          const SizedBox(height: 16),
          SizedBox(height: 160, child: child),
        ]),
      ),
    );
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
      alignment: BarChartAlignment.spaceAround,
      maxY: 12,
      barGroups: wd.asMap().entries.map((e) {
        final h = e.value.sleepDuration!.inMinutes / 60.0;
        final color = (h >= 7 && h <= 9) ? Colors.green : Colors.amber;
        return BarChartGroupData(x: e.key, barRods: [
          BarChartRodData(
              toY: h,
              color: color,
              width: 14,
              borderRadius: const BorderRadius.vertical(top: Radius.circular(4)))
        ]);
      }).toList(),
      extraLinesData: ExtraLinesData(horizontalLines: [
        HorizontalLine(y: 7, color: Colors.green.withOpacity(0.5), strokeWidth: 1, dashArray: [4, 4]),
        HorizontalLine(y: 9, color: Colors.green.withOpacity(0.5), strokeWidth: 1, dashArray: [4, 4]),
      ]),
      titlesData: FlTitlesData(
        rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        bottomTitles: AxisTitles(
          sideTitles: SideTitles(
            showTitles: true,
            getTitlesWidget: (v, meta) {
              final i = v.toInt();
              if (i >= wd.length) return const SizedBox();
              return Text(DateFormat('M/d').format(wd[i].date),
                  style: TextStyle(
                      fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
            },
          ),
        ),
        leftTitles: AxisTitles(
          sideTitles: SideTitles(
            showTitles: true,
            reservedSize: 28,
            getTitlesWidget: (v, meta) {
              if (v % 3 != 0) return const SizedBox();
              return Text('${v.toInt()}h',
                  style: TextStyle(
                      fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
            },
          ),
        ),
      ),
      gridData: FlGridData(
        show: true,
        horizontalInterval: 3,
        drawVerticalLine: false,
        getDrawingHorizontalLine: (v) =>
            FlLine(color: theme.colorScheme.onSurface.withOpacity(0.08), strokeWidth: 1),
      ),
      borderData: FlBorderData(show: false),
      barTouchData: BarTouchData(enabled: false),
    ));
  }
}

class _QualityChart extends StatelessWidget {
  final List<SleepLog> logs;
  const _QualityChart({required this.logs});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final spots = logs
        .asMap()
        .entries
        .map((e) => FlSpot(e.key.toDouble(), e.value.qualityRating.toDouble()))
        .toList();
    return LineChart(LineChartData(
      minY: 0,
      maxY: 5,
      lineBarsData: [
        LineChartBarData(
          spots: spots,
          color: theme.colorScheme.tertiary,
          barWidth: 2.5,
          isCurved: true,
          dotData: FlDotData(
              show: true,
              getDotPainter: (_, __, ___, ____) =>
                  FlDotCirclePainter(radius: 4, color: theme.colorScheme.tertiary, strokeWidth: 0)),
          belowBarData:
              BarAreaData(show: true, color: theme.colorScheme.tertiary.withOpacity(0.1)),
        )
      ],
      titlesData: FlTitlesData(
        rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        bottomTitles: AxisTitles(
          sideTitles: SideTitles(
            showTitles: true,
            getTitlesWidget: (v, meta) {
              final i = v.toInt();
              if (i >= logs.length || i % 3 != 0) return const SizedBox();
              return Text(DateFormat('M/d').format(logs[i].date),
                  style: TextStyle(
                      fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
            },
          ),
        ),
        leftTitles: AxisTitles(
          sideTitles: SideTitles(
            showTitles: true,
            reservedSize: 20,
            getTitlesWidget: (v, meta) {
              if (v != v.roundToDouble()) return const SizedBox();
              return Text('${v.toInt()}',
                  style: TextStyle(
                      fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
            },
          ),
        ),
      ),
      gridData: FlGridData(
        show: true,
        horizontalInterval: 1,
        drawVerticalLine: false,
        getDrawingHorizontalLine: (v) =>
            FlLine(color: theme.colorScheme.onSurface.withOpacity(0.08), strokeWidth: 1),
      ),
      borderData: FlBorderData(show: false),
    ));
  }
}

class _ChecklistChart extends StatelessWidget {
  final List<SleepLog> logs;
  const _ChecklistChart({required this.logs});

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final spots = logs
        .asMap()
        .entries
        .map((e) => FlSpot(e.key.toDouble(), e.value.checklistScore))
        .toList();
    return LineChart(LineChartData(
      minY: 0,
      maxY: 100,
      lineBarsData: [
        LineChartBarData(
          spots: spots,
          color: theme.colorScheme.primary,
          barWidth: 2.5,
          isCurved: true,
          dotData: FlDotData(
              show: true,
              getDotPainter: (_, __, ___, ____) =>
                  FlDotCirclePainter(radius: 4, color: theme.colorScheme.primary, strokeWidth: 0)),
          belowBarData:
              BarAreaData(show: true, color: theme.colorScheme.primary.withOpacity(0.1)),
        )
      ],
      titlesData: FlTitlesData(
        rightTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        topTitles: const AxisTitles(sideTitles: SideTitles(showTitles: false)),
        bottomTitles: AxisTitles(
          sideTitles: SideTitles(
            showTitles: true,
            getTitlesWidget: (v, meta) {
              final i = v.toInt();
              if (i >= logs.length || i % 3 != 0) return const SizedBox();
              return Text(DateFormat('M/d').format(logs[i].date),
                  style: TextStyle(
                      fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
            },
          ),
        ),
        leftTitles: AxisTitles(
          sideTitles: SideTitles(
            showTitles: true,
            reservedSize: 28,
            getTitlesWidget: (v, meta) {
              if (v % 50 != 0) return const SizedBox();
              return Text('${v.toInt()}%',
                  style: TextStyle(
                      fontSize: 10, color: theme.colorScheme.onSurface.withOpacity(0.5)));
            },
          ),
        ),
      ),
      gridData: FlGridData(
        show: true,
        horizontalInterval: 25,
        drawVerticalLine: false,
        getDrawingHorizontalLine: (v) =>
            FlLine(color: theme.colorScheme.onSurface.withOpacity(0.08), strokeWidth: 1),
      ),
      borderData: FlBorderData(show: false),
    ));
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
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text('項目別達成率（低い順）',
              style: theme.textTheme.titleSmall?.copyWith(fontWeight: FontWeight.w700)),
          const SizedBox(height: 12),
          ...sorted.take(7).map((e) {
            final rate = e.value.where((v) => v).length / e.value.length;
            final color =
                rate >= 0.8 ? Colors.green : rate >= 0.6 ? Colors.amber : Colors.redAccent;
            return Padding(
              padding: const EdgeInsets.only(bottom: 10),
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                Row(mainAxisAlignment: MainAxisAlignment.spaceBetween, children: [
                  Expanded(
                      child: Text(e.key,
                          style: theme.textTheme.bodySmall
                              ?.copyWith(fontWeight: FontWeight.w500))),
                  Text('${(rate * 100).toStringAsFixed(0)}%',
                      style:
                          TextStyle(fontSize: 12, fontWeight: FontWeight.w700, color: color)),
                ]),
                const SizedBox(height: 4),
                ClipRRect(
                  borderRadius: BorderRadius.circular(4),
                  child: LinearProgressIndicator(
                    value: rate,
                    backgroundColor: theme.colorScheme.onSurface.withOpacity(0.1),
                    valueColor: AlwaysStoppedAnimation(color),
                    minHeight: 5,
                  ),
                ),
              ]),
            );
          }),
        ]),
      ),
    );
  }
}
