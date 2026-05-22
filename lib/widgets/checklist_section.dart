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
      Padding(padding: const EdgeInsets.only(bottom: 8), child: Row(children: [
        Text(category.emoji, style: const TextStyle(fontSize: 18)), const SizedBox(width: 8),
        Text(category.label, style: theme.textTheme.titleSmall?.copyWith(
          color: theme.colorScheme.secondary, fontWeight: FontWeight.w700))])),
      ...items.map((item) {
        final checked = results[item.id] ?? false;
        return _Tile(item: item, isChecked: checked, onChanged: (v) => onChanged(MapEntry(item.id, v)));
      }),
      const SizedBox(height: 8),
    ]);
  }
}
class _Tile extends StatelessWidget {
  final ChecklistItem item; final bool isChecked; final ValueChanged<bool> onChanged;
  const _Tile({required this.item, required this.isChecked, required this.onChanged});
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
