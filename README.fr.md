# Fusible de sécurité agent

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-undo-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Fusible de sécurité pour agents IA : instantané avant le travail, jugement des commandes dangereuses avant exécution, annulation en une étape si ça tourne mal.**

## Fonctions

- **Instantané** — copie le projet dans `~/.agent-undo/` (heure, chemin, taille et SHA-256 par fichier). Incrémental ; ignore `.git`/`node_modules`/`__pycache__`, liens symboliques et fichiers trop gros (enregistrés).
- **Contrôle** — juge une commande shell / PowerShell / SQL / langage naturel comme du texte : niveau de risque (sûr/faible/moyen/élevé/critique), explication simple et suggestion. Codes de sortie pour hooks : 0 sûr/faible, 1 moyen, 2 élevé/critique. **N'exécute jamais la commande.**
- **Annulation** — diff avec l'instantané (ajoutés/supprimés/modifiés) puis restauration en une étape ; l'état actuel est sauvegardé d'abord, donc une mauvaise restauration s'annule aussi.

## Installation

```bash
git clone <this-repo>
cd agent-undo
pip install .
```

Python 3.10+

## Utilisation

```bash
agent-undo snapshot ~/my-project --label before-agent --keep 10 --lang fr
agent-undo list --lang fr
agent-undo diff <snapshot-id> --lang fr
agent-undo restore <snapshot-id> --yes --lang fr
agent-undo check --lang fr -- rm -rf /tmp/my-project
agent-undo rules --lang fr
```

`--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`

## Codes de sortie

| check | exit |
|---|---|
| safe / low | 0 |
| medium | 1 |
| high / critical | 2 |
| usage / path error | 64 |

Documentation complète en anglais : [README.md](README.md) ; en chinois : [README.zh-CN.md](README.zh-CN.md).

Soutenir le développement : [https://afdian.com/a/musediary](https://afdian.com/a/musediary)

## License

MIT
