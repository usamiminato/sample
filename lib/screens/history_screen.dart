import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/sleep_provider.dart';
import '../widgets/sleep_log_card.dart';
import 'log_entry_screen.dart';

class HistoryScreen extends StatelessWidget {
  const HistoryScreen({super.key});
  @override
  Widget build(BuildContext context) => Consumer<SleepProvider>(builder: (context, p, _) {
    if (p.isLoading) return const Center(child: CircularProgressIndicator());
    return Scaffold(
      appBar: AppBar(title: const Text('記録履歴', style: TextStyle(fontWeight: FontWeight.w800, fontSize: 22))),
      body: p.logs.isEmpty
        ? const Center(child: Text('まだ記録がありません', style: TextStyle(color: Colors.grey)))
        : ListView.builder(padding: const EdgeInsets.all(16), itemCount: p.logs.length,
            itemBuilder: (ctx, i) => SleepLogCard(log: p.logs[i],
              onTap: () => Navigator.push(ctx, MaterialPageRoute(builder: (_) => LogEntryScreen(existingLog: p.logs[i])))
                .then((_) => p.loadLogs()))));
  });
}
