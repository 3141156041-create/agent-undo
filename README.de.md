# agent-undo

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Sicherheitssicherung für KI-Agenten: Snapshot vor der Arbeit, gefährliche Befehle vor der Ausführung beurteilen, bei Fehlern in einem Schritt rückgängig machen.**

## Funktionen

- **Snapshot** — kopiert das Projekt nach `~/.agent-undo/` (Zeit, Pfad, Größe und SHA-256 je Datei). Inkrementell; überspringt `.git`/`node_modules`/`__pycache__`, Symlinks und zu große Dateien (werden vermerkt).
- **Prüfung** — beurteilt einen Shell-/PowerShell-/SQL-/Natursprache-Befehl nur als Text: Risikostufe (sicher/niedrig/mittel/hoch/kritisch), verständliche Erklärung und Empfehlung. Exit-Codes für Hooks: 0 sicher/niedrig, 1 mittel, 2 hoch/kritisch. **Führt den Befehl nie aus.**
- **Rückgängig** — Diff zum Snapshot (hinzugefügt/gelöscht/geändert) und Restore in einem Schritt; der aktuelle Stand wird vorher automatisch gesichert, ein falscher Restore ist selbst rückgängig zu machen.

## Installation

```bash
git clone <this-repo>
cd agent-undo
pip install .
```

Python 3.10+

## Verwendung

```bash
agent-undo snapshot ~/my-project --label before-agent --keep 10 --lang de
agent-undo list --lang de
agent-undo diff <snapshot-id> --lang de
agent-undo restore <snapshot-id> --yes --lang de
agent-undo check --lang de -- rm -rf /tmp/my-project
agent-undo rules --lang de
```

`--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`

## Exit-Codes

| check | exit |
|---|---|
| safe / low | 0 |
| medium | 1 |
| high / critical | 2 |
| usage / path error | 64 |

Vollständige Doku auf Englisch: [README.md](README.md); Chinesisch: [README.zh-CN.md](README.zh-CN.md).

Entwicklung unterstützen: [https://afdian.com/a/musediary](https://afdian.com/a/musediary)

## License

MIT
