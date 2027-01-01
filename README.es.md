# Fusible de seguridad del agente

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-undo-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Fusible de seguridad para agentes de IA: instantánea antes de trabajar, juicio de comandos peligrosos antes de ejecutarlos y deshacer en un paso si algo sale mal.**

## Qué hace

- **Instantánea** — copia el proyecto a `~/.agent-undo/` (hora, ruta, tamaño y SHA-256 por archivo). Incremental; omite `.git`/`node_modules`/`__pycache__`, enlaces simbólicos y archivos enormes (quedan registrados).
- **Revisión** — juzga un comando shell / PowerShell / SQL / lenguaje natural solo como texto: nivel de riesgo (seguro/bajo/medio/alto/crítico), explicación sencilla y sugerencia. Códigos de salida para hooks: 0 seguro/bajo, 1 medio, 2 alto/crítico. **Nunca ejecuta el comando.**
- **Deshacer** — compara con la instantánea (añadidos/eliminados/modificados) y restaura en un paso; antes guarda el estado actual, así que una restauración errónea también se puede deshacer.

## Instalación

```bash
git clone <this-repo>
cd agent-undo
pip install .
```

Python 3.10+

## Uso

```bash
agent-undo snapshot ~/my-project --label before-agent --keep 10 --lang es
agent-undo list --lang es
agent-undo diff <snapshot-id> --lang es
agent-undo restore <snapshot-id> --yes --lang es
agent-undo check --lang es -- rm -rf /tmp/my-project
agent-undo rules --lang es
```

`--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`

## Códigos de salida

| check | exit |
|---|---|
| safe / low | 0 |
| medium | 1 |
| high / critical | 2 |
| usage / path error | 64 |

Documentación completa en inglés: [README.md](README.md); en chino: [README.zh-CN.md](README.zh-CN.md).

Apoya el desarrollo: [https://afdian.com/a/musediary](https://afdian.com/a/musediary)

## License

MIT
