# agent-undo

> 🖥️ **图形窗口版**：下载 Releases 的 `agent-undo-windows.exe` 后**双击即打开窗口**，填好点按钮就能用，无需命令行；带参数运行仍是原命令行。源码双击 `start-windows.bat` / `start-mac.command` 也打开窗口。

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

**AI 에이전트용 안전 퓨즈: 작업 전 스냅샷, 위험 명령 실행 전 판정, 잘못되면 한 번에 되돌리기.**

## 기능

- **스냅샷** — 프로젝트를 `~/.agent-undo/`에 복사(시간·경로·크기·SHA-256 기록). 증분 방식이며 `.git`/`node_modules`/`__pycache__`, 심볼릭 링크, 너무 큰 파일은 건너뜁니다(기록 남김).
- **검사** — shell / PowerShell / SQL / 자연어 명령을 텍스트로만 판정해 위험 수준(안전/낮음/중간/높음/심각)과 쉬운 설명·제안을 반환합니다. 종료 코드는 hook용: 0 안전·낮음, 1 중간, 2 높음·심각. **명령을 절대 실행하지 않습니다.**
- **되돌리기** — 스냅샷과의 차이(추가/삭제/수정)를 보고 한 번에 복원합니다. 복원 전 현재 상태를 자동 저장하므로 잘못된 복원도 되돌릴 수 있습니다.

## 설치

```bash
git clone <this-repo>
cd agent-undo
pip install .
```

Python 3.10+

## 사용법

```bash
agent-undo snapshot ~/my-project --label before-agent --keep 10 --lang ko
agent-undo list --lang ko
agent-undo diff <snapshot-id> --lang ko
agent-undo restore <snapshot-id> --yes --lang ko
agent-undo check --lang ko -- rm -rf /tmp/my-project
agent-undo rules --lang ko
```

`--lang`: `zh-CN`, `en`, `ja`, `ko`, `es`, `fr`, `de`, `pt`, `ru`, `ar`

## 종료 코드

| check | exit |
|---|---|
| safe / low | 0 |
| medium | 1 |
| high / critical | 2 |
| usage / path error | 64 |

전체 문서(영어)는 [README.md](README.md), 중국어판은 [README.zh-CN.md](README.zh-CN.md)를 보세요.

개발 후원: [https://afdian.com/a/musediary](https://afdian.com/a/musediary)

## License

MIT
