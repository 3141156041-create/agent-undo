# Agent Safety Fuse

> 🖥️ **Clean minimal window**: download `agent-undo-windows.exe` from Releases and double-click — it auto-detects the current folder, common work folders and existing snapshots; one click to snapshot, see changes, restore (with confirmation), and judge dangerous commands. Checks for software updates on open (sidebar button too), 10 languages. With arguments it is still the original CLI; `--tk` opens the old window.

![窗口](screenshots/window-main.png)

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

## 📥 下载直接使用 / Download & run

- **免安装版**：到本仓库 **Releases** 下载对应系统的包（`agent-undo-windows.exe` / `agent-undo-macos` / `agent-undo-linux`），双击即用，无需 Python。
- **源码一键启动**（需 Python 3.10+）：双击对应系统的启动脚本（`start-windows.bat` / `start-mac.command`），或运行 `./start-linux.sh`。
- 打包与发布说明见 [PACKAGING.md](PACKAGING.md)。


**A safety fuse for AI agents: snapshot before the agent works, judge dangerous commands before they run, undo in one step when it goes wrong.**

Every week someone posts the same story: they let an AI agent loose on a project, the agent misunderstood one instruction — or expanded an empty variable, or "cleaned up" the wrong directory — and files that were never committed, configs that took an afternoon to tune, a whole folder of work, were simply gone. `rm -rf` does not use the trash. `git reset --hard` cannot recover what was never committed. There is no undo button in a terminal.

`agent-undo` is that undo button, plus the fuse that blows *before* the damage:

1. **Snapshot** — copy a project directory (or single file) into a local snapshot store (`~/.agent-undo/`) before the agent starts, with time, path, per-file size and SHA-256 recorded. Repeat snapshots are incremental (unchanged files are hard-linked from the previous snapshot), and regenerable junk (`.git`, `node_modules`, `__pycache__`, virtualenvs, `*.pyc`), symlinks and oversized files are skipped — oversized files are recorded as skipped, never silently.
2. **Check** — judge one shell / PowerShell / SQL / natural-language command *as text* and return a risk level (safe / low / medium / high / critical), a plain-language explanation and a concrete suggestion (snapshot first, use the trash, dry-run, narrow the path...). Exit codes are hook-friendly: `0` safe/low, `1` medium, `2` high/critical. **The command is never executed.**
3. **Undo** — diff the current state against a snapshot (added / deleted / modified), then restore in one step. Restore removes files added since the snapshot (a true undo, not just an overwrite) and **auto-snapshots the current state first**, so even a wrong restore can itself be undone.

Zero dependencies, purely local snapshots and checks; the only network use is the optional software-update check (`agent-undo update`, or the window's sidebar button). Python 3.10+.

## Install

```bash
git clone <this-repo>
cd agent-undo
pip install .
# or run without installing:
PYTHONPATH=src python3 -m agent_undo --help
```

## Usage: snapshot → agent works → something breaks → undo

```bash
# 1. Before letting the agent touch the project
agent-undo snapshot ~/my-project --label before-agent --keep 10

# 2. Let the agent work. Then see what it changed:
agent-undo list
agent-undo diff <snapshot-id>

# 3. It deleted / mangled things? One-step undo
#    (current state is auto-snapshotted first, so this is reversible too)
agent-undo restore <snapshot-id> --yes

# Housekeeping
agent-undo prune --keep 10          # keep only the newest 10 per target
agent-undo delete <snapshot-id> --yes
```

Snapshot a single config file the same way: `agent-undo snapshot ~/.config/app/config.toml`. Options: `--max-size-mb N` (default 50, larger files are skipped and recorded), `--store DIR` (default `~/.agent-undo`, or `$AGENT_UNDO_HOME`), `--json` on every command. Snapshotting `/` or your home directory itself is refused unless you pass `--force` — pick a project folder.

## Usage: check a command before the agent runs it

```bash
agent-undo check -- rm -rf /tmp/my-project
agent-undo check --lang zh-CN -- git reset --hard HEAD~3
echo "DROP TABLE users;" | agent-undo check --stdin
agent-undo rules                    # list all 16 rules (AU001–AU016)
```

```text
Dangerous-command check (text analysis only — never executed)
Command: rm -rf /tmp/my-project
Risk level: HIGH (high)
[HIGH] AU001 Recursive forced deletion (rm -rf etc.)
  Why: Recursive forced deletion bypasses the trash; a wrong path or empty variable is unrecoverable.
  Suggestion: Snapshot first: agent-undo snapshot <dir>, then restore in one step if it goes wrong
```

16 rules cover, cross-platform: `rm -rf`, Windows `del /s` / `rd /s` / `Remove-Item -Recurse -Force`, `format` / `mkfs` / `dd of=/dev/...`, `git reset --hard` / `git clean -fdx` / force-push, `DROP TABLE` / `TRUNCATE` / `DELETE` without `WHERE`, `>` overwrite redirects, `curl | sh`, `chmod -R 777`, `shutdown` / mass kill, fork bombs, `rsync --delete`, `docker system prune -a --volumes` / `terraform destroy` / `kubectl delete`, history/log wiping, sensitive paths (`.ssh`, `/etc`), `base64 -d | sh`, and natural-language destruction orders in Chinese and English ("删除全部文件", "delete all files").

It is calibrated, not just keyword-happy: `echo "rm -rf /"` and `grep -r "DROP TABLE" .` are safe, `git clean -ndx` and `rsync --dry-run --delete` are downgraded as dry-runs, `rm -rf node_modules` is medium (regenerable), `DELETE ... WHERE id=1` is fine, and `rm one-file.txt` is low but still noted as irreversible.

### Wire it into an agent hook

The exit code is the interface: `0` let it run, `1` medium — ask a human, `2` high/critical — block. Tune with `--fail-on critical|high|medium|low|never`. See [`examples/pre-command-hook.sh`](examples/pre-command-hook.sh):

```bash
#!/bin/sh
# $1 = the command the agent wants to run
exec agent-undo check --lang "${AGENT_UNDO_LANG:-en}" -- "$1"
```

## Exit codes

| Situation | Exit |
|---|---|
| snapshot / list / diff / restore / prune OK | 0 |
| `check`: safe or low | 0 |
| `check`: medium | 1 |
| `check`: high or critical | 2 |
| usage error, missing path/snapshot, restore/delete without `--yes` in a non-interactive shell | 64 |

## agent-guard vs agent-undo: which do I need?

| | **agent-guard** | **agent-undo** (this repo) |
|---|---|---|
| When | *Before install*: is this skill / MCP server safe to add? | *During operation*: the agent is about to touch my files |
| Role | Gatekeeper — permissions in plain language, allow / restrict / block | Safety fuse — snapshot, dangerous-command judgement, one-step undo |
| Question it answers | "Should this thing be on my machine at all?" | "Can I get my files back if the agent messes up?" |

They are designed to work together: guard checks what you install, undo protects what it does afterwards.

## How snapshots are stored

```text
~/.agent-undo/snapshots/<id>/
├── manifest.json     # id, created_at, target, label, per-file rel/size/sha256/mtime, skipped
└── files/...         # the copied tree (unchanged files hard-linked from the previous snapshot)
```

Ignored and never touched by restore: `.git`, `.hg`, `.svn`, `node_modules`, `__pycache__`, `.venv`/`venv`, `.tox`, `.mypy_cache`, `.pytest_cache`, `.next`, `.cache`, `target`, `*.pyc`/`*.pyo`, `.DS_Store`/`Thumbs.db`, symlinks (never followed, so a snapshot cannot escape the target through a link), and files over `--max-size-mb`.

## Languages

Output in 10 languages via `--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar` (aliases like `zh`, `pt-BR` accepted; defaults to `$AGENT_UNDO_LANG`/`$LANG`). UI, risk levels, rule titles and suggestions are fully localised; the longer "why" explanations are in English (Chinese for `zh-CN`).

```bash
agent-undo snapshot . --lang ja
agent-undo check --lang ar -- rm -rf /
```

## Limitations

- A snapshot on the same disk is a fuse, not a backup: disk failure, ransomware or deleting `~/.agent-undo` itself takes both copies. Keep real backups elsewhere.
- Skipped files (oversized, symlinks, ignored dirs) are not restored. Check `skipped` in the manifest / `--json` output.
- `check` is a text heuristic: variables, aliases, encoding and indirection can hide danger, and a "safe" verdict is not a guarantee. It never executes the command, so it also cannot know what a script will really do.
- Restore deletes files added since the snapshot (within the tracked set). That is the point of undo — run `diff` first, and know the auto-backup snapshot id it prints.

## Roadmap

- Filesystem-watch mode: auto-snapshot when an agent session starts touching files, with debounce.
- Trash mode: intercept deletions into a holding area instead of restoring whole trees.
- Per-file restore (`restore <id> --only path`) and snapshot export/import.
- More check rules (cloud CLIs, package managers) and shell-history import to audit what an agent already ran.

## Support

If agent-undo saved your project once, consider supporting development: [爱发电 / Afdian](https://afdian.com/a/musediary)

## License

MIT

## Copyright & License

Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create). Licensed under the MIT License (see
`LICENSE`); copyright notice and watermark (`MUSE-WM-0d186ee9-642dc228`) must be retained.
Name/icon are not licensed under MIT. See `NOTICE.md`; verify integrity
with `python pack_entry.py --verify-integrity`.
