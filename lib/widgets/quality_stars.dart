import 'package:flutter/material.dart';
class QualityStars extends StatelessWidget {
  final int rating; final double size; final Color? activeColor;
  const QualityStars({super.key, required this.rating, this.size = 20, this.activeColor});
  @override
  Widget build(BuildContext context) {
    final c = activeColor ?? Theme.of(context).colorScheme.tertiary;
    return Row(mainAxisSize: MainAxisSize.min, children: List.generate(5, (i) => Icon(
      i < rating ? Icons.star_rounded : Icons.star_outline_rounded,
      size: size, color: i < rating ? c : c.withOpacity(0.3))));
  }
}
class QualityStarsSelector extends StatelessWidget {
  final int rating; final ValueChanged<int> onChanged; final double size;
  const QualityStarsSelector({super.key, required this.rating, required this.onChanged, this.size = 36});
  @override
  Widget build(BuildContext context) {
    final c = Theme.of(context).colorScheme.tertiary;
    return Row(mainAxisAlignment: MainAxisAlignment.center, children: List.generate(5, (i) =>
      GestureDetector(onTap: () => onChanged(i + 1),
        child: Padding(padding: const EdgeInsets.symmetric(horizontal: 4),
          child: Icon(i < rating ? Icons.star_rounded : Icons.star_outline_rounded,
            size: size, color: i < rating ? c : c.withOpacity(0.35))))));
  }
}
