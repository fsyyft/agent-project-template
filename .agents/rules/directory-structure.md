<!--
Copyright (c) 2027 fsyyft-ai
Licensed under the MIT License.
SPDX-License-Identifier: MIT
-->

# 项目目录结构

新增或移动文件时，按用途选择维护位置。Agent 的共享源文件集中在 `.agents/`，各工具从初始化生成的入口加载。工作流、模板下载脚本和 GitHub 仓库文档集中在 `.github/`。

## 源文件放在哪里

| 内容 | 维护位置 |
| --- | --- |
| 项目通用指令与任务索引 | [`.agents/AGENTS.md`](../AGENTS.md) |
| 具体约定 | [`.agents/rules/`](./)，按主题归档。Python 脚本遵循 [Python 环境规则](python-environment.md)。 |
| 多媒体角色指令 | [`.agents/agents/`](../agents/)，每个角色一个 Markdown 文件。委派条件见[多媒体委派规则](../AGENTS.md#多媒体委派)。 |
| Agent 配置源文件 | [`.agents/settings/`](../settings/)，按工具维护。其他角色、命令和工具目录约定见[各智能体的目录参考](../references/project-structure/)。 |
| 项目技能及其专用脚本、资料 | 按需建立 `.agents/skills/<技能名>/`，配套文件与技能放在一起。 |
| 共享脚本、项目初始化脚本 | [`.agents/scripts/`](../scripts/)，按能力组织。各脚本的配套测试和使用说明放在同一目录。 |
| 供 Agent 按需查阅的资料 | [`.agents/references/`](../references/)，按主题组织。 |
| 项目交付文档、归档等 | 按需在 `docs/` 下组织。技能有自己的归档路径时，按该技能的约定放置。 |
| GitHub 工作流、模板下载入口、仓库运维文档 | [`.github/`](../../.github/)。内容分别放在 `workflows/`、`scripts/`、`docs/`，维护入口见[GitHub 仓库配置说明](../../.github/repository-guide.md)。 |

## 当前仓库布局

```text
agent-project-template/
├── .agents/
│   ├── AGENTS.md
│   ├── agents/                         # 五个多媒体角色的源文件
│   ├── references/
│   │   ├── media-agents.md
│   │   ├── model-routing.md
│   │   └── project-structure/          # 各智能体的目录参考
│   ├── rules/
│   │   ├── directory-structure.md
│   │   ├── python-environment.md
│   │   └── user-preferences.md
│   ├── scripts/
│   │   ├── init-project/               # macOS、Linux、Windows 初始化入口
│   │   ├── media-agents/sync.py        # 生成和检查原生角色注册文件
│   │   ├── image-generation/generate.py
│   │   ├── video-generation/generate.py
│   │   ├── text-to-speech/generate.py
│   │   └── speech-to-text/transcribe.py
│   └── settings/                      # 按工具组织的配置源
├── .github/                           # GitHub 工作流、模板下载入口和仓库指南
├── .vscode/                           # VS Code 工作区配置与说明
├── .editorconfig
├── .env.example                       # 本地网关地址、模型和密钥变量模板
├── .gitattributes
├── .gitignore
├── README.md
└── requirements.txt                   # 项目 Python 依赖清单
```

### 多媒体角色与脚本

| 能力 | 角色源文件 | 执行脚本 | 默认产物目录 |
| --- | --- | --- | --- |
| 图片识别 | [image-vision](../agents/image-vision.md) | 由具备视觉能力的子 Agent 直接处理 | 按任务交付 |
| 图片生成与编辑 | [image-generator](../agents/image-generator.md) | [generate.py](../scripts/image-generation/generate.py) | `.agents/cache/image-generation/` |
| 视频生成与查询 | [video-generator](../agents/video-generator.md) | [generate.py](../scripts/video-generation/generate.py) | `.agents/cache/video-generation/` |
| 文字转语音 | [text-to-speech](../agents/text-to-speech.md) | [generate.py](../scripts/text-to-speech/generate.py) | `.agents/cache/text-to-speech/` |
| 语音转写与字幕 | [speech-to-text](../agents/speech-to-text.md) | [transcribe.py](../scripts/speech-to-text/transcribe.py) | `.agents/cache/speech-to-text/` |

脚本从项目根目录的 `.env` 读取网关配置。DSH 的委派条件由角色文件和会话决定，见[多媒体委派规则](../AGENTS.md#多媒体委派)。配置角色模型或脚本的网关模型时，查阅[模型路由说明](../references/model-routing.md)。为 Claude Code、Codex 或 OpenCode 生成原生角色时，按[角色转换说明](../references/media-agents.md)运行同步脚本。

## 本地初始化入口

新检出后，按[项目初始化说明](../scripts/init-project/README.md)运行对应平台的入口。平台脚本准备或复用 `.venv/`，再由 [initialize.py](../scripts/init-project/initialize.py) 创建相对软链接。已有正确链接可以复用，路径冲突由初始化脚本报告。共享内容统一编辑 `.agents/` 下的源文件。

### 项目配置入口

| 本地加载入口 | 初始化生成的目标或配置源 |
| --- | --- |
| 根目录 `AGENTS.md` | [`.agents/AGENTS.md`](../AGENTS.md) |
| `.claude/`、`.codex/`、`.gemini/`、`.pi/`、`.dsh/`、`.opencode/` | `.agents/` |
| `.github/copilot/` | [`.agents/settings/copilot/`](../settings/copilot/)。父目录 `.github/` 由仓库直接维护，`settings.json` 从 [Copilot CLI 配置](../settings/copilot/settings.json)加载。 |
| `.claude/settings.json`、`.gemini/settings.json`、`.pi/settings.json` | 通过 `.agents/settings.json` 统一加载 [Claude Code 配置](../settings/claude/settings.json)。[Gemini CLI](../settings/gemini/settings.json)和 [Pi](../settings/pi/settings.json) 的独立配置源按需使用。 |
| `.codex/config.toml` | 通过 `.agents/config.toml` 加载 [Codex 配置](../settings/codex/config.toml)。 |
| 根目录 `opencode.json` | [OpenCode 配置](../settings/opencode/opencode.json) |

当前工作区的 `.opencode/` 指向 `.agents/settings/opencode/project/`，所以 `.opencode/agents/` 对应 OpenCode 的生成注册目录。新检出按默认值初始化时，`.opencode/agents/` 指向 `.agents/agents/`，这里存放角色源文件，生成注册文件写入 `.agents/settings/opencode/project/agents/`。在当前工作区重跑初始化会报告链接目标冲突。

初始化会将旧版 `.github → .agents` 软链接迁移为真实目录，并为 Copilot 建立独立配置入口。

DSH 的主配置归用户 profile 管理，项目入口和加载规则见 [DSH 目录参考](../references/project-structure/dsh.md)。使用远端模板下载入口建仓，或处理模板更新时，查阅[仓库模板使用指南](../../.github/docs/repository-template.md)。

## 本地文件和生成产物

| 路径 | 用途 |
| --- | --- |
| `.env` | 按需参考 [`.env.example`](../../.env.example)填写本机网关地址、模型和凭据。 |
| `.venv/`、`.venv-setup*.lock/` | 项目的 Python 虚拟环境及初始化锁。 |
| `.agents/cache/` | 生图、视频、音频、转写文本和字幕等运行产物。脚本支持显式指定其他输出位置。 |
| `.agents/scripts/tmp/{yyMMdd-pid}/` | 本次任务临时编写的 Python 脚本，命名和执行方式见 [Python 环境规则](python-environment.md)。 |
| `.agents/agents/registered/` | Claude Code 和 Codex 的生成注册文件。 |
| `.agents/settings/opencode/project/agents/` | OpenCode 的生成注册文件，通过 `.opencode/agents/` 加载。 |

团队共享的源文件通过 Git 管理。[`.gitignore`](../../.gitignore)覆盖本地软链接、环境变量、缓存和临时脚本。当前两个注册输出目录都没有匹配的忽略规则，启用同步后提交前应核对 `git status`，提交内容以角色源文件为准。需要纳入版本管理的二进制文件按 [`.gitattributes`](../../.gitattributes) 的匹配规则处理。
