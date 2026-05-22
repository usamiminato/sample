enum ChecklistCategory { beforeBed, daytime, morningResult }

class ChecklistItem {
  final String id;
  final String title;
  final String description;
  final ChecklistCategory category;
  const ChecklistItem({required this.id, required this.title, required this.description, required this.category});
}
