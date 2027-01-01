# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-0d186ee9-642dc228
"""Internationalisation for agent-undo.

Ten languages: Simplified Chinese, English, Japanese, Korean, Spanish,
French, German, Portuguese, Russian and Arabic.

UI strings, risk levels, rule titles and suggestions are fully localised.
The longer "why" explanations ship in English (and Chinese for zh-CN)
to keep them precise, mirroring agent-guard.
"""
from __future__ import annotations

import os

LANGS = ("zh-CN", "en", "ja", "ko", "es", "fr", "de", "pt", "ru", "ar")

_ALIASES = {
    "zh": "zh-CN", "zh-cn": "zh-CN", "cn": "zh-CN", "chinese": "zh-CN",
    "en": "en", "en-us": "en", "en-gb": "en", "english": "en",
    "ja": "ja", "jp": "ja", "japanese": "ja",
    "ko": "ko", "kr": "ko", "korean": "ko",
    "es": "es", "spanish": "es",
    "fr": "fr", "french": "fr",
    "de": "de", "german": "de",
    "pt": "pt", "pt-br": "pt", "portuguese": "pt",
    "ru": "ru", "russian": "ru",
    "ar": "ar", "arabic": "ar",
}


def normalize_lang(value: str | None) -> str:
    """Map a user/environment language tag to a supported language."""
    if not value:
        return "en"
    tag = value.strip().lower().replace("_", "-").split(".")[0].split("@")[0]
    if tag in _ALIASES:
        return _ALIASES[tag]
    return _ALIASES.get(tag.split("-")[0], "en")


#: App display name per language, in LANGS order (brand name shown in
#: the window title / sidebar; switches with the UI language).
APP_NAMES = (
    '智能体保险丝',
    'Agent Safety Fuse',
    'エージェント安全ヒューズ',
    '에이전트 안전 퓨즈',
    'Fusible de seguridad del agente',
    'Fusible de sécurité agent',
    'Agent-Sicherung',
    'Fusível de segurança do agente',
    'Предохранитель агента',
    'صمام أمان الوكيل',
)


def app_name(lang: str | None = None) -> str:
    """Display name of the app in *lang* (unknown -> fallback language)."""
    return APP_NAMES[LANGS.index(normalize_lang(lang))]


def detect_lang(env: dict | None = None) -> str:
    """Detect language from AGENT_UNDO_LANG / LANG / LC_ALL / LANGUAGE."""
    environ = os.environ if env is None else env
    for var in ("AGENT_UNDO_LANG", "LC_ALL", "LANG", "LANGUAGE"):
        if environ.get(var):
            return normalize_lang(environ[var].split(":")[0])
    return "en"


# Each tuple is in LANGS order: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar.
_UI: dict[str, tuple[str, ...]] = {
    "title": (
        "agent-undo 保险丝", "agent-undo safety fuse",
        "agent-undo 安全フューズ", "agent-undo 안전 퓨즈",
        "agent-undo: fusible de seguridad",
        "agent-undo : fusible de sécurité",
        "agent-undo Sicherheitssicherung",
        "agent-undo: fusível de segurança",
        "agent-undo: предохранитель безопасности",
        "agent-undo: صمّام أمان",
    ),
    "snapshot_created": (
        "已创建快照 {id}：{target}", "Snapshot created {id}: {target}",
        "スナップショット作成 {id}：{target}",
        "스냅샷 생성 {id}: {target}",
        "Instantánea creada {id}: {target}",
        "Instantané créé {id} : {target}",
        "Snapshot erstellt {id}: {target}",
        "Snapshot criado {id}: {target}",
        "Снимок создан {id}: {target}",
        "تم إنشاء لقطة {id}: {target}",
    ),
    "files_copied": (
        "{files} 个文件，{size} 字节，跳过 {skipped} 个，增量复用 {reused} 个",
        "{files} file(s), {size} bytes, {skipped} skipped, {reused} reused (incremental)",
        "{files} ファイル、{size} バイト、{skipped} 件スキップ、{reused} 件再利用",
        "파일 {files}개, {size}바이트, {skipped}개 건너뜀, {reused}개 재사용",
        "{files} archivo(s), {size} bytes, {skipped} omitidos, {reused} reutilizados",
        "{files} fichier(s), {size} octets, {skipped} ignorés, {reused} réutilisés",
        "{files} Datei(en), {size} Bytes, {skipped} übersprungen, {reused} wiederverwendet",
        "{files} arquivo(s), {size} bytes, {skipped} ignorados, {reused} reutilizados",
        "Файлов: {files}, байт: {size}, пропущено: {skipped}, переиспользовано: {reused}",
        "{files} ملف، {size} بايت، تم تخطي {skipped}، أُعيد استخدام {reused}",
    ),
    "list_title": (
        "快照列表", "Snapshots", "スナップショット一覧", "스냅샷 목록",
        "Instantáneas", "Instantanés", "Snapshots", "Snapshots",
        "Снимки", "اللقطات",
    ),
    "no_snapshots": (
        "还没有快照。先运行：agent-undo snapshot <路径>",
        "No snapshots yet. Run: agent-undo snapshot <path>",
        "まだありません。まず: agent-undo snapshot <パス>",
        "아직 없습니다. 먼저: agent-undo snapshot <경로>",
        "Aún no hay. Ejecuta: agent-undo snapshot <ruta>",
        "Aucun pour l'instant. Lancez : agent-undo snapshot <chemin>",
        "Noch keine. Zuerst: agent-undo snapshot <Pfad>",
        "Ainda não há. Execute: agent-undo snapshot <caminho>",
        "Пока нет. Сначала: agent-undo snapshot <путь>",
        "لا توجد بعد. شغّل: agent-undo snapshot <مسار>",
    ),
    "diff_title": (
        "与快照 {id} 的差异（当前 vs 快照）",
        "Diff vs snapshot {id} (current vs snapshot)",
        "スナップショット {id} との差分（現在 vs スナップショット）",
        "스냅샷 {id}와의 차이 (현재 vs 스냅샷)",
        "Diferencias vs instantánea {id} (actual vs instantánea)",
        "Diff vs instantané {id} (actuel vs instantané)",
        "Diff zu Snapshot {id} (aktuell vs Snapshot)",
        "Diferenças vs snapshot {id} (atual vs snapshot)",
        "Отличия от снимка {id} (текущее vs снимок)",
        "الفرق عن اللقطة {id} (الحالي مقابل اللقطة)",
    ),
    "added": ("新增", "added", "追加", "추가됨", "añadidos", "ajoutés",
              "hinzugefügt", "adicionados", "добавлено", "مُضاف"),
    "deleted": ("已删除", "deleted", "削除済み", "삭제됨", "eliminados",
                "supprimés", "gelöscht", "excluídos", "удалено", "محذوف"),
    "modified": ("已修改", "modified", "変更済み", "수정됨", "modificados",
                 "modifiés", "geändert", "modificados", "изменено", "مُعدَّل"),
    "unchanged": ("未变化 {count} 个", "{count} unchanged",
                  "未変更 {count} 件", "변경 없음 {count}개",
                  "{count} sin cambios", "{count} inchangés",
                  "{count} unverändert", "{count} inalterados",
                  "без изменений: {count}", "دون تغيير {count}"),
    "no_diff": (
        "没有差异，当前状态与快照一致。",
        "No differences — current state matches the snapshot.",
        "差分はありません。現在はスナップショットと一致します。",
        "차이가 없습니다. 현재 상태가 스냅샷과 같습니다.",
        "Sin diferencias: el estado actual coincide con la instantánea.",
        "Aucune différence : l'état actuel correspond à l'instantané.",
        "Keine Unterschiede — aktueller Stand entspricht dem Snapshot.",
        "Sem diferenças — o estado atual coincide com o snapshot.",
        "Отличий нет — текущее состояние совпадает со снимком.",
        "لا فروق — الحالة الحالية تطابق اللقطة.",
    ),
    "restore_done": (
        "已恢复到快照 {id}：还原 {restored} 个文件，移除新增 {removed} 个",
        "Restored to snapshot {id}: {restored} file(s) restored, {removed} added file(s) removed",
        "スナップショット {id} に復元：{restored} 件復元、追加 {removed} 件削除",
        "스냅샷 {id}(으)로 복원: {restored}개 복원, 추가 {removed}개 제거",
        "Restaurado a {id}: {restored} restaurados, {removed} añadidos eliminados",
        "Restauré à {id} : {restored} restaurés, {removed} ajoutés supprimés",
        "Auf Snapshot {id} zurückgesetzt: {restored} wiederhergestellt, {removed} neue entfernt",
        "Restaurado para {id}: {restored} restaurados, {removed} adicionados removidos",
        "Восстановлено к снимку {id}: восстановлено {restored}, удалено новых {removed}",
        "تمت الاستعادة إلى {id}: استُعيد {restored} ملف وأُزيل {removed} مُضاف",
    ),
    "backup_created": (
        "恢复前已自动快照当前状态：{id}（误恢复也能再撤销）",
        "Current state auto-snapshotted before restore: {id} (so a wrong restore can itself be undone)",
        "復元前に現在を自動保存：{id}（誤復元も取り消せます）",
        "복원 전 현재 상태를 자동 저장: {id} (잘못된 복원도 되돌릴 수 있음)",
        "Estado actual guardado antes de restaurar: {id}",
        "État actuel sauvegardé avant restauration : {id}",
        "Aktueller Stand vor Restore gesichert: {id}",
        "Estado atual salvo antes da restauração: {id}",
        "Текущее состояние сохранено перед восстановлением: {id}",
        "حُفظت الحالة الحالية قبل الاستعادة: {id}",
    ),
    "confirm_restore": (
        "将把 {target} 恢复到快照 {id}，继续？[y/N] ",
        "Restore {target} to snapshot {id}? [y/N] ",
        "{target} をスナップショット {id} に復元しますか？[y/N] ",
        "{target}을(를) 스냅샷 {id}(으)로 복원할까요? [y/N] ",
        "¿Restaurar {target} a la instantánea {id}? [y/N] ",
        "Restaurer {target} à l'instantané {id} ? [y/N] ",
        "{target} auf Snapshot {id} zurücksetzen? [y/N] ",
        "Restaurar {target} para o snapshot {id}? [y/N] ",
        "Восстановить {target} к снимку {id}? [y/N] ",
        "استعادة {target} إلى اللقطة {id}؟ [y/N] ",
    ),
    "needs_yes": (
        "非交互环境下恢复/删除需要加 --yes（先用 diff 看清差异）。",
        "Restore/delete in a non-interactive shell needs --yes (run diff first).",
        "非対話環境では --yes が必要です（先に diff を確認）。",
        "비대화형 환경에서는 --yes가 필요합니다 (먼저 diff 확인).",
        "En modo no interactivo se requiere --yes (revisa diff primero).",
        "En mode non interactif, --yes est requis (voir diff d'abord).",
        "Nicht-interaktiv ist --yes nötig (zuerst diff ansehen).",
        "Em modo não interativo é preciso --yes (veja diff antes).",
        "В неинтерактивном режиме нужен --yes (сначала diff).",
        "في الوضع غير التفاعلي يلزم --yes (راجع diff أولًا).",
    ),
    "aborted": ("已取消。", "Aborted.", "中止しました。", "취소했습니다.",
                "Cancelado.", "Annulé.", "Abgebrochen.", "Cancelado.",
                "Отменено.", "أُلغي."),
    "snapshot_deleted": (
        "已删除快照 {id}", "Deleted snapshot {id}",
        "スナップショット {id} を削除", "스냅샷 {id} 삭제",
        "Instantánea {id} eliminada", "Instantané {id} supprimé",
        "Snapshot {id} gelöscht", "Snapshot {id} excluído",
        "Снимок {id} удалён", "حُذفت اللقطة {id}",
    ),
    "pruned": (
        "已清理 {count} 个旧快照（保留最近 {keep} 个）",
        "Pruned {count} old snapshot(s), keeping the newest {keep}",
        "古いスナップショット {count} 件を削除（最新 {keep} 件を保持）",
        "오래된 스냅샷 {count}개 정리 (최신 {keep}개 유지)",
        "Eliminadas {count} instantáneas antiguas, se conservan {keep}",
        "{count} anciens instantanés supprimés, {keep} conservés",
        "{count} alte Snapshots entfernt, neueste {keep} behalten",
        "{count} snapshots antigos removidos, mantidos {keep}",
        "Удалено старых снимков: {count}, оставлено новейших: {keep}",
        "حُذفت {count} لقطة قديمة، وبقي أحدث {keep}",
    ),
    "check_title": (
        "危险命令检查（只做文本判断，绝不执行）",
        "Dangerous-command check (text analysis only — never executed)",
        "危険コマンドチェック（テキスト判定のみ、決して実行しません）",
        "위험 명령 검사 (텍스트 분석만, 절대 실행 안 함)",
        "Revisión de comando peligroso (solo texto, nunca se ejecuta)",
        "Contrôle de commande dangereuse (texte seul, jamais exécutée)",
        "Prüfung gefährlicher Befehle (nur Text, wird nie ausgeführt)",
        "Verificação de comando perigoso (só texto, nunca executado)",
        "Проверка опасной команды (только текст, никогда не выполняется)",
        "فحص أمر خطر (تحليل نصي فقط، لا يُنفَّذ أبدًا)",
    ),
    "command": ("命令", "Command", "コマンド", "명령", "Comando",
                "Commande", "Befehl", "Comando", "Команда", "الأمر"),
    "risk": ("风险等级", "Risk level", "リスクレベル", "위험 수준",
             "Nivel de riesgo", "Niveau de risque", "Risikostufe",
             "Nível de risco", "Уровень риска", "مستوى الخطر"),
    "findings": ("命中规则", "Findings", "検出事項", "탐지 항목",
                 "Hallazgos", "Constats", "Befunde", "Achados",
                 "Находки", "النتائج"),
    "no_findings": (
        "未发现危险模式。这不等于绝对安全，执行前仍请看清路径。",
        "No dangerous pattern found. That is not a guarantee — still check the paths before running.",
        "危険パターンはありません。保証ではないのでパスを確認してください。",
        "위험 패턴이 없습니다. 보장은 아니니 경로를 확인하세요.",
        "Sin patrones peligrosos. No es garantía: revisa las rutas.",
        "Aucun motif dangereux. Pas une garantie : vérifiez les chemins.",
        "Keine gefährlichen Muster. Keine Garantie — Pfade prüfen.",
        "Nenhum padrão perigoso. Não é garantia — confira os caminhos.",
        "Опасных шаблонов нет. Это не гарантия — проверьте пути.",
        "لا أنماط خطرة. ليست ضمانًا — تحقق من المسارات.",
    ),
    "why": ("为什么危险", "Why", "理由", "이유", "Por qué", "Pourquoi",
            "Warum", "Por quê", "Почему", "السبب"),
    "suggestion": ("建议", "Suggestion", "提案", "제안", "Sugerencia",
                   "Suggestion", "Empfehlung", "Sugestão",
                   "Рекомендация", "اقتراح"),
    "safe": ("安全", "SAFE", "安全", "안전", "SEGURO", "SÛR",
             "SICHER", "SEGURO", "БЕЗОПАСНО", "آمن"),
    "low": ("低", "LOW", "低", "낮음", "BAJO", "FAIBLE", "NIEDRIG",
            "BAIXO", "НИЗКИЙ", "منخفض"),
    "medium": ("中", "MEDIUM", "中", "중간", "MEDIO", "MOYEN", "MITTEL",
               "MÉDIO", "СРЕДНИЙ", "متوسط"),
    "high": ("高", "HIGH", "高", "높음", "ALTO", "ÉLEVÉ", "HOCH",
             "ALTO", "ВЫСОКИЙ", "عالٍ"),
    "critical": ("严重", "CRITICAL", "重大", "심각", "CRÍTICO", "CRITIQUE",
                 "KRITISCH", "CRÍTICO", "КРИТИЧНО", "حرج"),
    "rules_title": (
        "危险命令规则", "Dangerous-command rules", "危険コマンドルール",
        "위험 명령 규칙", "Reglas de comandos peligrosos",
        "Règles de commandes dangereuses",
        "Regeln für gefährliche Befehle",
        "Regras de comandos perigosos",
        "Правила опасных команд", "قواعد الأوامر الخطرة",
    ),
}

# Suggestions, keyed by action; fully localised.
SUGGESTIONS: dict[str, tuple[str, ...]] = {
    "snapshot_first": (
        "先快照再干活：agent-undo snapshot <目录>，出事一键恢复",
        "Snapshot first: agent-undo snapshot <dir>, then restore in one step if it goes wrong",
        "まずスナップショット: agent-undo snapshot <dir>",
        "먼저 스냅샷: agent-undo snapshot <dir>",
        "Primero instantánea: agent-undo snapshot <dir>",
        "D'abord un instantané : agent-undo snapshot <dir>",
        "Zuerst Snapshot: agent-undo snapshot <dir>",
        "Primeiro snapshot: agent-undo snapshot <dir>",
        "Сначала снимок: agent-undo snapshot <dir>",
        "لقطة أولًا: agent-undo snapshot <dir>",
    ),
    "use_trash": (
        "改用回收站/垃圾桶移动，而不是直接删除（如 trash / gio trash / 移到临时目录）",
        "Move to trash instead of deleting outright (trash / gio trash / a temp folder)",
        "直接削除せずゴミ箱へ移動してください",
        "바로 삭제하지 말고 휴지통으로 이동하세요",
        "Mueve a la papelera en vez de borrar directamente",
        "Déplacez vers la corbeille au lieu de supprimer",
        "In den Papierkorb verschieben statt direkt zu löschen",
        "Mova para a lixeira em vez de excluir direto",
        "Переместите в корзину вместо прямого удаления",
        "انقل إلى سلة المهملات بدل الحذف المباشر",
    ),
    "add_confirmation": (
        "去掉自动确认（如 -y/-f/--force），先人工看清目标再执行",
        "Drop auto-confirm flags (-y/-f/--force) and eyeball the target first",
        "自動確認（-y/-f/--force）を外し、対象を確認してから実行",
        "자동 확인(-y/-f/--force)을 빼고 대상을 확인 후 실행",
        "Quita la confirmación automática (-y/-f/--force) y revisa el objetivo",
        "Retirez l'auto-confirmation (-y/-f/--force) et vérifiez la cible",
        "Auto-Bestätigung (-y/-f/--force) entfernen und Ziel prüfen",
        "Remova a confirmação automática (-y/-f/--force) e confira o alvo",
        "Уберите авто-подтверждение (-y/-f/--force) и проверьте цель",
        "أزل التأكيد التلقائي (-y/-f/--force) وتحقق من الهدف",
    ),
    "dry_run": (
        "先 dry-run 预览会动哪些文件（如加 -n / --dry-run），确认无误再真跑",
        "Dry-run first (-n / --dry-run) to preview what will be touched",
        "まず dry-run（-n / --dry-run）で対象をプレビュー",
        "먼저 dry-run(-n / --dry-run)으로 대상을 미리 확인",
        "Primero dry-run (-n / --dry-run) para ver qué se tocará",
        "D'abord un dry-run (-n / --dry-run) pour prévisualiser",
        "Zuerst Dry-Run (-n / --dry-run) zur Vorschau",
        "Primeiro dry-run (-n / --dry-run) para pré-visualizar",
        "Сначала dry-run (-n / --dry-run), чтобы увидеть затронутое",
        "تشغيل تجريبي أولًا (-n / --dry-run) للمعاينة",
    ),
    "narrow_path": (
        "把范围收窄到具体项目目录，绝不对 /、~、. 或整盘操作",
        "Narrow the scope to one project folder — never /, ~, . or a whole drive",
        "範囲をプロジェクトフォルダに絞り、/ や ~ や . 全体には使わない",
        "범위를 프로젝트 폴더로 좁히고 /, ~, . 전체에는 쓰지 마세요",
        "Limita el alcance a una carpeta; nunca /, ~, . o todo el disco",
        "Limitez à un dossier de projet — jamais /, ~, . ou tout le disque",
        "Auf einen Projektordner eingrenzen — nie /, ~, . oder ganze Platte",
        "Restrinja a uma pasta do projeto — nunca /, ~, . ou o disco todo",
        "Сузьте область до папки проекта — никогда /, ~, . или весь диск",
        "ضيّق النطاق إلى مجلد مشروع واحد — لا / ولا ~ ولا . ولا قرص كامل",
    ),
    "backup_first": (
        "先备份/导出（数据库先 dump，配置先复制一份），再做破坏性操作",
        "Back up / export first (dump the database, copy the config), then destroy",
        "先にバックアップ/エクスポート（DBはdump）してから実行",
        "먼저 백업/내보내기(DB는 dump) 후 실행하세요",
        "Respalda/exporta primero (dump de la base) y luego destruye",
        "Sauvegardez/exportez d'abord (dump de la base), puis détruisez",
        "Zuerst sichern/exportieren (DB-Dump), dann zerstören",
        "Faça backup/exporte primeiro (dump do banco), depois destrua",
        "Сначала резервная копия/экспорт (дамп БД), потом разрушение",
        "انسخ احتياطيًا/صدّر أولًا (تفريغ قاعدة البيانات) ثم دمّر",
    ),
    "download_then_read": (
        "先下载到文件、通读内容，再决定是否运行；不要管道直达 shell",
        "Download to a file and read it first; never pipe straight into a shell",
        "ファイルにダウンロードして読んでから実行。shellへ直接パイプしない",
        "파일로 내려받아 읽은 뒤 실행하세요. 셸로 바로 파이프 금지",
        "Descarga a un archivo y léelo; nunca directo a la shell",
        "Téléchargez dans un fichier et lisez-le ; jamais direct dans le shell",
        "In Datei herunterladen und lesen; nie direkt in die Shell pipen",
        "Baixe para um arquivo e leia; nunca direto para o shell",
        "Скачайте в файл и прочитайте; никогда напрямую в оболочку",
        "نزّل إلى ملف واقرأه أولًا؛ لا تمرّر مباشرة إلى الصدفة",
    ),
    "append_not_overwrite": (
        "改用追加 >> 或先复制原文件，避免 > 直接覆盖清空",
        "Use append >> or copy the original first, instead of > truncating it",
        "追記 >> を使うか元ファイルをコピーし、> の上書きを避ける",
        "추가 >>를 쓰거나 원본을 복사해 > 덮어쓰기를 피하세요",
        "Usa añadir >> o copia el original, en vez de > que trunca",
        "Utilisez l'ajout >> ou copiez l'original, plutôt que > qui tronque",
        "Anhängen >> nutzen oder Original kopieren, statt > zu kürzen",
        "Use acrescentar >> ou copie o original, em vez de > que trunca",
        "Используйте добавление >> или скопируйте оригинал вместо >",
        "استخدم الإلحاق >> أو انسخ الأصل بدل > الذي يقتطع",
    ),
    "least_privilege": (
        "用最小权限：只给需要的目录/用户加权限，不要 777 全开",
        "Least privilege: grant only the needed folder/user, never blanket 777",
        "最小権限で：必要なフォルダ/ユーザーだけに。777全開は禁止",
        "최소 권한: 필요한 폴더/사용자만. 777 전체 개방 금지",
        "Mínimo privilegio: solo la carpeta/usuario necesario, nada de 777",
        "Moindre privilège : dossier/utilisateur nécessaire seulement, pas de 777",
        "Minimalrechte: nur nötiger Ordner/Nutzer, kein pauschales 777",
        "Privilégio mínimo: só pasta/usuário necessário, nada de 777",
        "Минимальные права: только нужная папка/пользователь, не 777 всем",
        "أقل صلاحيات: المجلد/المستخدم اللازم فقط، لا 777 للجميع",
    ),
    "do_not_run": (
        "不要运行。先弄清它到底要动什么，必要时在沙箱/虚拟机里试",
        "Do not run it. Find out exactly what it touches; try a sandbox/VM if needed",
        "実行しないでください。何に触れるか確認し、必要ならサンドボックスで",
        "실행하지 마세요. 무엇을 건드리는지 확인하고 필요하면 샌드박스에서",
        "No lo ejecutes. Averigua qué toca; usa sandbox/VM si hace falta",
        "Ne l'exécutez pas. Comprenez ce qu'il touche ; sandbox/VM si besoin",
        "Nicht ausführen. Erst klären, was es anfasst; ggf. Sandbox/VM",
        "Não execute. Descubra o que ele toca; use sandbox/VM se preciso",
        "Не запускайте. Выясните, чего касается; при нужде — песочница/ВМ",
        "لا تشغّله. اعرف ما يمسّه بالضبط، وجرّب صندوق رمل/آلة افتراضية عند الحاجة",
    ),
}


def _pick(table: dict[str, tuple[str, ...]], key: str, lang: str) -> str:
    values = table.get(key)
    if not values:
        return key
    idx = LANGS.index(normalize_lang(lang))
    # Fall back to English if a tuple is ever short.
    return values[idx] if idx < len(values) else values[1]


def t(key: str, lang: str = "en", **fmt: object) -> str:
    text = _pick(_UI, key, lang)
    return text.format(**fmt) if fmt else text


def suggestion_text(key: str, lang: str = "en") -> str:
    return _pick(SUGGESTIONS, key, lang)


def level_text(level: str, lang: str = "en") -> str:
    return t(level, lang) if level in _UI else level.upper()
