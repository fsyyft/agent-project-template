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
| Agent 配置、定义和命令 | 在 `.agents/` 的真实路径下维护，文件名和相对位置按使用该配置的工具确定。查阅[各智能体的目录参考](../references/project-structure/)。 |
| 目录、Python 环境、沟通偏好等项目规则 | [`.agents/rules/`](./)，按主题维护。 |
| 技能及其专用脚本、资料和资源 | 按需建在 `.agents/skills/<技能名>/`，配套内容随技能存放。 |
| 多个技能共用的脚本、项目初始化脚本 | 放在 `.agents/scripts/`。执行 Python 时遵循 [Python 环境规则](python-environment.md)。 |
| 可反复查阅的 Agent 资料 | 放在 `.agents/references/`，按主题组织。 |
| 项目文档、归档或记忆等产出 | 按需在 `docs/` 下组织。相关技能有存放约定时，按技能约定执行。 |

## 当前目录

下图列出当前仓库的源文件和配置。工具入口软链接和运行产物见下一节。

```text
agent-project-template/
├── .agents/
│   ├── AGENTS.md
│   ├── references/
│   │   └── project-structure/          # 七个智能体的目录参考
│   ├── rules/
│   │   ├── directory-structure.md
│   │   ├── python-environment.md
│   │   └── user-preferences.md
│   └── scripts/
│       └── init-project/
│           ├── README.md               # 初始化用法与链接映射
│           ├── init-macos.sh           # macOS 入口
│           ├── init-linux.sh           # Linux 入口
│           ├── init-unix.sh            # macOS 和 Linux 共用的环境引导
│           ├── init-windows.ps1        # Windows PowerShell 入口
│           └── initialize.py          # 三平台共用的软链接实现
├── .editorconfig                       # 编码、缩进和换行规则
├── .env.example                        # 本地环境变量模板
├── .gitattributes                      # Git LFS 文件类型规则
├── .gitignore                          # 本地入口和生成物忽略规则
├── README.md
└── requirements.txt                   # Python 依赖清单，目前为空
```

## 本地初始化入口和产物

新检出后，按[项目初始化说明](../scripts/init-project/README.md)运行对应平台的入口。入口准备或复用根目录的 `.venv/`，再直接运行 [initialize.py](../scripts/init-project/initialize.py) 建立本地相对软链接。

| 根目录入口或本地路径 | 目标或用途 |
| --- | --- |
| `.claude`、`.codex`、`.gemini`、`.github`、`.pi`、`.opencode`、`.dsh` | 目录软链接，统一指向 `.agents/`。 |
| `AGENTS.md` | 文件软链接，指向 `.agents/AGENTS.md`。 |
| `.venv/`、`.venv-setup.lock/` | 项目 Python 虚拟环境及其准备阶段使用的锁。 |
| `.agents/scripts/tmp/{yyMMdd-pid}/` | 临时编写的 Python 代码先落盘到这里。已有脚本由项目虚拟环境中的 Python 直接运行。 |
| `.env` | 按需由 [`.env.example`](../../.env.example) 复制并填写的本地配置。 |

使用 `.agents/` 的真实路径编辑共享内容。已有正确链接可复用，路径冲突由初始化脚本报告并保留原路径。例如已有真实 `.github/` 的项目，初始化会保留其中的工作流和配置。

团队共享的指令、规则、脚本和模板通过 Git 管理。上表的本地入口和产物由 [`.gitignore`](../../.gitignore) 忽略。二进制资源的 Git LFS 匹配规则见 [`.gitattributes`](../../.gitattributes)。
