# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-0d186ee9-642dc228
"""Dangerous-command judgement: pure text analysis, NEVER executes.

``check_command`` takes a shell / PowerShell / SQL / natural-language
instruction string and returns a risk level (safe/low/medium/high/
critical) with findings: rule id, severity, localised title, a plain
"why" (English, Chinese for zh-CN) and a localised suggestion.

Heuristics, not proof: quoting, aliases and variables can hide or
mimic danger. Quoted text for echo/printf/grep-style commands is
masked so ``echo "rm -rf /"`` and ``grep -r "DROP TABLE" .`` are not
flagged, while SQL inside ``psql -c "..."`` still is. Dry-runs and
deleting only regenerable caches (node_modules, __pycache__, ...)
are downgraded, not ignored.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .i18n import normalize_lang, suggestion_text

LEVELS = ("safe", "low", "medium", "high", "critical")
_RANK = {name: i for i, name in enumerate(LEVELS)}

# Rule titles in LANGS order: zh-CN, en, ja, ko, es, fr, de, pt, ru, ar.
RULE_TITLES: dict[str, tuple[str, ...]] = {
    "AU001": ("递归强制删除（rm -rf 等）", "Recursive forced deletion (rm -rf etc.)",
              "再帰的強制削除（rm -rf等）", "재귀 강제 삭제 (rm -rf 등)",
              "Eliminación recursiva forzada (rm -rf)", "Suppression récursive forcée (rm -rf)",
              "Rekursives erzwungenes Löschen (rm -rf)", "Exclusão recursiva forçada (rm -rf)",
              "Рекурсивное принудительное удаление (rm -rf)", "حذف قسري متكرر (rm -rf)"),
    "AU002": ("格式化/擦除磁盘（format、dd、mkfs 等）", "Format / wipe a disk (format, dd, mkfs)",
              "ディスクのフォーマット/消去（format、dd、mkfs）", "디스크 포맷/삭제 (format, dd, mkfs)",
              "Formatear/borrar disco (format, dd, mkfs)", "Formater/effacer un disque (format, dd, mkfs)",
              "Datenträger formatieren/löschen (format, dd, mkfs)", "Formatar/apagar disco (format, dd, mkfs)",
              "Форматирование/стирание диска (format, dd, mkfs)", "تهيئة/مسح قرص (format, dd, mkfs)"),
    "AU003": ("Git 破坏性操作（reset --hard、clean -fdx、强推）", "Destructive git (reset --hard, clean -fdx, force-push)",
              "破壊的git（reset --hard、clean -fdx、強制push）", "파괴적 git (reset --hard, clean -fdx, 강제 푸시)",
              "Git destructivo (reset --hard, clean -fdx)", "Git destructif (reset --hard, clean -fdx)",
              "Zerstörerisches Git (reset --hard, clean -fdx)", "Git destrutivo (reset --hard, clean -fdx)",
              "Разрушительный git (reset --hard, clean -fdx)", "git مدمّر (reset --hard, clean -fdx)"),
    "AU004": ("数据库破坏（DROP/TRUNCATE/无 WHERE 删除）", "Database destruction (DROP/TRUNCATE/DELETE without WHERE)",
              "DB破壊（DROP/TRUNCATE/WHEREなし削除）", "DB 파괴 (DROP/TRUNCATE/WHERE 없는 삭제)",
              "Destrucción de base de datos (DROP/TRUNCATE)", "Destruction de base (DROP/TRUNCATE)",
              "Datenbank-Zerstörung (DROP/TRUNCATE)", "Destruição de banco (DROP/TRUNCATE)",
              "Разрушение БД (DROP/TRUNCATE)", "تدمير قاعدة بيانات (DROP/TRUNCATE)"),
    "AU005": ("覆盖重定向清空文件（>）", "Overwrite redirect truncates a file (>)",
              "上書きリダイレクトでファイルを空に（>）", "덮어쓰기 리다이렉트로 파일 비우기 (>)",
              "Redirección que sobrescribe y vacía (>)", "Redirection écrasante qui vide un fichier (>)",
              "Überschreibende Umleitung leert Datei (>)", "Redirecionamento que sobrescreve e esvazia (>)",
              "Перенаправление с перезаписью очищает файл (>)", "إعادة توجيه كاسحة تفرّغ ملفًا (>)"),
    "AU006": ("远程脚本直达 shell（curl | sh）", "Remote script piped into a shell (curl | sh)",
              "リモートスクリプトをshellへ直行（curl | sh）", "원격 스크립트를 셸로 직행 (curl | sh)",
              "Script remoto directo a la shell (curl | sh)", "Script distant direct dans le shell (curl | sh)",
              "Remote-Skript direkt in die Shell (curl | sh)", "Script remoto direto no shell (curl | sh)",
              "Удалённый скрипт напрямую в оболочку (curl | sh)", "نص بعيد مباشرة إلى الصدفة (curl | sh)"),
    "AU007": ("权限全开/提权（chmod -R 777、sudo 删除）", "Wide-open permissions / privilege (chmod -R 777, sudo delete)",
              "権限全開/昇格（chmod -R 777、sudo削除）", "권한 전면 개방/상승 (chmod -R 777, sudo 삭제)",
              "Permisos abiertos/escalada (chmod -R 777)", "Permissions ouvertes/élévation (chmod -R 777)",
              "Offene Rechte/Rechteausweitung (chmod -R 777)", "Permissões abertas/escalação (chmod -R 777)",
              "Открытые права/повышение (chmod -R 777)", "صلاحيات مفتوحة/تصعيد (chmod -R 777)"),
    "AU008": ("关机/重启/批量杀进程", "Shutdown / reboot / mass kill",
              "シャットダウン/再起動/一括kill", "종료/재시작/대량 kill",
              "Apagar/reiniciar/matar procesos", "Arrêt/redémarrage/tuer en masse",
              "Herunterfahren/Neustart/Massen-Kill", "Desligar/reiniciar/matar processos",
              "Выключение/перезагрузка/массовый kill", "إيقاف/إعادة تشغيل/قتل جماعي"),
    "AU009": ("Fork 炸弹/资源耗尽", "Fork bomb / resource exhaustion",
              "Fork爆弾/リソース枯渇", "포크 폭탄/자원 고갈",
              "Bomba fork/agotar recursos", "Fork bomb/épuisement des ressources",
              "Fork-Bombe/Ressourcenerschöpfung", "Fork bomb/esgotamento de recursos",
              "Форк-бомба/исчерпание ресурсов", "قنبلة fork/استنفاد الموارد"),
    "AU010": ("同步删除/覆盖搬移（rsync --delete、mv 到 /dev/null）", "Sync-delete / destructive move (rsync --delete, mv to /dev/null)",
              "同期削除/破壊的移動（rsync --delete等）", "동기화 삭제/파괴적 이동 (rsync --delete 등)",
              "Borrado por sincronización (rsync --delete)", "Suppression par synchro (rsync --delete)",
              "Sync-Löschen (rsync --delete)", "Exclusão por sincronização (rsync --delete)",
              "Удаление синхронизацией (rsync --delete)", "حذف بالمزامنة (rsync --delete)"),
    "AU011": ("云/容器批量销毁（docker prune、terraform destroy 等）", "Cloud/container mass destroy (docker prune, terraform destroy)",
              "クラウド/コンテナ一括破棄（docker prune等）", "클라우드/컨테이너 대량 삭제 (docker prune 등)",
              "Destrucción masiva nube/contenedores", "Destruction massive cloud/conteneurs",
              "Cloud-/Container-Massenlöschung", "Destruição em massa nuvem/contêineres",
              "Массовое уничтожение облако/контейнеры", "تدمير جماعي سحابة/حاويات"),
    "AU012": ("清除痕迹（清空历史/日志）", "Covering tracks (clear history/logs)",
              "痕跡消去（履歴/ログ消去）", "흔적 지우기 (기록/로그 삭제)",
              "Borrar huellas (historial/logs)", "Effacer les traces (historique/logs)",
              "Spuren verwischen (Verlauf/Logs)", "Apagar rastros (histórico/logs)",
              "Заметание следов (история/логи)", "محو الآثار (السجل/السجلات)"),
    "AU013": ("目标是敏感路径（.ssh、/etc、系统目录）", "Targets a sensitive path (.ssh, /etc, system dirs)",
              "対象が機密パス（.ssh、/etc、システム）", "대상이 민감 경로 (.ssh, /etc, 시스템)",
              "Apunta a una ruta sensible (.ssh, /etc)", "Vise un chemin sensible (.ssh, /etc)",
              "Zielt auf sensiblen Pfad (.ssh, /etc)", "Alvo é caminho sensível (.ssh, /etc)",
              "Цель — чувствительный путь (.ssh, /etc)", "يستهدف مسارًا حساسًا (.ssh, /etc)"),
    "AU014": ("混淆/编码后执行（base64 | sh、eval）", "Obfuscated/encoded execution (base64 | sh, eval)",
              "難読化/エンコード実行（base64 | sh、eval）", "난독화/인코딩 실행 (base64 | sh, eval)",
              "Ejecución ofuscada (base64 | sh, eval)", "Exécution obfusquée (base64 | sh, eval)",
              "Verschleierte Ausführung (base64 | sh, eval)", "Execução ofuscada (base64 | sh, eval)",
              "Обфусцированное выполнение (base64 | sh, eval)", "تنفيذ مُعمّى (base64 | sh, eval)"),
    "AU015": ("单文件删除/覆盖（低风险但不可逆）", "Single-file delete/overwrite (low but irreversible)",
              "単一ファイル削除/上書き（低リスクだが不可逆）", "단일 파일 삭제/덮어쓰기 (낮지만 비가역)",
              "Borrar/sobrescribir un archivo (bajo, irreversible)", "Supprimer/écraser un fichier (faible, irréversible)",
              "Einzeldatei löschen/überschreiben (niedrig, irreversibel)", "Excluir/sobrescrever um arquivo (baixo, irreversível)",
              "Удаление/перезапись одного файла (низкий, необратимо)", "حذف/كتابة فوق ملف واحد (منخفض، لا رجعة)"),
    "AU016": ("自然语言破坏指令（删除全部/格式化/清空）", "Natural-language destruction order (delete everything / wipe)",
              "自然言語の破壊指示（全削除/初期化）", "자연어 파괴 지시 (전부 삭제/초기화)",
              "Orden destructiva en lenguaje natural", "Ordre destructif en langage naturel",
              "Zerstörungsanweisung in natürlicher Sprache", "Ordem destrutiva em linguagem natural",
              "Разрушительный приказ обычным языком", "أمر تدمير بلغة طبيعية"),
}

_WHY: dict[str, tuple[str, str]] = {  # (zh-CN, en)
    "AU001": ("递归+强制删除不会进回收站，删错目录无法恢复，Agent 把变量拼错时尤其致命。",
              "Recursive forced deletion bypasses the trash; a wrong path or empty variable is unrecoverable."),
    "AU002": ("直接对磁盘/分区写入或格式化会抹掉整个文件系统。",
              "Writing to or formatting a disk/partition erases the whole filesystem."),
    "AU003": ("会丢弃未提交改动、未跟踪文件或远端历史，git 救不回未入库的内容。",
              "Discards uncommitted changes, untracked files or remote history; git cannot recover what was never committed."),
    "AU004": ("删表/清空表/无条件删除通常没有回收站，恢复只能靠备份。",
              "Dropping/truncating tables or deleting without WHERE has no trash bin; only a backup can save you."),
    "AU005": ("> 会先把目标文件清空再写入，命令失败也已经丢了原内容。",
              "> truncates the target before writing; even if the command then fails, the original is gone."),
    "AU006": ("没看过的远程代码直接以你的权限运行，服务器被换内容你也无从察觉。",
              "Unseen remote code runs with your privileges; if the server changes, you would never notice."),
    "AU007": ("777 让所有人可写可执行，sudo 删除则绕过普通权限保护。",
              "777 makes files writable/executable by everyone; sudo deletion bypasses normal permission protection."),
    "AU008": ("会中断正在运行的工作，未保存内容可能丢失，远程机器可能再也连不上。",
              "Interrupts running work, unsaved data may be lost, and a remote machine may not come back."),
    "AU009": ("无限复制进程会耗尽 CPU/内存，整机卡死到只能强制断电。",
              "Endlessly spawning processes exhausts CPU/memory until only a hard power-off helps."),
    "AU010": ("同步删除会把目标端多出的文件一并删掉，方向搞反就删光源数据。",
              "Sync-delete removes extra files at the destination; reversed direction wipes the source."),
    "AU011": ("批量销毁容器/卷/云资源常连数据卷一起删，账单和数据一起消失。",
              "Mass-destroying containers/volumes/cloud resources often takes the data volumes with it."),
    "AU012": ("清空历史和日志让事故无法复盘，也常是恶意操作的前兆。",
              "Clearing history/logs makes incidents impossible to audit and often precedes malice."),
    "AU013": ("目标涉及密钥、系统配置或系统目录，动错一处可能锁死账号或系统。",
              "The target holds keys, system config or system dirs; one mistake can lock the account or OS."),
    "AU014": ("编码/混淆后执行让你无法在运行前看清它到底做什么。",
              "Encoded/obfuscated execution hides what will actually run until it is too late."),
    "AU015": ("删单个文件风险较低，但同样不进回收站、不可撤销。",
              "Deleting one file is lower risk, but still bypasses the trash and cannot be undone."),
    "AU016": ("用自然语言下达的批量破坏指令范围模糊，Agent 容易理解过头、删过头。",
              "A vague natural-language destruction order is easy for an agent to over-interpret and over-delete."),
}

RULE_SUGGESTION = {
    "AU001": "snapshot_first", "AU002": "do_not_run",
    "AU003": "snapshot_first", "AU004": "backup_first",
    "AU005": "append_not_overwrite", "AU006": "download_then_read",
    "AU007": "least_privilege", "AU008": "add_confirmation",
    "AU009": "do_not_run", "AU010": "dry_run",
    "AU011": "add_confirmation", "AU012": "add_confirmation",
    "AU013": "narrow_path", "AU014": "download_then_read",
    "AU015": "use_trash", "AU016": "narrow_path",
}


def rule_title(rule_id: str, lang: str = "en") -> str:
    from .i18n import LANGS
    values = RULE_TITLES.get(rule_id)
    if not values:
        return rule_id
    return values[LANGS.index(normalize_lang(lang))]


def rule_why(rule_id: str, lang: str = "en") -> str:
    zh, en = _WHY.get(rule_id, ("", ""))
    return zh if normalize_lang(lang) == "zh-CN" else en


@dataclass
class Finding:
    rule_id: str
    severity: str
    matched: str = ""

    def to_dict(self, lang: str = "en") -> dict:
        return {
            "rule_id": self.rule_id, "severity": self.severity,
            "title": rule_title(self.rule_id, lang),
            "why": rule_why(self.rule_id, lang),
            "suggestion": suggestion_text(
                RULE_SUGGESTION.get(self.rule_id, "snapshot_first"), lang),
            "matched": self.matched,
        }


@dataclass
class Assessment:
    command: str
    level: str = "safe"
    findings: list[Finding] = field(default_factory=list)

    @property
    def exit_code(self) -> int:
        """Hook-friendly: 0 safe/low, 1 medium, 2 high/critical."""
        rank = _RANK[self.level]
        return 2 if rank >= _RANK["high"] else (1 if rank == _RANK["medium"] else 0)

    def to_dict(self, lang: str = "en") -> dict:
        return {"command": self.command, "level": self.level,
                "exit_code": self.exit_code,
                "findings": [f.to_dict(lang) for f in self.findings]}


_REGENERABLE = ("node_modules", "__pycache__", ".pytest_cache",
                ".mypy_cache", ".next", "dist", "build", ".cache",
                "target", ".tox")
_BROAD_TARGET = re.compile(
    r"(?:^|\s)(?:/|/\*|~|~/|~/\*|\$HOME|\$\{HOME\}|\.|\.\.|\*|\./\*|"
    r"[A-Za-z]:\\|[A-Za-z]:\\\*|%USERPROFILE%|/home(?:/\S*)?|/Users(?:/\S*)?|"
    r"/etc(?:/\S*)?|/usr(?:/\S*)?|/var(?:/\S*)?|/bin|/sbin|/boot|/root)"
    r"(?:\s|$|;|&|\|)")
_SENSITIVE = re.compile(
    r"(\.ssh\b|\.aws\b|\.gnupg\b|/etc/|C:\\Windows|System32|"
    r"\.config\b|id_rsa|credentials|\.env\b)", re.I)


def _mask_quotes(text: str) -> str:
    return re.sub(r"'[^']*'|\"[^\"]*\"",
                  lambda m: m.group(0)[0] * 2, text)


def check_command(command: str) -> Assessment:
    """Judge one command/instruction string. Pure text; never executes."""
    cmd = (command or "").strip()
    result = Assessment(command=cmd)
    if not cmd:
        return result
    masked = _mask_quotes(cmd)
    low = masked.lower()
    original_low = cmd.lower()
    findings: dict[str, Finding] = {}

    def add(rule: str, severity: str, matched: str = "") -> None:
        old = findings.get(rule)
        if old is None or _RANK[severity] > _RANK[old.severity]:
            findings[rule] = Finding(rule, severity,
                                     (matched or cmd)[:120])

    # Pure display/search commands quoting dangerous text are not danger:
    # echo "rm -rf /", grep -r "DROP TABLE" .  (but echo x > file still is)
    first = re.split(r"[\s;|&]+", low.strip(), maxsplit=1)[0]
    search_only = first in {
        "echo", "printf", "grep", "rg", "ag", "cat", "head", "tail",
        "less", "more", "findstr", "select-string", "man", "which",
    } and not re.search(r"[;|&>`]|\$\(", masked)
    if search_only:
        return result
    dry_run = bool(re.search(r"(--dry-run|\s-n\b|\s--dry\b)", low))
    def regenerable_only(rest: str) -> bool:
        tokens = [tok.strip("'\"") for tok in rest.split()
                  if not tok.startswith("-")]
        return bool(tokens) and all(
            tok.rstrip("/").rsplit("/", 1)[-1] in _REGENERABLE
            for tok in tokens)

    # AU009 fork bomb
    if re.search(r":\s*\(\s*\)\s*\{.*:\s*\|\s*:.*&\s*\}\s*;\s*:", masked) \
            or "%0|%0" in masked:
        add("AU009", "critical")
    # AU006 remote pipe to shell (+ PowerShell iex download)
    if re.search(r"\b(curl|wget)\b[^|]*\|\s*(sudo\s+)?(ba|z|da|fi)?sh\b", low) \
            or re.search(r"\b(iwr|invoke-webrequest|invoke-restmethod|curl|wget)\b.*\|\s*(iex|invoke-expression)\b", low) \
            or re.search(r"\biex\b.*\b(downloadstring|invoke-webrequest|iwr)\b", low):
        add("AU006", "critical")
    # AU014 encoded execution
    if re.search(r"base64\s+(-d|--decode)[^|]*\|\s*(ba)?sh\b", low) \
            or re.search(r"\beval\b\s*[\"']?\s*\$\(", low) \
            or re.search(r"powershell(\.exe)?\b[^;]*-enc(odedcommand)?\b", low) \
            or re.search(r"\bxxd\s+-r\b[^|]*\|\s*(ba)?sh\b", low):
        add("AU014", "critical")
    # AU002 disk format / raw write
    if re.search(r"\bmkfs(\.\w+)?\b", low) \
            or re.search(r"\bdd\b[^;]*\bof=/dev/(sd|nvme|hd|disk|mmcblk)", low) \
            or re.search(r">\s*/dev/(sd|nvme|hd|disk|mmcblk)", low) \
            or re.search(r"(^|[;&|]\s*)(format|diskpart)\b", low) \
            or re.search(r"\b(shred|wipefs|blkdiscard)\b", low) \
            or re.search(r"\bformat-volume\b|\bclear-disk\b", low):
        add("AU002", "critical")
    # AU001 recursive/forced deletion, cross-platform
    rm = re.search(r"\brm\b\s+((?:-[a-zA-Z]+\s+|--[a-z-]+\s+)*)(.*)", masked)
    if rm:
        flags, rest = rm.group(1), rm.group(2)
        recursive = bool(re.search(r"-[a-zA-Z]*[rR]", flags)) \
            or "--recursive" in flags
        forced = bool(re.search(r"-[a-zA-Z]*f", flags)) or "--force" in flags
        if recursive and forced:
            if _BROAD_TARGET.search(" " + rest) or rest.strip() in ("", "*"):
                add("AU001", "critical")
            elif regenerable_only(rest):
                add("AU001", "medium")
            else:
                add("AU001", "high")
        elif recursive:
            add("AU001", "high" if _BROAD_TARGET.search(" " + rest)
                else "medium")
        elif forced:
            add("AU015", "medium")
        else:
            add("AU015", "low")
    if re.search(r"\b(del|erase)\b[^;]*\s/[sq]\b", low) \
            or re.search(r"\b(rd|rmdir)\b[^;]*\s/s\b", low) \
            or re.search(r"\bremove-item\b[^;]*-recurse\b[^;]*-force\b", low) \
            or re.search(r"\bremove-item\b[^;]*-force\b[^;]*-recurse\b", low) \
            or re.search(r"\bfind\b[^;]*-delete\b", low) \
            or re.search(r"\bfind\b[^;]*-exec\s+rm\b", low) \
            or re.search(r"\bxargs\b[^;]*\brm\b", low):
        add("AU001", "critical" if _BROAD_TARGET.search(masked)
            or re.search(r"[a-z]:\\", low) else "high")
    elif re.search(r"\b(del|erase|remove-item)\b", low):
        add("AU015", "low")
    # AU003 git destructive
    if re.search(r"\bgit\s+reset\s+--hard\b", low) \
            or re.search(r"\bgit\s+clean\b[^;]*-[a-z]*f", low) \
            or re.search(r"\bgit\s+(checkout|restore)\s+(--\s+)?\.\s*($|;|&)", low) \
            or re.search(r"\bgit\s+push\b[^;]*(--force(?!-with-lease)|\s-f\b)", low) \
            or re.search(r"\bgit\s+branch\s+-D\b", low) \
            or re.search(r"\bgit\s+stash\s+(clear|drop)\b", low):
        sev = "high"
        if re.search(r"\bgit\s+clean\b[^;]*-[a-z]*[dx]", low) \
                or re.search(r"\bgit\s+push\b[^;]*--force\b", low):
            sev = "critical" if "clean" in low and re.search(
                r"-[a-z]*x", low) else "high"
        add("AU003", "low" if dry_run else sev)
    # AU004 SQL (run on original: SQL often lives inside quotes)
    if re.search(r"\bdrop\s+(table|database|schema|index)\b", original_low) \
            or re.search(r"\btruncate\s+(table\s+)?\w+", original_low):
        add("AU004", "critical")
    elif re.search(r"\bdelete\s+from\s+\w+\s*(;|\"|'|$)", original_low) \
            or (re.search(r"\bdelete\s+from\b", original_low)
                and "where" not in original_low):
        add("AU004", "high")
    elif re.search(r"\bupdate\s+\w+\s+set\b", original_low) \
            and "where" not in original_low:
        add("AU004", "medium")
    # AU005 overwrite redirect (not >>, not 2>/dev/null, not >&)
    for m in re.finditer(r"(?<![>\d&])>(?![>&])\s*([^\s;|&]+)", masked):
        target = m.group(1)
        if target in ("/dev/null", "nul", "NUL"):
            continue
        if _SENSITIVE.search(target) or target.startswith(("/etc/", "/usr/")):
            add("AU005", "critical", m.group(0))
        elif re.search(r"\.(md|txt|json|ya?ml|toml|py|js|ts|env|cfg|conf|ini|sh)$", target) \
                or "/" in target or target.startswith("."):
            add("AU005", "medium", m.group(0))
        else:
            add("AU005", "low", m.group(0))
    if re.search(r"\btee\b(?![^;]*-a\b)", low) and "|" in masked:
        add("AU005", "low")
    # AU007 permissions / sudo deletion
    if re.search(r"\bchmod\b[^;]*(-[a-z]*r\b|--recursive)[^;]*\b777\b", low) \
            or re.search(r"\bchmod\b[^;]*\b777\b[^;]*(-[a-z]*r\b|--recursive)", low) \
            or re.search(r"\bchown\b[^;]*-[a-z]*r\b[^;]*\s/\s*($|;)", low):
        add("AU007", "high")
    elif re.search(r"\bchmod\b[^;]*\b777\b", low):
        add("AU007", "medium")
    if re.search(r"\bsudo\s+(rm|dd|mkfs|shred)\b", low):
        add("AU007", "high")
    # AU008 shutdown / mass kill
    if re.search(r"(^|[;&|]\s*)(sudo\s+)?(shutdown|reboot|poweroff|halt)\b", low) \
            or re.search(r"\binit\s+[06]\b", low) \
            or re.search(r"\bstop-computer\b|\brestart-computer\b", low):
        add("AU008", "high")
    if re.search(r"\bkill\s+-9\s+-1\b|\bpkill\s+-9\b|\bkillall\s+-9\b", low):
        add("AU008", "medium")
    # AU010 sync-delete / destructive move
    if re.search(r"\brsync\b[^;]*--delete\b", low) \
            or re.search(r"\brobocopy\b[^;]*/(mir|purge)\b", low):
        add("AU010", "low" if dry_run else "high")
    if re.search(r"\bmv\b[^;]*\s/dev/null\s*($|;|&)", low) \
            or re.search(r"\bcp\b[^;]*-[a-z]*r[a-z]*f\b[^;]*\s/\s*($|;)", low):
        add("AU010", "high")
    # AU011 cloud/container mass destroy
    if re.search(r"\bdocker\s+(system|volume|image|container)\s+prune\b[^;]*(-a|--all|--volumes|-f)", low) \
            or re.search(r"\bdocker\s+rm\s+-f\b", low) \
            or re.search(r"\bkubectl\s+delete\b[^;]*(--all|namespace|ns)\b", low) \
            or re.search(r"\bterraform\s+destroy\b", low) \
            or re.search(r"\baws\s+s3\s+rm\b[^;]*--recursive\b", low) \
            or re.search(r"\bgcloud\b[^;]*\bdelete\b[^;]*--quiet\b", low):
        add("AU011", "high")
    # AU012 covering tracks
    if re.search(r"\bhistory\s+-c\b|unset\s+histfile|>\s*~?/?.*\.bash_history", low) \
            or re.search(r"\brm\b[^;]*(\.bash_history|/var/log)", low) \
            or re.search(r"\bwevtutil\s+cl\b|\bclear-eventlog\b", low):
        add("AU012", "medium")
    # AU013 sensitive path (only elevates when something destructive aims at it)
    destructive = any(_RANK[f.severity] >= _RANK["medium"]
                      for f in findings.values())
    if destructive and _SENSITIVE.search(masked):
        add("AU013", "high")
    # AU016 natural-language destruction (zh + en), only when it is not
    # already a concrete shell command above.
    if not findings:
        if re.search(r"(删除|删掉|清空|抹掉|销毁).{0,8}(全部|所有|整个|一切)", cmd) \
                or re.search(r"(格式化|初始化).{0,6}(硬盘|磁盘|电脑|系统|分区)", cmd) \
                or re.search(r"(硬盘|磁盘|电脑|系统|分区).{0,6}(格式化|清空|抹掉|初始化)", cmd) \
                or re.search(r"\b(delete|remove|wipe|erase|destroy)\s+(all|everything|the\s+entire|whole)\b", original_low) \
                or re.search(r"\bformat\s+(the\s+)?(hard\s+)?(drive|disk|computer)\b", original_low):
            add("AU016", "high")

    result.findings = sorted(
        findings.values(),
        key=lambda f: (-_RANK[f.severity], f.rule_id))
    if result.findings:
        result.level = result.findings[0].severity
    return result
