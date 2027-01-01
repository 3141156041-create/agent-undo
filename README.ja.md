# エージェント安全ヒューズ

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-undo-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**AIエージェントの安全フューズ：作業前にスナップショット、危険コマンドを実行前に判定、失敗したらワンステップで取り消し。**

## 機能

- **スナップショット** — プロジェクトを `~/.agent-undo/` にコピー（時刻・パス・サイズ・SHA-256を記録）。増分方式で、`.git`/`node_modules`/`__pycache__`、シンボリックリンク、大きすぎるファイルはスキップ（記録付き）。
- **チェック** — shell / PowerShell / SQL / 自然言語の命令をテキストとして判定し、リスクレベル（安全/低/中/高/重大）と平易な説明・提案を返します。終了コードは hook 向け：0 安全・低、1 中、2 高・重大。**命令は決して実行しません。**
- **取り消し** — スナップショットとの差分（追加/削除/変更）を確認し、ワンステップで復元。復元前に現在の状態を自動保存するので、誤復元も取り消せます。

## インストール

```bash
git clone <this-repo>
cd agent-undo
pip install .
```

Python 3.10+

## 使い方

```bash
agent-undo snapshot ~/my-project --label before-agent --keep 10 --lang ja
agent-undo list --lang ja
agent-undo diff <snapshot-id> --lang ja
agent-undo restore <snapshot-id> --yes --lang ja
agent-undo check --lang ja -- rm -rf /tmp/my-project
agent-undo rules --lang ja
```

`--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`

## 終了コード

| check | exit |
|---|---|
| safe / low | 0 |
| medium | 1 |
| high / critical | 2 |
| usage / path error | 64 |

完全版（英語）は [README.md](README.md)、中国語版は [README.zh-CN.md](README.zh-CN.md) を参照してください。

開発の支援はこちら： [https://afdian.com/a/musediary](https://afdian.com/a/musediary)

## License

MIT
