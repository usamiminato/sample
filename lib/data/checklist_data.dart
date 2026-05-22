// 睡眠衛生（Sleep Hygiene）科学に基づく独自作成のチェックリスト
import '../models/checklist_item.dart';

const List<ChecklistItem> defaultChecklistItems = [
  ChecklistItem(id: 'caffeine', title: 'カフェインを控えた',
    description: '就寝3時間前以降にコーヒー・緑茶・エナジードリンクなどを摂っていない',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'alcohol', title: 'アルコールを控えた',
    description: '就寝1時間前以降にアルコールを摂っていない',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'meal_timing', title: '夕食のタイミングを守った',
    description: '就寝3時間前以降に重い食事・間食をしていない',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'screen_light', title: 'ブルーライトを避けた',
    description: '就寝1時間前以降にスマートフォン・PC・テレビの強い光を浴びていない',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'bath', title: '入浴した',
    description: '就寝1〜2時間前に38〜40℃のお湯で10〜20分入浴した',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'dark_room', title: '寝室を暗くした',
    description: '遮光カーテンや眼帯などで寝室を十分に暗くした',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'room_temp', title: '寝室の室温を調整した',
    description: '寝室の室温を18〜22℃程度に調整した',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'mind_dump', title: '心配事を書き出した',
    description: '就寝前に明日の不安や気になることをノートや紙に書き出した',
    category: ChecklistCategory.beforeBed),
  ChecklistItem(id: 'morning_light', title: '朝の光を浴びた',
    description: '起床後30分以内に日光または明るい光を浴びた',
    category: ChecklistCategory.daytime),
  ChecklistItem(id: 'wake_consistency', title: '起床時刻が一定だった',
    description: '昨日と今日の起床時刻のずれが30分以内に収まっている',
    category: ChecklistCategory.daytime),
  ChecklistItem(id: 'exercise', title: '日中に運動した',
    description: '日中に20分以上の軽い有酸素運動をした',
    category: ChecklistCategory.daytime),
  ChecklistItem(id: 'nap', title: '仮眠は適切だった',
    description: '日中に仮眠をとった場合、午後3時前・20分以内に収めた',
    category: ChecklistCategory.daytime),
  ChecklistItem(id: 'sleep_duration', title: '十分な睡眠時間を確保した',
    description: '昨夜の睡眠時間は7〜9時間だった',
    category: ChecklistCategory.morningResult),
  ChecklistItem(id: 'wake_feeling', title: 'すっきりと目覚めた',
    description: '目覚めたとき、身体のだるさや強い眠気が少なかった',
    category: ChecklistCategory.morningResult),
];

extension ChecklistCategoryLabel on ChecklistCategory {
  String get label {
    switch (this) {
      case ChecklistCategory.beforeBed: return '就寝前チェック';
      case ChecklistCategory.daytime: return '日中の行動チェック';
      case ChecklistCategory.morningResult: return '今朝の結果チェック';
    }
  }
  String get emoji {
    switch (this) {
      case ChecklistCategory.beforeBed: return '🌙';
      case ChecklistCategory.daytime: return '☀️';
      case ChecklistCategory.morningResult: return '🌅';
    }
  }
}
