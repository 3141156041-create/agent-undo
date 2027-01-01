# Предохранитель агента

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-undo-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Предохранитель для ИИ-агентов: снимок перед работой, оценка опасных команд до выполнения и отмена в один шаг, если что-то пошло не так.**

## Возможности

- **Снимок** — копирует проект в `~/.agent-undo/` (время, путь, размер и SHA-256 каждого файла). Инкрементно; пропускает `.git`/`node_modules`/`__pycache__`, симлинки и слишком большие файлы (с записью в манифест).
- **Проверка** — оценивает команду shell / PowerShell / SQL / обычным языком только как текст: уровень риска (безопасно/низкий/средний/высокий/критично), понятное объяснение и рекомендация. Коды выхода для хуков: 0 безопасно/низкий, 1 средний, 2 высокий/критично. **Команду никогда не выполняет.**
- **Отмена** — отличия от снимка (добавлено/удалено/изменено) и восстановление в один шаг; текущее состояние сначала сохраняется автоматически, поэтому ошибочное восстановление тоже отменяется.

## Установка

```bash
git clone <this-repo>
cd agent-undo
pip install .
```

Python 3.10+

## Использование

```bash
agent-undo snapshot ~/my-project --label before-agent --keep 10 --lang ru
agent-undo list --lang ru
agent-undo diff <snapshot-id> --lang ru
agent-undo restore <snapshot-id> --yes --lang ru
agent-undo check --lang ru -- rm -rf /tmp/my-project
agent-undo rules --lang ru
```

`--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`

## Коды выхода

| check | exit |
|---|---|
| safe / low | 0 |
| medium | 1 |
| high / critical | 2 |
| usage / path error | 64 |

Полная документация на английском: [README.md](README.md); на китайском: [README.zh-CN.md](README.zh-CN.md).

Поддержать разработку: [https://afdian.com/a/musediary](https://afdian.com/a/musediary)

## License

MIT
