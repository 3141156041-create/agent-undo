# صمام أمان الوكيل

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-undo-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**صمّام أمان لوكلاء الذكاء الاصطناعي: لقطة قبل العمل، وحكم على الأوامر الخطرة قبل تنفيذها، وتراجع بخطوة واحدة عند حدوث خطأ.**

## الوظائف

- **لقطة** — تنسخ المشروع إلى `~/.agent-undo/` (الوقت والمسار والحجم وSHA-256 لكل ملف). تزايدية؛ تتخطى `.git`/`node_modules`/`__pycache__` والروابط الرمزية والملفات الضخمة (مع تسجيلها).
- **فحص** — يحكم على أمر shell / PowerShell / SQL / لغة طبيعية كنص فقط: مستوى الخطر (آمن/منخفض/متوسط/عالٍ/حرج) وشرح بسيط واقتراح. رموز الخروج للخطافات: 0 آمن/منخفض، 1 متوسط، 2 عالٍ/حرج. **لا ينفّذ الأمر أبدًا.**
- **تراجع** — مقارنة مع اللقطة (مُضاف/محذوف/مُعدَّل) ثم استعادة بخطوة واحدة؛ تُحفظ الحالة الحالية أولًا تلقائيًا، فالاستعادة الخاطئة نفسها قابلة للتراجع.

## التثبيت

```bash
git clone <this-repo>
cd agent-undo
pip install .
```

Python 3.10+

## الاستخدام

```bash
agent-undo snapshot ~/my-project --label before-agent --keep 10 --lang ar
agent-undo list --lang ar
agent-undo diff <snapshot-id> --lang ar
agent-undo restore <snapshot-id> --yes --lang ar
agent-undo check --lang ar -- rm -rf /tmp/my-project
agent-undo rules --lang ar
```

`--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`

## رموز الخروج

| check | exit |
|---|---|
| safe / low | 0 |
| medium | 1 |
| high / critical | 2 |
| usage / path error | 64 |

التوثيق الكامل بالإنجليزية: [README.md](README.md)؛ وبالصينية: [README.zh-CN.md](README.zh-CN.md).

ادعم التطوير: [https://afdian.com/a/musediary](https://afdian.com/a/musediary)

## License

MIT
