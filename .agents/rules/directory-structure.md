<!--
Copyright (c) 2027 fsyyft-ai
Licensed under the MIT License.
SPDX-License-Identifier: MIT
-->

# 项目目录结构

新增或移动 Agent 指令、配置、技能、参考资料或脚本时，按这里的归属选择路径。

## 文件放置规则

| 内容 | 维护位置 |
| --- | --- |
| 项目通用指令和查阅索引 | [`.agents/AGENTS.md`](../AGENTS.md)。具体约束放到对应的规则文件，在索引中写明查阅场景。 |
| Agent 项目配置 | 在 [`.agents/settings/`](../settings/) 下按工具维护原始配置，用初始化脚本建立本地加载入口。 |
| Agent 定义和命令 | 在 `.agents/` 的真实路径下维护，文件名和相对位置按工具确定。查阅[各智能体的目录参考](../references/project-structure/)。 |
| 目录、Python 环境、沟通偏好等项目规则 | [`.agents/rules/`](./)，按主题维护。 |
| 技能及其专用脚本、资料和资源 | 按需建在 `.agents/skills/<技能名>/`，配套内容随技能存放。 |
| 多个技能共用的脚本、项目初始化脚本 | 放在 `.agents/scripts/`。执行 Python 时遵循 [Python 环境规则](python-environment.md)。 |
| 可反复查阅的 Agent 资料 | 放在 `.agents/references/`，按主题组织。 |
| 从模板下载并初始化本地仓库的入口 | `.github/scripts/` 存放独立的下载入口，下载后调用 [`.agents/scripts/init-project/`](../scripts/init-project/) 下的平台脚本。使用方法见[仓库模板使用指南](../../.github/docs/repository-template.md#直接初始化本地仓库)。 |
| GitHub 仓库操作说明 | 放在 `.github/docs/`，从 [GitHub 仓库配置说明](../../.github/repository-guide.md) 导航。开启仓库模板、从模板建仓或处理模板更新时，查阅[仓库模板使用指南](../../.github/docs/repository-template.md)。 |
| 项目文档、归档或记忆等产出 | 按需在 `docs/` 下组织。相关技能有存放约定时，按技能约定执行。 |

## 当前目录

下图列出当前仓库的源文件和配置。工具入口软链接和运行产物见下一节。

```text
agent-project-template/
├── .agents/
│   ├── AGENTS.md
│   ├── agents/                         # DSH 默认读取的角色 Markdown
│   ├── references/
│   │   ├── media-agents.md             # 多媒体角色配置与转换说明
│   │   └── project-structure/          # 七个智能体的目录参考
│   ├── rules/
│   │   ├── directory-structure.md
│   │   ├── python-environment.md
│   │   └── user-preferences.md
│   ├── scripts/
│   │   ├── init-project/
│   │   │   ├── README.md               # 初始化用法与链接映射
│   │   │   ├── init-macos.sh           # macOS 入口
│   │   │   ├── init-linux.sh           # Linux 入口
│   │   │   ├── init-unix.sh            # macOS 和 Linux 共用的环境引导
│   │   │   ├── init-windows.ps1        # Windows PowerShell 入口
│   │   │   └── initialize.py          # 三平台共用的软链接实现
│   │   └── media-agents/sync.py        # 原生媒体子 Agent 的生成与检查
│   └── settings/
│       ├── claude/settings.json
│       ├── codex/config.toml
│       ├── copilot/settings.json
│       ├── gemini/settings.json       # 备用
│       ├── opencode/opencode.json
│       └── pi/settings.json           # 备用
├── .github/
│   ├── repository-guide.md             # GitHub 配置目录说明与文档导航
│   ├── docs/
│   │   └── repository-template.md      # GitHub 仓库模板使用指南
│   ├── scripts/
│   │   ├── bootstrap.sh                # macOS 和 Linux 本地建仓入口
│   │   └── bootstrap.ps1               # Windows 本地建仓入口
│   └── workflows/
│       └── ci.yml                      # 占位 CI
├── .vscode/                            # VS Code 工作区配置与说明
├── .editorconfig                       # 编码、缩进和换行规则
├── .env.example                        # 本地环境变量模板
├── .gitattributes                      # Git LFS 文件类型规则
├── .gitignore                          # 本地入口和生成物忽略规则
├── README.md
└── requirements.txt                   # Python 依赖清单，目前为空
```

## 本地初始化入口和产物

新检出后，按[项目初始化说明](../scripts/init-project/README.md)运行对应平台的入口。入口准备或复用根目录的 `.venv/`，再直接运行 [initialize.py](../scripts/init-project/initialize.py)。脚本先建立工具目录和共享指令入口，再建立项目配置入口。所有软链接均使用相对目标。

| 根目录入口或本地路径 | 目标或用途 |
| --- | --- |
| `.claude`、`.codex`、`.gemini`、`.pi`、`.dsh` | 目录软链接，指向 `.agents/`。 |
| `.opencode` | 目录软链接，指向 `.agents/settings/opencode/project/`，使用 OpenCode 原生角色格式。 |
| `AGENTS.md` | 文件软链接，指向 `.agents/AGENTS.md`。 |
| `.venv/`、`.venv-setup.lock/` | 项目 Python 虚拟环境及其准备阶段使用的锁。 |
| `.agents/scripts/tmp/{yyMMdd-pid}/` | 临时编写的 Python 代码先落盘到这里。已有脚本由项目虚拟环境中的 Python 直接运行。 |
| `.env` | 按需由 [`.env.example`](../../.env.example) 复制并填写的本地配置。 |

使用 `.agents/` 的真实路径编辑共享内容。已有正确链接可复用，路径冲突由初始化脚本报告并保留原路径。`.github/` 使用真实目录，可在其中维护 GitHub 工作流。初始化会创建缺失的目录，并将旧版 `.github → .agents` 软链接迁移为真实目录。Copilot CLI 的共享技能可直接维护在 `.agents/skills/`。

### 项目配置入口

| 工具读取的位置 | 版本库中的配置源 |
| --- | --- |
| `.claude/settings.json` | [Claude Code](../settings/claude/settings.json) |
| `.codex/config.toml` | [Codex](../settings/codex/config.toml) |
| `.github/copilot/settings.json` | [Copilot CLI](../settings/copilot/settings.json)，通过真实 `.github/` 下的 `copilot` 目录软链接读取。 |
| 根目录 `opencode.json` | [OpenCode](../settings/opencode/opencode.json) |
| Gemini CLI 和 Pi 的备用配置 | [Gemini CLI](../settings/gemini/settings.json) · [Pi](../settings/pi/settings.json) |

`.claude/settings.json`、`.gemini/settings.json` 和 `.pi/settings.json` 最终都经过同一个 `.agents/settings.json`。初始化会提示冲突，这个入口统一链接到 Claude Code 的原始配置。Gemini CLI 和 Pi 的独立配置保留在各自的子目录，默认入口不会读到这两份备用文件。DSH 的主配置随用户 profile 管理，项目级入口见 [DSH 目录参考](../references/project-structure/dsh.md)。

团队共享的指令、规则、脚本和配置原件通过 Git 管理。生成的软链接和本地产物由 [`.gitignore`](../../.gitignore) 忽略。二进制资源的 Git LFS 匹配规则见 [`.gitattributes`](../../.gitattributes)。
