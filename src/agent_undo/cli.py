# Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)
# SPDX-License-Identifier: MIT · Watermark: MUSE-WM-0d186ee9-642dc228
"""Command-line interface: snapshot -> let the agent work -> undo.

Subcommands: snapshot / list / diff / restore / delete / prune /
check / rules. ``check`` only judges text, it never executes the
command it is given, so it is safe to wire into an agent hook:
exit 0 = safe/low, 1 = medium, 2 = high/critical (tunable with
--fail-on), 64 = usage/path error.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import (
    DEFAULT_MAX_FILE_SIZE, create_snapshot, default_store,
    delete_snapshot, diff_snapshot, list_snapshots, prune,
    restore_snapshot,
)
from .danger import LEVELS, RULE_TITLES, check_command, rule_title
from .i18n import LANGS, detect_lang, level_text, normalize_lang, t

_RANK = {name: i for i, name in enumerate(LEVELS)}


def _common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--lang", default=None,
                        help="output language: " + ", ".join(LANGS)
                        + " (aliases like zh/ja accepted)")
    parser.add_argument("--store", default=None,
                        help="snapshot store dir (default ~/.agent-undo "
                        "or $AGENT_UNDO_HOME)")
    parser.add_argument("--json", action="store_true",
                        help="machine-readable JSON output")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="agent-undo",
        description="Safety fuse for AI agents: snapshot before the "
                    "agent works, judge dangerous commands before "
                    "they run, undo in one step when it goes wrong.")
    parser.add_argument("--version", action="version",
                        version=f"agent-undo {__version__}")
    sub = parser.add_subparsers(dest="command_name")

    p = sub.add_parser("snapshot", help="snapshot a directory or file")
    p.add_argument("path")
    p.add_argument("--label", default="")
    p.add_argument("--keep", type=int, default=None,
                   help="keep only the newest N snapshots of this target")
    p.add_argument("--max-size-mb", type=float,
                   default=DEFAULT_MAX_FILE_SIZE / (1024 * 1024),
                   help="skip files larger than this (default 50)")
    p.add_argument("--force", action="store_true",
                   help="allow snapshotting / or your home directory")
    _common(p)

    p = sub.add_parser("list", help="list snapshots")
    p.add_argument("--target", default=None)
    _common(p)

    p = sub.add_parser("diff", help="diff current state vs a snapshot")
    p.add_argument("snapshot_id")
    p.add_argument("--target", default=None)
    _common(p)

    p = sub.add_parser("restore", help="restore a snapshot (auto-backups "
                                       "current state first)")
    p.add_argument("snapshot_id")
    p.add_argument("--target", default=None)
    p.add_argument("--yes", action="store_true",
                   help="confirm without prompting (required non-interactively)")
    p.add_argument("--no-backup", action="store_true",
                   help="do not auto-snapshot current state first")
    p.add_argument("--force", action="store_true")
    _common(p)

    p = sub.add_parser("delete", help="delete one snapshot")
    p.add_argument("snapshot_id")
    p.add_argument("--yes", action="store_true")
    _common(p)

    p = sub.add_parser("prune", help="keep only the newest N snapshots")
    p.add_argument("--keep", type=int, default=10)
    p.add_argument("--target", default=None)
    _common(p)

    p = sub.add_parser("check", help="judge a command's danger "
                                     "(text only, never executes it)")
    p.add_argument("cmd", nargs="*",
                   help="the command to judge, e.g. check -- rm -rf /tmp/x")
    p.add_argument("--stdin", action="store_true",
                   help="read the command from stdin")
    p.add_argument("--fail-on", choices=list(LEVELS[1:]) + ["never"],
                   default="medium",
                   help="level at/above which to exit non-zero "
                        "(default medium: 1=medium, 2=high/critical)")
    _common(p)

    p = sub.add_parser("rules", help="list dangerous-command rules")
    _common(p)

    p = sub.add_parser("update", help="check GitHub Releases for a "
                                       "newer version (online)")
    p.add_argument("--download", action="store_true",
                   help="download the new version into ~/Downloads")
    _common(p)
    return parser


def _confirm(prompt: str, yes: bool, lang: str) -> bool:
    if yes:
        return True
    if not sys.stdin.isatty():
        print(t("needs_yes", lang), file=sys.stderr)
        return False
    try:
        answer = input(prompt)
    except EOFError:
        return False
    return answer.strip().lower() in ("y", "yes")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.command_name:
        parser.print_usage(sys.stderr)
        return 64
    lang = normalize_lang(args.lang) if getattr(args, "lang", None) \
        else detect_lang()
    store = Path(args.store).expanduser() if getattr(args, "store", None) \
        else default_store()
    as_json = getattr(args, "json", False)

    def emit(payload: dict, text: str) -> None:
        print(json.dumps(payload, ensure_ascii=False, indent=2)
              if as_json else text)

    try:
        if args.command_name == "snapshot":
            snap = create_snapshot(
                args.path, store=store, label=args.label,
                max_file_size=int(args.max_size_mb * 1024 * 1024),
                keep=args.keep, force=args.force)
            emit(snap.to_dict(), "\n".join([
                t("title", lang),
                t("snapshot_created", lang, id=snap.id, target=snap.target),
                t("files_copied", lang, files=len(snap.files),
                  size=snap.total_size, skipped=len(snap.skipped),
                  reused=snap.reused),
            ]))
            return 0

        if args.command_name == "list":
            snaps = list_snapshots(store, target=args.target)
            lines = [t("list_title", lang)]
            if not snaps:
                lines.append(t("no_snapshots", lang))
            for snap in snaps:
                label = f" [{snap.label}]" if snap.label else ""
                lines.append(
                    f"{snap.id}  {snap.created_at}  {snap.target}"
                    f"  ({len(snap.files)} files, {snap.total_size} B)"
                    f"{label}")
            emit({"snapshots": [s.to_dict() for s in snaps]},
                 "\n".join(lines))
            return 0

        if args.command_name == "diff":
            diff = diff_snapshot(args.snapshot_id, store=store,
                                 target=args.target)
            lines = [t("diff_title", lang, id=diff.snapshot_id),
                     diff.target]
            if diff.clean:
                lines.append(t("no_diff", lang))
            for key, items in (("added", diff.added),
                               ("deleted", diff.deleted),
                               ("modified", diff.modified)):
                for rel in items:
                    lines.append(f"  {t(key, lang)}: {rel}")
            lines.append(t("unchanged", lang, count=diff.unchanged))
            emit(diff.to_dict(), "\n".join(lines))
            return 0

        if args.command_name == "restore":
            from .core import load_snapshot
            snap = load_snapshot(args.snapshot_id, store)
            target = args.target or snap.target
            if not _confirm(t("confirm_restore", lang, target=target,
                              id=snap.id), args.yes, lang):
                if args.yes is False and sys.stdin.isatty():
                    print(t("aborted", lang))
                return 64
            result = restore_snapshot(
                snap.id, store=store, target=args.target,
                make_backup=not args.no_backup, force=args.force)
            lines = [t("restore_done", lang, id=snap.id,
                       restored=result["restored"],
                       removed=result["removed_added"])]
            if result["backup_id"]:
                lines.append(t("backup_created", lang,
                               id=result["backup_id"]))
            emit(result, "\n".join(lines))
            return 0

        if args.command_name == "delete":
            if not _confirm(f"delete {args.snapshot_id}? [y/N] ",
                            args.yes, lang):
                return 64
            snap = delete_snapshot(args.snapshot_id, store=store)
            emit({"deleted": snap.id},
                 t("snapshot_deleted", lang, id=snap.id))
            return 0

        if args.command_name == "prune":
            deleted = prune(store=store, keep=args.keep,
                            target=args.target)
            emit({"deleted": deleted, "keep": args.keep},
                 t("pruned", lang, count=len(deleted), keep=args.keep))
            return 0

        if args.command_name == "check":
            cmd = sys.stdin.read().strip() if args.stdin \
                else " ".join(args.cmd).strip()
            if not cmd:
                parser.print_usage(sys.stderr)
                print("agent-undo check: a command is required",
                      file=sys.stderr)
                return 64
            assessment = check_command(cmd)
            lines = [t("check_title", lang),
                     f"{t('command', lang)}: {cmd}",
                     f"{t('risk', lang)}: "
                     f"{level_text(assessment.level, lang)} "
                     f"({assessment.level})"]
            if not assessment.findings:
                lines.append(t("no_findings", lang))
            for finding in assessment.findings:
                data = finding.to_dict(lang)
                lines.append(
                    f"[{level_text(finding.severity, lang)}] "
                    f"{finding.rule_id} {data['title']}")
                lines.append(f"  {t('why', lang)}: {data['why']}")
                lines.append(
                    f"  {t('suggestion', lang)}: {data['suggestion']}")
            emit(assessment.to_dict(lang), "\n".join(lines))
            if args.fail_on == "never":
                return 0
            if _RANK[assessment.level] >= _RANK[args.fail_on]:
                return 2 if _RANK[assessment.level] >= _RANK["high"] else 1
            return 0

        if args.command_name == "rules":
            lines = [t("rules_title", lang)]
            for rule_id in sorted(RULE_TITLES):
                lines.append(f"{rule_id}  {rule_title(rule_id, lang)}")
            emit({"rules": [{"id": r, "title": rule_title(r, lang)}
                            for r in sorted(RULE_TITLES)]},
                 "\n".join(lines))
            return 0

        if args.command_name == "update":
            from . import updates
            info = updates.check_software_update()
            if info["error"]:
                emit(info, f"update check failed (offline?): "
                           f"{info['error']}")
                return 0
            lines = [f"current: {info['current']}",
                     f"latest:  {info['latest'] or '?'}"]
            if info["update"]:
                lines.append(f"new version available: {info['url']}")
                if args.download and info["asset"]:
                    path = updates.download_update(info["asset"])
                    info["downloaded"] = path
                    lines.append(f"downloaded to: {path}")
                elif args.download:
                    lines.append("no package for this system in the "
                                 "release; open the page above")
            else:
                lines.append("already up to date")
            emit(info, "\n".join(lines))
            return 0
    except FileNotFoundError as exc:
        print(f"agent-undo: {exc}", file=sys.stderr)
        return 64
    except ValueError as exc:
        print(f"agent-undo: {exc}", file=sys.stderr)
        return 64
    return 64


if __name__ == "__main__":
    raise SystemExit(main())
