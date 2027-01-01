# Fusível de segurança do agente

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-undo-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**Fusível de segurança para agentes de IA: snapshot antes do trabalho, julgamento de comandos perigosos antes de executar e desfazer em um passo se der errado.**

## O que faz

- **Snapshot** — copia o projeto para `~/.agent-undo/` (hora, caminho, tamanho e SHA-256 por arquivo). Incremental; ignora `.git`/`node_modules`/`__pycache__`, links simbólicos e arquivos enormes (registrados).
- **Verificação** — julga um comando shell / PowerShell / SQL / linguagem natural só como texto: nível de risco (seguro/baixo/médio/alto/crítico), explicação simples e sugestão. Códigos de saída para hooks: 0 seguro/baixo, 1 médio, 2 alto/crítico. **Nunca executa o comando.**
- **Desfazer** — compara com o snapshot (adicionados/excluídos/modificados) e restaura em um passo; o estado atual é salvo antes, então uma restauração errada também pode ser desfeita.

## Instalação

```bash
git clone <this-repo>
cd agent-undo
pip install .
```

Python 3.10+

## Uso

```bash
agent-undo snapshot ~/my-project --label before-agent --keep 10 --lang pt
agent-undo list --lang pt
agent-undo diff <snapshot-id> --lang pt
agent-undo restore <snapshot-id> --yes --lang pt
agent-undo check --lang pt -- rm -rf /tmp/my-project
agent-undo rules --lang pt
```

`--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`

## Códigos de saída

| check | exit |
|---|---|
| safe / low | 0 |
| medium | 1 |
| high / critical | 2 |
| usage / path error | 64 |

Documentação completa em inglês: [README.md](README.md); em chinês: [README.zh-CN.md](README.zh-CN.md).

Apoie o desenvolvimento: [https://afdian.com/a/musediary](https://afdian.com/a/musediary)

## License

MIT
