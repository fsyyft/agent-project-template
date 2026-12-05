# 项目初始化入口

从仓库根目录按操作系统运行对应命令。三个入口也可以从其他目录调用，脚本会根据自身位置找到仓库根。

| 系统 | 运行命令 |
| --- | --- |
| macOS | `bash .agents/scripts/init-project/init-macos.sh` |
| Linux | `bash .agents/scripts/init-project/init-linux.sh` |
| Windows PowerShell | `powershell.exe -NoProfile -File .agents/scripts/init-project/init-windows.ps1` |
| Windows（PowerShell 7） | `pwsh -NoProfile -File .agents/scripts/init-project/init-windows.ps1` |

三个入口都会在项目根缺少 `.venv` 时先创建它。首次运行需有 Python 3 和标准库 `venv` 模块。macOS 和 Linux 从 `PATH` 查找 `python3`，Windows 优先查找 `py.exe`，也支持 `python.exe` 或 `python3.exe`。已有的可用 `.venv` 会直接复用。如果当前环境残缺或来自另一种操作系统，脚本会报错并保留该目录。

当根目录的 `requirements.txt` 非空时，入口通过项目虚拟环境安装清单中的依赖。随后以仓库根为工作目录，使用 `.venv/bin/python`（macOS 和 Linux）或 `.venv/Scripts/python.exe`（Windows）直接运行 [initialize.py](initialize.py)。macOS 与 Linux 的环境准备由 [init-unix.sh](init-unix.sh) 共用实现。详见 [Python 环境规则](../../rules/python-environment.md)。

## 本地 Agent 软链接

初始化把各智能体的项目目录入口指向 `.agents/`，并把根目录的共享指令入口指向 `.agents/AGENTS.md`。

| 项目入口 | 对应工具 | 相对目标 |
| --- | --- | --- |
| `.claude` | Claude Code | `.agents` |
| `.codex` | Codex | `.agents` |
| `.gemini` | Gemini CLI | `.agents` |
| `.pi` | Pi | `.agents` |
| `.opencode` | OpenCode | `.agents` |
| `.dsh` | DeepSeek Harness | `.agents` |
| `AGENTS.md` | 支持 `AGENTS.md` 的智能体 | `.agents/AGENTS.md` |

目录入口建立后，初始化会把 Claude Code、Codex、Copilot CLI 和 OpenCode 的配置入口链接到 [`.agents/settings/`](../../settings/)。GitHub 使用真实目录 `.github/`。初始化仅在其中创建 `.github/copilot` 目录软链接，指向 [Copilot CLI 项目配置目录](../../settings/copilot/)。已有旧版 `.github → .agents` 入口时，初始化将它换成真实目录。Claude Code、Gemini CLI 和 Pi 的默认 `settings.json` 路径重合，脚本会提示这一点，并将共享入口链接到 Claude Code 配置。Gemini CLI 和 Pi 的配置作为备用。完整路径见[项目目录结构](../../rules/directory-structure.md#项目配置入口)。

相对链接随项目移动仍有效。重复运行时会复用正确的链接。普通文件、真实目录、悬空链接或其他目标的链接占用入口时，脚本会在创建前报告冲突并保留现有路径。Windows 需要具备创建文件和目录软链接的权限，例如启用开发者模式。

环境准备阶段使用根目录中由 Git 忽略的 `.venv-setup.lock/` 防止并发写入。如果进程被强制终止而留下锁，确认没有其他初始化在运行后，可以移除这个空目录。
