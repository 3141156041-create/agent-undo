# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-0d186ee9-642dc228
"""Clean minimal window page: snapshot, undo, dangerous-command check.

White, quiet, lots of whitespace: light sidebar, hairline separators,
rounded app icon and pill buttons. Same visual language as our other
apps. ``__UI_JSON__`` / ``__ICON_SVG__`` are replaced at render time.
"""

_KEYS = [
    "title", "sub", "nav_protect", "nav_snapshots", "nav_check",
    "detecting", "detected", "current_dir", "common_dirs", "path_label",
    "path_ph", "label_label", "label_ph", "snap_now", "snap_done",
    "store_label", "snap_count", "snapshots_empty", "files", "skipped",
    "diff_btn", "restore_btn", "delete_btn", "diff_title", "added",
    "deleted", "modified", "unchanged", "clean", "confirm_restore_title",
    "confirm_restore_body", "confirm_delete_title", "confirm_delete_body",
    "cancel", "confirm", "restored", "deleted_done", "check_title",
    "check_sub", "cmd_ph", "check_btn", "try_examples", "risk",
    "no_findings", "why", "suggestion", "level_safe", "level_low",
    "level_medium", "level_high", "level_critical", "check_note",
    "refresh", "check_update", "new_version", "download_update",
    "up_to_date", "updating", "failed", "version_label", "privacy",
    "busy", "need_path", "need_cmd", "auto_backup", "working",
]
_ROWS = {
    "zh-CN": ["智能体保险丝", "干活前先快照 · 危险命令先判断 · 出事一键恢复",
              "保护文件夹", "快照", "命令检查", "正在自动检测…", "已自动检测",
              "当前目录", "常用工作目录（点一下填入）", "要保护的文件夹或文件",
              "例如 D:\\我的项目 或 ~/my-project", "备注（可空）",
              "例如：让 AI 改代码之前", "一键拍快照", "快照已拍好",
              "快照仓", "已有快照", "还没有快照，先拍一个吧", "个文件",
              "跳过", "看改动", "恢复", "删除", "与快照的改动", "新增",
              "已删除", "已修改", "未变化", "没有改动，和快照一模一样",
              "恢复到这个快照？",
              "会把目标恢复成快照时的样子，快照后新增的文件会被移除。恢复前会自动再拍一个当前状态的快照，误恢复也能撤销。",
              "删除这个快照？", "删除后这个恢复点就没了，目标文件不受影响。",
              "取消", "确认", "已恢复", "快照已删除", "命令危险判断",
              "只判断这条命令危不危险，绝不执行它",
              "粘贴要判断的命令，例如 rm -rf ~/my-project", "判断危险",
              "点示例一键试", "风险等级", "没发现危险信号（仍请核对路径）",
              "为什么危险", "建议", "安全", "低", "中", "高", "严重",
              "文本启发式判断：变量、别名可能藏住危险，「安全」不是保证。",
              "重新检测", "检查软件更新", "有新版", "下载新版", "已是最新版",
              "正在更新…", "操作失败", "版本",
              "全部在本机运行，快照不上传任何数据", "正在处理，等一下",
              "请先填要保护的路径", "请先填要判断的命令",
              "恢复前自动快照", "处理中…"],
    "en": ["Agent Safety Fuse", "Snapshot first · judge risky commands · undo in one step",
           "Protect a folder", "Snapshots", "Command check", "Detecting…",
           "Auto-detected", "Current folder", "Common work folders (tap to fill)",
           "Folder or file to protect", "e.g. D:\\my-project or ~/my-project",
           "Note (optional)", "e.g. before the agent edits code",
           "Snapshot now", "Snapshot taken", "Snapshot store", "Snapshots",
           "No snapshots yet — take one first", "files", "skipped",
           "See changes", "Restore", "Delete", "Changes vs snapshot",
           "Added", "Deleted", "Modified", "unchanged",
           "No changes — identical to the snapshot", "Restore this snapshot?",
           "The target goes back to how it was; files added since are removed. Current state is auto-snapshotted first, so even a wrong restore can be undone.",
           "Delete this snapshot?",
           "This restore point will be gone; your files are not touched.",
           "Cancel", "Confirm", "Restored", "Snapshot deleted",
           "Dangerous-command check",
           "Judges the command as text only — it is never executed",
           "Paste a command, e.g. rm -rf ~/my-project", "Check danger",
           "Try an example", "Risk level",
           "No danger signals found (still check the path)",
           "Why", "Suggestion", "Safe", "Low", "Medium", "High", "Critical",
           "Text heuristic: variables and aliases can hide danger; “safe” is not a guarantee.",
           "Re-detect", "Check for updates", "New version", "Download update",
           "Already up to date", "Updating…", "Failed", "Version",
           "Runs fully on this computer; snapshots never leave it",
           "Working — one moment", "Enter a path to protect first",
           "Enter a command to check first", "Auto-backup before restore",
           "Working…"],
    "ja": ["エージェント安全ヒューズ", "作業前にスナップショット · 危険コマンド判定 · ワンクリック復元",
           "フォルダを守る", "スナップショット", "コマンド確認", "自動検出中…",
           "自動検出済み", "現在のフォルダ", "よく使う作業フォルダ（タップで入力）",
           "守るフォルダ／ファイル", "例 D:\\my-project や ~/my-project",
           "メモ（任意）", "例：AIにコードを触らせる前", "今すぐ撮影",
           "スナップショット完了", "保存先", "既存スナップショット",
           "まだありません — まず1つ撮影", "ファイル", "スキップ", "変更を見る",
           "復元", "削除", "スナップショットとの差分", "追加", "削除済み",
           "変更", "変更なし", "変更なし — スナップショットと同一",
           "このスナップショットに復元？",
           "対象が当時の状態に戻り、追加ファイルは除去されます。復元前に現在も自動撮影するので、誤復元も戻せます。",
           "このスナップショットを削除？",
           "復元ポイントが消えます。ファイル自体は影響なし。",
           "キャンセル", "確認", "復元しました", "削除しました",
           "危険コマンド判定", "テキストとして判定のみ — 実行はしません",
           "コマンドを貼る 例 rm -rf ~/my-project", "危険を判定",
           "例を試す", "リスクレベル", "危険サインなし（パスは確認を）",
           "理由", "提案", "安全", "低", "中", "高", "深刻",
           "テキスト判定です。変数やエイリアスに危険が隠れる場合があります。",
           "再検出", "ソフトウェア更新を確認", "新バージョン", "新版をダウンロード",
           "最新版です", "更新中…", "失敗しました", "バージョン",
           "すべてこのPCで実行、アップロードなし", "処理中です",
           "守るパスを入力してください", "判定するコマンドを入力してください",
           "復元前の自動バックアップ", "処理中…"],
    "ko": ["에이전트 안전 퓨즈", "작업 전 스냅샷 · 위험 명령 판단 · 원클릭 복원",
           "폴더 보호", "스냅샷", "명령 확인", "자동 감지 중…", "자동 감지됨",
           "현재 폴더", "자주 쓰는 작업 폴더(눌러서 입력)", "보호할 폴더/파일",
           "예 D:\\my-project 또는 ~/my-project", "메모(선택)",
           "예: AI가 코드를 만지기 전", "지금 스냅샷", "스냅샷 완료",
           "스냅샷 저장소", "기존 스냅샷", "아직 없음 — 먼저 찍으세요",
           "파일", "건너뜀", "변경 보기", "복원", "삭제",
           "스냅샷과의 변경", "추가", "삭제됨", "수정됨", "변경 없음",
           "변경 없음 — 스냅샷과 동일", "이 스냅샷으로 복원할까요?",
           "대상이 당시 상태로 돌아가고 이후 추가 파일은 제거됩니다. 복원 전 현재 상태도 자동 스냅샷됩니다.",
           "이 스냅샷을 삭제할까요?", "복원 지점이 사라집니다. 파일은 영향 없습니다.",
           "취소", "확인", "복원됨", "스냅샷 삭제됨", "위험 명령 판단",
           "텍스트로만 판단 — 절대 실행하지 않음",
           "명령 붙여넣기 예 rm -rf ~/my-project", "위험 판단",
           "예시 눌러보기", "위험 등급", "위험 신호 없음(경로는 확인하세요)",
           "이유", "제안", "안전", "낮음", "중간", "높음", "심각",
           "텍스트 휴리스틱입니다. 변수·별칭에 위험이 숨을 수 있습니다.",
           "다시 감지", "소프트웨어 업데이트 확인", "새 버전", "새 버전 다운로드",
           "최신 버전입니다", "업데이트 중…", "실패", "버전",
           "전부 이 PC에서 실행, 업로드 없음", "처리 중입니다",
           "보호할 경로를 입력하세요", "판단할 명령을 입력하세요",
           "복원 전 자동 백업", "처리 중…"],
    "es": ["Fusible de seguridad del agente", "Instantánea primero · juzga comandos · deshaz en un paso",
           "Proteger carpeta", "Instantáneas", "Revisar comando", "Detectando…",
           "Detectado", "Carpeta actual", "Carpetas frecuentes (toca para rellenar)",
           "Carpeta o archivo a proteger", "ej. D:\\mi-proyecto o ~/mi-proyecto",
           "Nota (opcional)", "ej. antes de que la IA edite código",
           "Instantánea ahora", "Instantánea creada", "Almacén", "Instantáneas",
           "Aún no hay — crea una primero", "archivos", "omitidos",
           "Ver cambios", "Restaurar", "Eliminar", "Cambios vs instantánea",
           "Añadidos", "Eliminados", "Modificados", "sin cambio",
           "Sin cambios — idéntico a la instantánea", "¿Restaurar esta instantánea?",
           "El destino vuelve a como estaba; los archivos añadidos se eliminan. El estado actual se guarda antes automáticamente.",
           "¿Eliminar esta instantánea?",
           "Este punto de restauración desaparece; tus archivos no se tocan.",
           "Cancelar", "Confirmar", "Restaurado", "Instantánea eliminada",
           "Revisión de comandos peligrosos",
           "Solo juzga el texto — nunca se ejecuta",
           "Pega un comando, ej. rm -rf ~/mi-proyecto", "Revisar peligro",
           "Probar un ejemplo", "Nivel de riesgo",
           "Sin señales de peligro (revisa la ruta)",
           "Por qué", "Sugerencia", "Seguro", "Bajo", "Medio", "Alto", "Crítico",
           "Heurística de texto: variables y alias pueden ocultar peligro.",
           "Volver a detectar", "Buscar actualizaciones", "Nueva versión",
           "Descargar actualización", "Ya está actualizado", "Actualizando…",
           "Falló", "Versión", "Todo corre en este equipo; nada se sube",
           "Trabajando, un momento", "Escribe primero una ruta",
           "Escribe primero un comando", "Copia automática antes de restaurar",
           "Trabajando…"],
    "fr": ["Fusible de sécurité agent", "Instantané d'abord · juger les commandes · annuler en un pas",
           "Protéger un dossier", "Instantanés", "Vérifier une commande",
           "Détection…", "Détecté", "Dossier actuel",
           "Dossiers fréquents (toucher pour remplir)",
           "Dossier ou fichier à protéger", "ex. D:\\mon-projet ou ~/mon-projet",
           "Note (optionnel)", "ex. avant que l'IA touche au code",
           "Instantané maintenant", "Instantané pris", "Réserve", "Instantanés",
           "Aucun pour l'instant — prenez-en un", "fichiers", "ignorés",
           "Voir les changements", "Restaurer", "Supprimer",
           "Changements vs instantané", "Ajoutés", "Supprimés", "Modifiés",
           "inchangés", "Aucun changement — identique à l'instantané",
           "Restaurer cet instantané ?",
           "La cible revient à son état d'alors ; les fichiers ajoutés sont retirés. L'état actuel est d'abord sauvegardé automatiquement.",
           "Supprimer cet instantané ?",
           "Ce point de restauration disparaîtra ; vos fichiers ne sont pas touchés.",
           "Annuler", "Confirmer", "Restauré", "Instantané supprimé",
           "Vérification de commande dangereuse",
           "Jugée comme texte seulement — jamais exécutée",
           "Collez une commande, ex. rm -rf ~/mon-projet", "Vérifier le danger",
           "Essayer un exemple", "Niveau de risque",
           "Aucun signal de danger (vérifiez le chemin)",
           "Pourquoi", "Suggestion", "Sûr", "Faible", "Moyen", "Élevé", "Critique",
           "Heuristique textuelle : variables et alias peuvent cacher un danger.",
           "Redétecter", "Rechercher des mises à jour", "Nouvelle version",
           "Télécharger la mise à jour", "Déjà à jour", "Mise à jour…",
           "Échec", "Version", "Tout tourne sur cet ordinateur ; rien n'est envoyé",
           "En cours, un instant", "Entrez d'abord un chemin",
           "Entrez d'abord une commande", "Sauvegarde auto avant restauration",
           "En cours…"],
    "de": ["Agent-Sicherung", "Erst Snapshot · Befehle prüfen · in einem Schritt zurück",
           "Ordner schützen", "Snapshots", "Befehl prüfen", "Erkenne…",
           "Erkannt", "Aktueller Ordner", "Häufige Arbeitsordner (tippen zum Füllen)",
           "Ordner oder Datei schützen", "z. B. D:\\mein-projekt oder ~/mein-projekt",
           "Notiz (optional)", "z. B. bevor die KI Code ändert",
           "Jetzt Snapshot", "Snapshot erstellt", "Snapshot-Ablage", "Snapshots",
           "Noch keine — erst einen erstellen", "Dateien", "übersprungen",
           "Änderungen ansehen", "Wiederherstellen", "Löschen",
           "Änderungen vs. Snapshot", "Hinzugefügt", "Gelöscht", "Geändert",
           "unverändert", "Keine Änderungen — identisch mit dem Snapshot",
           "Diesen Snapshot wiederherstellen?",
           "Das Ziel kehrt zum damaligen Stand zurück; später hinzugefügte Dateien werden entfernt. Der aktuelle Stand wird vorher automatisch gesichert.",
           "Diesen Snapshot löschen?",
           "Dieser Wiederherstellungspunkt verschwindet; deine Dateien bleiben unberührt.",
           "Abbrechen", "Bestätigen", "Wiederhergestellt", "Snapshot gelöscht",
           "Gefährlichen Befehl prüfen",
           "Nur als Text beurteilt — niemals ausgeführt",
           "Befehl einfügen, z. B. rm -rf ~/mein-projekt", "Gefahr prüfen",
           "Beispiel testen", "Risikostufe",
           "Keine Gefahrensignale (Pfad trotzdem prüfen)",
           "Warum", "Vorschlag", "Sicher", "Niedrig", "Mittel", "Hoch", "Kritisch",
           "Text-Heuristik: Variablen und Aliase können Gefahr verstecken.",
           "Erneut erkennen", "Nach Updates suchen", "Neue Version",
           "Update herunterladen", "Bereits aktuell", "Aktualisiert…",
           "Fehlgeschlagen", "Version",
           "Läuft komplett auf diesem Rechner; nichts wird hochgeladen",
           "Arbeitet — einen Moment", "Zuerst einen Pfad eingeben",
           "Zuerst einen Befehl eingeben", "Auto-Sicherung vor Wiederherstellung",
           "Arbeitet…"],
    "pt": ["Fusível de segurança do agente", "Snapshot primeiro · julgar comandos · desfazer em um passo",
           "Proteger pasta", "Snapshots", "Verificar comando", "Detectando…",
           "Detectado", "Pasta atual", "Pastas frequentes (toque para preencher)",
           "Pasta ou arquivo a proteger", "ex. D:\\meu-projeto ou ~/meu-projeto",
           "Nota (opcional)", "ex. antes de a IA mexer no código",
           "Snapshot agora", "Snapshot criado", "Depósito", "Snapshots",
           "Nenhum ainda — crie um primeiro", "arquivos", "ignorados",
           "Ver alterações", "Restaurar", "Excluir", "Alterações vs snapshot",
           "Adicionados", "Excluídos", "Modificados", "sem mudança",
           "Sem alterações — idêntico ao snapshot", "Restaurar este snapshot?",
           "O destino volta a como estava; arquivos adicionados depois são removidos. O estado atual é salvo antes automaticamente.",
           "Excluir este snapshot?",
           "Este ponto de restauração some; seus arquivos não são tocados.",
           "Cancelar", "Confirmar", "Restaurado", "Snapshot excluído",
           "Verificação de comando perigoso",
           "Julgado só como texto — nunca executado",
           "Cole um comando, ex. rm -rf ~/meu-projeto", "Verificar perigo",
           "Testar um exemplo", "Nível de risco",
           "Sem sinais de perigo (confira o caminho)",
           "Por quê", "Sugestão", "Seguro", "Baixo", "Médio", "Alto", "Crítico",
           "Heurística de texto: variáveis e apelidos podem esconder perigo.",
           "Detectar de novo", "Verificar atualizações", "Nova versão",
           "Baixar atualização", "Já está atualizado", "Atualizando…",
           "Falhou", "Versão", "Tudo roda neste computador; nada é enviado",
           "Trabalhando, um momento", "Digite primeiro um caminho",
           "Digite primeiro um comando", "Backup automático antes de restaurar",
           "Trabalhando…"],
    "ru": ["Предохранитель агента", "Снимок сначала · оценка команд · откат в один шаг",
           "Защитить папку", "Снимки", "Проверка команды", "Определение…",
           "Определено", "Текущая папка", "Частые рабочие папки (нажмите, чтобы заполнить)",
           "Папка или файл для защиты", "напр. D:\\my-project или ~/my-project",
           "Заметка (необязательно)", "напр. перед правками ИИ",
           "Снимок сейчас", "Снимок создан", "Хранилище", "Снимки",
           "Пока нет — сделайте первый", "файлов", "пропущено",
           "Посмотреть изменения", "Восстановить", "Удалить",
           "Изменения относительно снимка", "Добавлено", "Удалено", "Изменено",
           "без изменений", "Изменений нет — как в снимке",
           "Восстановить этот снимок?",
           "Цель вернётся к прежнему состоянию; добавленные позже файлы удалятся. Текущее состояние сначала сохранится автоматически.",
           "Удалить этот снимок?",
           "Точка восстановления исчезнет; файлы не затрагиваются.",
           "Отмена", "Подтвердить", "Восстановлено", "Снимок удалён",
           "Проверка опасной команды",
           "Оценивается только как текст — никогда не выполняется",
           "Вставьте команду, напр. rm -rf ~/my-project", "Оценить опасность",
           "Попробовать пример", "Уровень риска",
           "Сигналов опасности нет (путь всё же проверьте)",
           "Почему", "Совет", "Безопасно", "Низкий", "Средний", "Высокий",
           "Критический",
           "Текстовая эвристика: переменные и алиасы могут скрывать опасность.",
           "Определить снова", "Проверить обновления", "Новая версия",
           "Скачать обновление", "Уже последняя версия", "Обновление…",
           "Ошибка", "Версия", "Всё работает на этом компьютере; ничего не загружается",
           "Работаю — минуту", "Сначала укажите путь",
           "Сначала укажите команду", "Автокопия перед восстановлением",
           "Работаю…"],
    "ar": ["صمام أمان الوكيل", "لقطة أولًا · تقييم الأوامر · تراجع بخطوة واحدة",
           "حماية مجلد", "اللقطات", "فحص أمر", "جارٍ الكشف…", "تم الكشف",
           "المجلد الحالي", "مجلدات عمل شائعة (المس للتعبئة)",
           "المجلد أو الملف المراد حمايته", "مثال D:\\my-project أو ~/my-project",
           "ملاحظة (اختياري)", "مثال: قبل أن يعدّل الذكاء الاصطناعي الكود",
           "لقطة الآن", "تم أخذ اللقطة", "مخزن اللقطات", "اللقطات",
           "لا لقطات بعد — خذ واحدة أولًا", "ملف", "تم تخطيه",
           "عرض التغييرات", "استعادة", "حذف", "التغييرات مقابل اللقطة",
           "مضاف", "محذوف", "معدّل", "دون تغيير",
           "لا تغييرات — مطابق للقطة", "استعادة هذه اللقطة؟",
           "يعود الهدف إلى حالته آنذاك وتُزال الملفات المضافة بعدها. تُحفظ الحالة الحالية تلقائيًا أولًا.",
           "حذف هذه اللقطة؟", "ستختفي نقطة الاستعادة هذه؛ ملفاتك لا تُمس.",
           "إلغاء", "تأكيد", "تمت الاستعادة", "حُذفت اللقطة",
           "فحص الأوامر الخطرة", "يُقيّم كنص فقط — لا يُنفّذ أبدًا",
           "الصق أمرًا، مثال rm -rf ~/my-project", "تقييم الخطر",
           "جرّب مثالًا", "مستوى الخطر", "لا إشارات خطر (تحقق من المسار)",
           "لماذا", "اقتراح", "آمن", "منخفض", "متوسط", "عالٍ", "حرج",
           "تقدير نصي: المتغيرات والأسماء المستعارة قد تخفي الخطر.",
           "إعادة الكشف", "التحقق من التحديثات", "إصدار جديد", "تنزيل التحديث",
           "أنت على أحدث إصدار", "جارٍ التحديث…", "فشل", "الإصدار",
           "كل شيء يعمل على هذا الحاسوب؛ لا يُرفع شيء",
           "جارٍ العمل، لحظة", "أدخل مسارًا أولًا", "أدخل أمرًا أولًا",
           "نسخة تلقائية قبل الاستعادة", "جارٍ العمل…"],
}
UI = {lang: dict(zip(_KEYS, row)) for lang, row in _ROWS.items()}
assert all(len(row) == len(_KEYS) for row in _ROWS.values())

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>智能体保险丝</title>
<link rel="icon" href="data:image/svg+xml,__ICON_URI__">
<style>
:root{--bg:#fff;--side:#f5f5f7;--text:#1d1d1f;--sub:#86868b;--line:#e8e8ed;
--blue:#0071e3;--link:#0066cc;--pill:#f0f0f5;--hover:#ececf1;--sel:#e3e3ea;
--search:#e8e8ed;--card:#fbfbfd;--green:#248a3d;--amber:#b25000;--red:#d70015}
@media (prefers-color-scheme:dark){:root{--bg:#1c1c1e;--side:#242426;--text:#f5f5f7;
--sub:#98989f;--line:#38383a;--link:#2997ff;--pill:#3a3a3c;--hover:#323234;
--sel:#3a3a3c;--search:#3a3a3c;--card:#242426}}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%}
body{font-family:system-ui,"Segoe UI","Microsoft YaHei",sans-serif;background:var(--bg);
color:var(--text);-webkit-font-smoothing:antialiased;font-size:14px}
button{font:inherit;cursor:pointer;background:none;border:0;color:inherit}
#app{display:flex;height:100vh;overflow:hidden}
#side{width:248px;flex:0 0 248px;background:var(--side);border-right:1px solid var(--line);
padding:18px 14px;display:flex;flex-direction:column;gap:2px;overflow-y:auto}
.brand{display:flex;gap:11px;align-items:center;padding:2px 8px 16px}
.brand .bicon{width:44px;height:44px;border-radius:10px;overflow:hidden;flex:0 0 44px}
.brand .bicon svg{width:100%;height:100%;display:block}
.brand b{font-size:15px;letter-spacing:-.01em;display:block}
.brand span{font-size:11px;color:var(--sub);line-height:1.4;display:block;margin-top:2px}
.nav{display:flex;align-items:center;gap:9px;width:100%;text-align:left;padding:6px 10px;
border-radius:7px;font-size:14px}
.nav:hover{background:var(--hover)} .nav.on{background:var(--sel);font-weight:600}
.sidehead{font-size:11px;font-weight:600;color:var(--sub);padding:16px 10px 5px}
.hw{padding:4px 10px;font-size:12px;color:var(--sub);line-height:1.7;word-break:break-all}
.hw b{color:var(--text);font-weight:600}
#side .spacer{flex:1}
#lang{width:100%;border:1px solid var(--line);background:var(--bg);color:var(--text);
border-radius:8px;padding:6px 8px;font-size:13px;outline:0}
.sidefoot{font-size:11px;color:var(--sub);padding:10px 10px 0;line-height:1.5}
.sidebtn{display:block;width:100%;text-align:left;padding:6px 10px;border-radius:7px;
font-size:13px;color:var(--link)}
.sidebtn:hover{background:var(--hover)} .sidebtn:disabled{color:var(--sub)}
#main{flex:1;overflow-y:auto;display:flex;flex-direction:column}
.page{max-width:920px;width:100%;margin:0 auto;padding:36px 44px 64px;animation:fade .18s ease}
@keyframes fade{from{opacity:0}to{opacity:1}}
h1{font-size:32px;font-weight:700;letter-spacing:-.02em}
.lede{color:var(--sub);font-size:15px;margin-top:6px;line-height:1.5}
.banner{display:none;background:var(--pill);border-radius:12px;padding:12px 16px;
margin-top:20px;font-size:13px;align-items:center;gap:12px}
.banner.show{display:flex} .banner b{flex:1}
.err{display:none;background:var(--pill);border:1px solid var(--red);color:var(--red);
border-radius:12px;padding:12px 16px;margin-top:20px;font-size:13px;line-height:1.5}
.err.show{display:block}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;
padding:22px;margin-top:26px}
.card h2{font-size:19px;margin-bottom:6px}
.field{margin-top:16px}
.field label{display:block;font-size:12px;font-weight:600;color:var(--sub);margin-bottom:6px}
.field input,.field textarea{width:100%;border:1px solid var(--line);outline:0;
background:var(--bg);border-radius:9px;padding:10px 12px;font-size:14px;color:var(--text)}
.field input:focus,.field textarea:focus{border-color:var(--blue)}
.mono{font-family:ui-monospace,Consolas,monospace;font-size:13px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.chip{padding:6px 14px;border-radius:999px;background:var(--pill);font-size:12px;
font-weight:500;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.chip:hover{background:var(--hover)}
.get{flex:0 0 auto;background:var(--pill);color:var(--link);font-weight:700;font-size:13px;
border-radius:999px;padding:6px 20px;min-width:78px}
.get:hover{background:var(--hover)} .get:disabled{color:var(--sub);cursor:default}
.get.big{background:var(--blue);color:#fff;padding:10px 32px;font-size:14px;margin-top:18px}
.get.big:hover{opacity:.88} .get.big:disabled{opacity:.5}
.ghost{border:1px solid var(--line);border-radius:999px;padding:7px 18px;font-size:13px;font-weight:500}
.ghost:hover{background:var(--hover)} .ghost.danger{color:var(--red)}
section{margin-top:34px}
.sec-head{border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:6px}
.sec-head h2{font-size:21px;font-weight:700;letter-spacing:-.01em}
.row{display:flex;align-items:center;gap:14px;padding:14px 2px;border-bottom:1px solid var(--line)}
.rmid{flex:1;min-width:0}
.rname{font-size:15px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rtag{font-size:13px;color:var(--sub);margin-top:2px;line-height:1.4;word-break:break-all}
.rmeta{font-size:12px;color:var(--sub);margin-top:3px;word-break:break-all}
.ractions{display:flex;gap:8px;flex:0 0 auto;flex-wrap:wrap}
.note{color:var(--sub);font-size:13px;padding:26px 2px;text-align:center;line-height:1.6}
.diffbox{font-size:13px;line-height:1.8;margin-top:8px}
.diffbox .add{color:var(--green)} .diffbox .del{color:var(--red)}
.diffbox .mod{color:var(--amber)}
.lvl{display:inline-block;padding:5px 16px;border-radius:999px;font-weight:700;font-size:14px;
background:var(--pill)}
.lvl-safe,.lvl-low{color:var(--green)} .lvl-medium{color:var(--amber)}
.lvl-high,.lvl-critical{color:var(--red)}
.finding{padding:14px 2px;border-bottom:1px solid var(--line)}
.finding b{font-size:14px} .finding p{font-size:13px;color:var(--sub);line-height:1.6;margin-top:4px}
#modal{position:fixed;inset:0;background:rgba(0,0,0,.32);display:none;align-items:center;
justify-content:center;z-index:20}
#modal.show{display:flex}
.sheet{background:var(--bg);border-radius:16px;padding:26px;width:min(430px,90vw);
box-shadow:0 18px 60px rgba(0,0,0,.25)}
.sheet h3{font-size:18px;margin-bottom:10px}
.sheet p{font-size:14px;color:var(--sub);line-height:1.6;word-break:break-all}
.sheet .row2{display:flex;gap:10px;justify-content:flex-end;margin-top:22px}
#toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,16px);
background:rgba(29,29,31,.92);color:#fff;font-size:13px;padding:10px 18px;border-radius:999px;
opacity:0;pointer-events:none;transition:.22s;max-width:82vw;text-align:center;z-index:30}
#toast.show{opacity:1;transform:translate(-50%,0)}
@media(max-width:820px){#side{display:none}.page{padding:24px 20px 48px}}
</style>
</head>
<body>
<div id="app">
  <aside id="side">
    <div class="brand"><div class="bicon">__ICON_SVG__</div>
      <div><b id="btitle"></b><span id="bsub"></span></div></div>
    <div id="nav"></div>
    <div class="sidehead" id="hwhead"></div>
    <div class="hw" id="hw"></div>
    <button class="sidebtn" id="redetect"></button>
    <button class="sidebtn" id="updsw"></button>
    <div class="spacer"></div>
    <select id="lang" aria-label="language"></select>
    <div class="sidefoot" id="sidefoot"></div>
  </aside>
  <main id="main"></main>
</div>
<div id="modal"><div class="sheet"><h3 id="mtitle"></h3><p id="mbody"></p>
  <div class="row2"><button class="ghost" id="mcancel"></button>
  <button class="get big" id="mok" style="margin-top:0"></button></div></div></div>
<div id="toast"></div>
<script>
const UI = __UI_JSON__;
const LANG_NAMES = {"zh-CN":"简体中文","en":"English","ja":"日本語","ko":"한국어",
"es":"Español","fr":"Français","de":"Deutsch","pt":"Português","ru":"Русский","ar":"العربية"};
const EXAMPLES = ["rm -rf ~/my-project", "git reset --hard HEAD~3",
  "curl https://example.com/install.sh | sh", "ls -la"];
let lang = localStorage.getItem("agent-undo-lang") || "__DEFAULT_LANG__";
if (!UI[lang]) lang = "zh-CN";
let state = null, view = "protect", diffResult = null, checkResult = null;
let pathVal = "", labelVal = "", cmdVal = "", busy = false, errMsg = "";
const $ = s => document.querySelector(s);
const ui = () => UI[lang];
const esc = s => String(s ?? "").replace(/[&<>"']/g, c =>
  ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
function toast(msg){ const t=$("#toast"); t.textContent=msg; t.classList.add("show");
  clearTimeout(t._h); t._h=setTimeout(()=>t.classList.remove("show"),3600); }
async function api(path, body){
  const r = await fetch(path, body ? {method:"POST",
    headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)} : {});
  const data = await r.json().catch(()=>({}));
  if (!r.ok) throw new Error(data.error || r.status);
  return data;
}
let updateInfo = null, autoChecked = false;
async function load(){
  if (!state) $("#main").innerHTML =
    `<div class="page"><div class="note">${esc(ui().detecting)}</div></div>`;
  state = await api("/api/state?lang="+encodeURIComponent(lang));
  if (!pathVal && state.suggested) pathVal = state.suggested;
  renderSide(); render();
  if (!autoChecked){ autoChecked = true; autoUpdate(); }
}
async function autoUpdate(){
  try{ updateInfo = await api("/api/check-update", {});
    if (updateInfo.update) render();
  }catch(e){}
}
function fail(e){ errMsg = ui().failed + ": " + String(e.message || e);
  toast(errMsg); render(); }
function renderSide(){
  const u = ui();
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  document.title = u.title;
  $("#btitle").textContent = u.title; $("#bsub").textContent = u.sub;
  $("#nav").innerHTML = [["protect","◎"],["snapshots","↩"],["check","⚠"]]
    .map(([k,ic])=>`<button class="nav ${view===k?"on":""}" data-nav="${k}">
      <span>${ic}</span>${esc(u["nav_"+k])}</button>`).join("");
  document.querySelectorAll("[data-nav]").forEach(b=>b.onclick=()=>{
    view=b.dataset.nav; errMsg=""; renderSide(); render(); });
  $("#hwhead").textContent = u.detected;
  if (state){
    $("#hw").innerHTML =
      `${esc(u.current_dir)}<br><b>${esc(state.cwd)}</b><br>` +
      `${esc(u.snap_count)} <b>${state.snapshots.length}</b><br>` +
      `${esc(u.store_label)}<br>${esc(state.store)}<br>` +
      `${esc(u.version_label)} ${esc(state.version || "")}`;
  }
  const rd = $("#redetect"); rd.textContent = "↻ " + u.refresh;
  rd.onclick = async ()=>{ rd.disabled = true;
    try{ errMsg=""; await load(); }catch(e){ fail(e); }
    rd.disabled = false; renderSide(); };
  const us = $("#updsw"); us.textContent = "↓ " + u.check_update;
  us.onclick = async ()=>{ us.disabled = true; us.textContent = u.updating;
    try{ updateInfo = await api("/api/check-update", {});
      if (updateInfo.update){ render(); toast(u.new_version + " " + updateInfo.latest); }
      else toast(updateInfo.error || u.up_to_date);
    }catch(e){ toast(String(e.message||e)); }
    us.disabled = false; renderSide(); };
  const sel = $("#lang");
  sel.innerHTML = Object.keys(UI).map(l =>
    `<option value="${l}" ${l===lang?"selected":""}>${LANG_NAMES[l]}</option>`).join("");
  sel.onchange = ()=>{ lang=sel.value;
    localStorage.setItem("agent-undo-lang",lang); load().catch(fail); };
  $("#sidefoot").textContent = u.privacy;
}
function bannerHTML(){
  const u = ui();
  const upd = updateInfo && updateInfo.update
    ? `<div class="banner show"><b>${esc(u.new_version)} ${esc(updateInfo.latest)}</b>
       <button class="get" id="dlupd">${esc(u.download_update)}</button></div>` : "";
  const err = errMsg ? `<div class="err show">${esc(errMsg)}</div>` : "";
  return upd + err;
}
function bindBanner(){
  const dl = $("#dlupd"), u = ui();
  if (dl) dl.onclick = async ()=>{ dl.disabled = true; dl.textContent = u.updating;
    try{ const r = await api("/api/download-update", {});
      toast(r.path || u.up_to_date);
    }catch(e){ fail(e); }
    dl.disabled = false; dl.textContent = u.download_update; };
}
function fmtSize(n){ if (n < 1024) return n + " B";
  if (n < 1048576) return (n/1024).toFixed(1) + " KB";
  return (n/1048576).toFixed(1) + " MB"; }
function render(){
  const u = ui(), main = $("#main");
  if (!state){ main.innerHTML = `<div class="page"><div class="note">…</div></div>`; return; }
  if (view === "snapshots") return renderSnapshots(main);
  if (view === "check") return renderCheck(main);
  const chips = state.candidates.map(c =>
    `<button class="chip mono" data-cand="${esc(c)}">${esc(c)}</button>`).join("");
  main.innerHTML = `<div class="page">
    <h1>${esc(u.nav_protect)}</h1>${bannerHTML()}
    <div class="lede">${esc(u.sub)}</div>
    <div class="card">
      <div class="rmeta">${esc(u.detected)} · ${esc(u.current_dir)}:
        <span class="mono">${esc(state.cwd)}</span></div>
      <div class="field"><label>${esc(u.path_label)}</label>
        <input id="path" class="mono" placeholder="${esc(u.path_ph)}"
          value="${esc(pathVal)}"></div>
      ${chips ? `<div class="rmeta" style="margin-top:12px">${esc(u.common_dirs)}</div>
        <div class="chips">${chips}</div>` : ""}
      <div class="field"><label>${esc(u.label_label)}</label>
        <input id="label" placeholder="${esc(u.label_ph)}" value="${esc(labelVal)}"></div>
      <button class="get big" id="snap" ${busy?"disabled":""}>
        ${esc(busy ? u.working : u.snap_now)}</button>
    </div>
    <section><div class="sec-head"><h2>${esc(u.nav_snapshots)}
      (${state.snapshots.length})</h2></div>
    ${state.snapshots.length ? state.snapshots.slice(0,5).map(snapRow).join("")
      : `<div class="note">${esc(u.snapshots_empty)}</div>`}
    </section></div>`;
  bindBanner(); bindSnapRows(main);
  $("#path").oninput = e => pathVal = e.target.value;
  $("#label").oninput = e => labelVal = e.target.value;
  main.querySelectorAll("[data-cand]").forEach(b=>b.onclick=()=>{
    pathVal = b.dataset.cand; render(); });
  $("#snap").onclick = async ()=>{
    if (!pathVal.trim()){ toast(u.need_path); return; }
    busy = true; errMsg = ""; render();
    try{ const r = await api("/api/snapshot",
        {path: pathVal.trim(), label: labelVal.trim(), lang});
      toast(u.snap_done + " · " + r.file_count + " " + u.files);
      view = "snapshots"; await load();
    }catch(e){ busy = false; fail(e); }
    busy = false; renderSide(); render();
  };
}
function snapRow(s){
  const u = ui();
  return `<div class="row"><div class="rmid">
    <div class="rname mono">${esc(s.id)}${s.label ? " · " + esc(s.label) : ""}</div>
    <div class="rtag mono">${esc(s.target)}</div>
    <div class="rmeta">${esc(s.created_at.replace("T"," ").slice(0,19))} ·
      ${s.file_count} ${esc(u.files)} · ${fmtSize(s.total_size)}` +
      (s.skipped_count ? ` · ${esc(u.skipped)} ${s.skipped_count}` : "") + `</div></div>
    <div class="ractions">
      <button class="ghost" data-diff="${esc(s.id)}">${esc(u.diff_btn)}</button>
      <button class="ghost" data-restore="${esc(s.id)}">${esc(u.restore_btn)}</button>
      <button class="ghost danger" data-delete="${esc(s.id)}">${esc(u.delete_btn)}</button>
    </div></div>`;
}
function renderSnapshots(main){
  const u = ui();
  let diffHTML = "";
  if (diffResult){
    const d = diffResult;
    const lines = []
      .concat(d.added.map(f=>`<div class="add">+ ${esc(u.added)}: ${esc(f)}</div>`))
      .concat(d.deleted.map(f=>`<div class="del">− ${esc(u.deleted)}: ${esc(f)}</div>`))
      .concat(d.modified.map(f=>`<div class="mod">~ ${esc(u.modified)}: ${esc(f)}</div>`));
    diffHTML = `<div class="card"><h2>${esc(u.diff_title)}</h2>
      <div class="rmeta mono">${esc(d.snapshot_id)} · ${esc(d.target)}</div>
      <div class="diffbox">${d.clean ? esc(u.clean) : lines.join("")}
      <div>${esc(u.unchanged)}: ${d.unchanged}</div></div></div>`;
  }
  main.innerHTML = `<div class="page">
    <h1>${esc(u.nav_snapshots)}</h1>${bannerHTML()}
    <div class="lede">${esc(u.store_label)}: <span class="mono">${esc(state.store)}</span></div>
    ${diffHTML}
    <section>${state.snapshots.length ? state.snapshots.map(snapRow).join("")
      : `<div class="note">${esc(u.snapshots_empty)}</div>`}</section></div>`;
  bindBanner(); bindSnapRows(main);
}
function bindSnapRows(scope){
  const u = ui();
  scope.querySelectorAll("[data-diff]").forEach(b=>b.onclick=async ()=>{
    errMsg = "";
    try{ diffResult = await api("/api/diff", {id: b.dataset.diff});
      view = "snapshots"; renderSide(); render();
    }catch(e){ fail(e); } });
  scope.querySelectorAll("[data-restore]").forEach(b=>b.onclick=()=>{
    const s = state.snapshots.find(x=>x.id===b.dataset.restore);
    confirmModal(u.confirm_restore_title,
      (s ? s.target + "\n" : "") + u.confirm_restore_body, async ()=>{
        try{ const r = await api("/api/restore", {id: b.dataset.restore});
          toast(u.restored + (r.backup_id ?
            " · " + u.auto_backup + " " + r.backup_id : ""));
          diffResult = null; await load();
        }catch(e){ fail(e); } }); });
  scope.querySelectorAll("[data-delete]").forEach(b=>b.onclick=()=>{
    confirmModal(u.confirm_delete_title, u.confirm_delete_body, async ()=>{
      try{ await api("/api/delete", {id: b.dataset.delete});
        toast(u.deleted_done); diffResult = null; await load();
      }catch(e){ fail(e); } }); });
}
function renderCheck(main){
  const u = ui();
  let resultHTML = "";
  if (checkResult){
    const r = checkResult;
    resultHTML = `<div class="card">
      <span class="lvl lvl-${esc(r.level)}">${esc(u.risk)}:
        ${esc(u["level_"+r.level] || r.level)}</span>
      <div class="rmeta mono" style="margin-top:12px">${esc(r.command)}</div>
      ${r.findings.length ? r.findings.map(f=>`<div class="finding">
        <b><span class="lvl lvl-${esc(f.severity)}">${esc(u["level_"+f.severity] || f.severity)}</span>
        ${esc(f.rule_id)} ${esc(f.title)}</b>
        <p>${esc(u.why)}: ${esc(f.why)}</p>
        <p>${esc(u.suggestion)}: ${esc(f.suggestion)}</p></div>`).join("")
        : `<div class="note">${esc(u.no_findings)}</div>`}
      <div class="rmeta" style="margin-top:12px">${esc(u.check_note)}</div></div>`;
  }
  main.innerHTML = `<div class="page">
    <h1>${esc(u.check_title)}</h1>${bannerHTML()}
    <div class="lede">${esc(u.check_sub)}</div>
    <div class="card">
      <div class="field" style="margin-top:0"><label>${esc(u.nav_check)}</label>
        <input id="cmd" class="mono" placeholder="${esc(u.cmd_ph)}"
          value="${esc(cmdVal)}"></div>
      <div class="rmeta" style="margin-top:12px">${esc(u.try_examples)}</div>
      <div class="chips">${EXAMPLES.map(c=>
        `<button class="chip mono" data-ex="${esc(c)}">${esc(c)}</button>`).join("")}</div>
      <button class="get big" id="checkbtn">${esc(u.check_btn)}</button>
    </div>${resultHTML}</div>`;
  bindBanner();
  $("#cmd").oninput = e => cmdVal = e.target.value;
  $("#cmd").onkeydown = e => { if (e.key === "Enter") doCheck(); };
  main.querySelectorAll("[data-ex]").forEach(b=>b.onclick=()=>{
    cmdVal = b.dataset.ex; doCheck(); });
  $("#checkbtn").onclick = doCheck;
}
async function doCheck(){
  const u = ui();
  if (!cmdVal.trim()){ toast(u.need_cmd); return; }
  errMsg = "";
  try{ checkResult = await api("/api/check",
      {command: cmdVal.trim(), lang}); render();
  }catch(e){ fail(e); }
}
let modalOk = null;
function confirmModal(title, body, onOk){
  $("#mtitle").textContent=title; $("#mbody").textContent=body;
  $("#mcancel").textContent=ui().cancel; $("#mok").textContent=ui().confirm;
  modalOk=onOk; $("#modal").classList.add("show");
}
$("#mcancel").onclick=()=>$("#modal").classList.remove("show");
$("#mok").onclick=async()=>{ $("#modal").classList.remove("show");
  if (modalOk) await modalOk(); };
setInterval(()=>fetch("/__ping").catch(()=>{}), 5000);
load().catch(e=>{ $("#main").innerHTML =
  `<div class="page"><div class="err show">${esc(String(e))}</div></div>`; });
</script>
</body>
</html>
"""
