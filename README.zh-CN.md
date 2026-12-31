# agent-undo

> 🖥️ **简约窗口版**：下载 Releases 的 `agent-undo-windows.exe` 双击打开简约窗口——打开即自动检测当前目录、常用工作目录与已有快照，一键拍快照、看改动、恢复（先确认）、判断命令危险；打开时自动检查软件更新（侧边栏也可手动查），10 大语言。带参数运行仍是原命令行，`--tk` 为旧窗口。

![窗口](screenshots/window-main.png)

[简体中文](README.zh-CN.md) · [English](README.md) · [日本語](README.ja.md) · [한국어](README.ko.md) · [Español](README.es.md) · [Français](README.fr.md) · [Deutsch](README.de.md) · [Português](README.pt.md) · [Русский](README.ru.md) · [العربية](README.ar.md)

## 📥 下载直接使用 / Download & run

- **免安装版**：到本仓库 **Releases** 下载对应系统的包（`agent-undo-windows.exe` / `agent-undo-macos` / `agent-undo-linux`），双击即用，无需 Python。
- **源码一键启动**（需 Python 3.10+）：双击对应系统的启动脚本（`start-windows.bat` / `start-mac.command`），或运行 `./start-linux.sh`。
- 打包与发布说明见 [PACKAGING.md](PACKAGING.md)。


**给 AI Agent 装保险丝：干活前先快照，危险命令先判断，出事一键撤销。**

隔三差五就有人发同样的事故帖：让 AI Agent 放手改项目，Agent 理解错一句指令、或者变量拼空、或者"清理"错了目录——没提交的文件、调了一下午的配置、整个文件夹的工作成果，说没就没。`rm -rf` 不进回收站，`git reset --hard` 救不回没入库的内容，终端里没有撤销按钮。

`agent-undo` 就是那个撤销按钮，外加一根在事故发生*之前*先熔断的保险丝：

1. **快照** — Agent 开工前把项目目录（或单个文件）复制到本地快照仓 `~/.agent-undo/`，记录时间、路径、每个文件的大小与 SHA-256。重复快照是增量的（未变化文件从上一快照硬链接复用）；可再生垃圾（`.git`、`node_modules`、`__pycache__`、虚拟环境、`*.pyc`）、符号链接和超大文件会跳过，超大文件会记录在案，绝不悄悄漏掉。
2. **命令检查** — 把一条 shell / PowerShell / SQL / 自然语言指令*只当文本*判断，输出风险等级（安全/低/中/高/严重）、人话解释和具体建议（先快照、改用回收站、先 dry-run、收窄路径……）。退出码可直接接 Agent hook：`0` 安全/低，`1` 中，`2` 高/严重。**绝不执行被检查的命令。**
3. **撤销** — 对比当前状态与快照的差异（新增/删除/修改清单），一键恢复。恢复会移除快照后新增的文件（真撤销，不只是覆盖），并且**恢复前自动快照当前状态**，误恢复也能再撤销回来。

零依赖，快照与命令判断全在本机；唯一联网是可选的软件更新检查（`agent-undo update`，或窗口侧边栏按钮）。Python 3.10+。

## 安装

```bash
git clone <this-repo>
cd agent-undo
pip install .
# 或不安装直接跑：
PYTHONPATH=src python3 -m agent_undo --help
```

## 用法：快照 → Agent 干活 → 出事 → 恢复

```bash
# 1. 让 Agent 动项目之前
agent-undo snapshot ~/my-project --label before-agent --keep 10

# 2. Agent 干完活，看它改了什么
agent-undo list
agent-undo diff <快照id>

# 3. 删错/改坏了？一键撤销（恢复前自动备份当前状态，可再反悔）
agent-undo restore <快照id> --yes

# 日常维护
agent-undo prune --keep 10          # 每个目标只留最近 10 个
agent-undo delete <快照id> --yes
```

单个配置文件同理：`agent-undo snapshot ~/.config/app/config.toml`。选项：`--max-size-mb N`（默认 50，超限文件跳过并记录）、`--store DIR`（默认 `~/.agent-undo` 或 `$AGENT_UNDO_HOME`）、所有命令支持 `--json`。对 `/` 或主目录本身做快照会被拒绝（除非 `--force`）——请选项目文件夹。

## 用法：Agent 执行前先检查命令

```bash
agent-undo check -- rm -rf /tmp/my-project
agent-undo check --lang zh-CN -- git reset --hard HEAD~3
echo "DROP TABLE users;" | agent-undo check --stdin
agent-undo rules                    # 列出全部 16 条规则（AU001–AU016）
```

16 条规则跨平台覆盖：`rm -rf`、Windows `del /s` / `rd /s` / `Remove-Item -Recurse -Force`、`format` / `mkfs` / `dd of=/dev/...`、`git reset --hard` / `git clean -fdx` / 强推、`DROP TABLE` / `TRUNCATE` / 无 `WHERE` 的 `DELETE`、`>` 覆盖重定向、`curl | sh`、`chmod -R 777`、关机/批量杀进程、Fork 炸弹、`rsync --delete`、`docker system prune -a --volumes` / `terraform destroy` / `kubectl delete`、清历史/日志、敏感路径（`.ssh`、`/etc`）、`base64 -d | sh`，以及中英文自然语言破坏指令（"删除全部文件"、"delete all files"）。

它不是无脑关键词匹配：`echo "rm -rf /"`、`grep -r "DROP TABLE" .` 判安全；`git clean -ndx`、`rsync --dry-run --delete` 按 dry-run 降级；`rm -rf node_modules` 是中风险（可再生）；带 `WHERE` 的 `DELETE` 没事；`rm 单个文件` 是低风险但会提醒不可逆。

### 接进 Agent hook

退出码就是接口：`0` 放行，`1` 中风险找人确认，`2` 高/严重直接拦截。用 `--fail-on critical|high|medium|low|never` 调阈值。示例见 [`examples/pre-command-hook.sh`](examples/pre-command-hook.sh)：

```bash
#!/bin/sh
# $1 = Agent 想执行的命令
exec agent-undo check --lang "${AGENT_UNDO_LANG:-zh-CN}" -- "$1"
```

## 退出码

| 情况 | 退出码 |
|---|---|
| snapshot / list / diff / restore / prune 成功 | 0 |
| `check`：安全或低 | 0 |
| `check`：中 | 1 |
| `check`：高或严重 | 2 |
| 参数错误、路径/快照不存在、非交互下 restore/delete 没加 `--yes` | 64 |

## agent-guard 与 agent-undo 怎么分工

| | **agent-guard** | **agent-undo**（本仓库） |
|---|---|---|
| 时机 | *安装前*：这个 skill / MCP 服务能不能装？ | *操作中*：Agent 正要动我的文件 |
| 角色 | 门卫——权限翻译成人话，放行/限制/拦截 | 保险丝——快照、危险命令判断、一键撤销 |
| 回答的问题 | "这东西该不该出现在我电脑上？" | "Agent 搞砸了，我的文件还能回来吗？" |

两者配套使用：guard 管装什么，undo 管装完之后它干什么。

## 快照存在哪

```text
~/.agent-undo/snapshots/<id>/
├── manifest.json     # id、时间、目标路径、标签、每文件 rel/大小/sha256/mtime、skipped 清单
└── files/...         # 复制的目录树（未变化文件从上一快照硬链接）
```

忽略且恢复时绝不触碰：`.git`、`.hg`、`.svn`、`node_modules`、`__pycache__`、`.venv`/`venv`、`.tox`、`.mypy_cache`、`.pytest_cache`、`.next`、`.cache`、`target`、`*.pyc`/`*.pyo`、`.DS_Store`/`Thumbs.db`、符号链接（绝不跟随，快照不可能顺着链接逃出目标目录）、超过 `--max-size-mb` 的文件。

## 语言

`--lang` 切换 10 种语言：`zh-CN`、`en`、`ja`、`ko`、`es`、`fr`、`de`、`pt`、`ru`、`ar`（支持 `zh`、`pt-BR` 等别名；默认读 `$AGENT_UNDO_LANG`/`$LANG`）。界面、风险等级、规则标题和建议全部本地化；较长的"为什么危险"为英文（`zh-CN` 为中文）。

```bash
agent-undo snapshot . --lang zh-CN
agent-undo check --lang zh-CN -- rm -rf /
```

## 局限

- 同一块硬盘上的快照是保险丝，不是备份：硬盘坏了、勒索软件、或把 `~/.agent-undo` 本身删了，两份一起没。真正的备份请放别处。
- 跳过的文件（超大、符号链接、忽略目录）不会被恢复，请看 manifest / `--json` 里的 `skipped`。
- `check` 是文本启发式判断：变量、别名、编码、间接调用都可能藏住危险，判"安全"不等于保证。它绝不执行命令，所以也无法知道脚本真正会做什么。
- 恢复会删除快照后新增的（被跟踪的）文件——这正是撤销的意义。先跑 `diff` 看清，并记住它打印的自动备份快照 id。

## 路线图

- 文件系统监听模式：Agent 会话开始动文件时自动快照（带防抖）。
- 回收站模式：把删除拦截到暂存区，而不是整树恢复。
- 按文件恢复（`restore <id> --only 路径`）与快照导出/导入。
- 更多检查规则（云厂商 CLI、包管理器），以及导入 shell 历史审计 Agent 已经跑过什么。

## 支持

如果 agent-undo 救过你一次项目，欢迎支持开发：[爱发电](https://afdian.com/a/musediary)

## License

MIT

## 版权与许可证

Copyright (c) 2026 离雨 / Muse (GitHub: 3141156041-create)。MIT 许可证（见 `LICENSE`）；使用与分发
必须保留版权声明与水印（`MUSE-WM-0d186ee9-642dc228`），名称/图标不随 MIT 授权。详见
`NOTICE.md`；防篡改校验：`python pack_entry.py --verify-integrity`。
