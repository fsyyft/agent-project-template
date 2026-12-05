# DeepSeek Harness 目录结构

适用范围：DeepSeek Harness（DSH）CLI 与 Desktop 使用的官方基础组合，按 `@deepseek-ai/dsh` `0.2.2-rc.5` 核对。核对日期：2026-12-08。

## 官方入口

- [DeepSeek Harness 官网](https://www.deepseek.com/harness/)
- [官方开发者文档](https://deepseek-harness.github.io/deepseek-harness/guide/quickstart)
- [官方 GitHub 仓库](https://github.com/deepseek-ai/deepseek-harness)
- [CLI npm 发布包](https://registry.npmjs.org/@deepseek-ai%2fdsh/0.2.2-rc.5)

## 项目目录结构

下列路径以 Git 项目根为例。上游基础组合按功能发现已有文件，只有使用相关功能时才需要创建对应文件。`.env` 的读取基准是启动目录，图中假设从项目根启动。

```text
<project>/
├── AGENTS.md
├── CLAUDE.md
├── AGENTS.local.md
├── CLAUDE.local.md
├── .env
├── .dsh/
│   └── skills/
│       ├── <name>/
│       │   └── SKILL.md
│       └── <name>.md
├── .agents/
│   └── skills/
│       ├── <name>/
│       │   └── SKILL.md
│       └── <name>.md
└── <subdir>/
    ├── AGENTS.md
    ├── CLAUDE.md
    ├── AGENTS.local.md
    └── CLAUDE.local.md
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `AGENTS.md`、`CLAUDE.md` | 仓库级基础指令。两个文件都存在时，加载器读取两个候选并折叠同组重复内容。 | [工作区指令](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.zh.md) |
| `AGENTS.local.md`、`CLAUDE.local.md` | 项目根的本地补充指令，排在同目录的基础指令之后。 | [工作区指令](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.zh.md) |
| `<subdir>/AGENTS.md`、`<subdir>/CLAUDE.md` | 更具体的目录级基础指令。 | [工作区指令](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.zh.md) |
| `<subdir>/AGENTS.local.md`、`<subdir>/CLAUDE.local.md` | 子目录级的本地补充指令。 | [工作区指令](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.zh.md) |
| `.env` | DSH 启动目录中的凭据后备文件。 | [本地凭据存储](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/credentials/credentials-local/README.zh.md) |
| `.dsh/skills/<name>/SKILL.md`、`.dsh/skills/<name>.md` | DSH 专用项目技能。支持目录包或平铺 Markdown 文件。资源可放在目录包中，由技能正文引用。 | [技能文件系统提供方](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.zh.md) |
| `.agents/skills/<name>/SKILL.md`、`.agents/skills/<name>.md` | 共享项目技能。目录包与平铺格式均可用。 | [技能子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.zh.md#本地发现优先级) |

## 用户目录结构

`<DSH_HOME>` 默认为 `~/.dsh`，`<agentsHome>` 默认为 `~/.agents`，分别可由 `DSH_HOME` 和 `DSH_AGENTS_HOME` 指定。profile 是 DSH 的运行配置，名称示例有 `web`、`headless`、`acp` 和 Desktop 的 `desktop`。两棵用户目录树独立于 Git 仓库。

```text
<DSH_HOME>/
├── AGENTS.md
├── .env
├── .credentials.yaml
├── cordis.patch.yml
├── profiles/
│   └── <profile>/
│       ├── package.json
│       ├── cordis.patch.yml
│       └── node_modules/
├── skills/
│   ├── <name>/
│   │   └── SKILL.md
│   └── <name>.md
├── sessions/
│   └── <cwd-key>/
│       └── <session-id>/
│           └── session.vN.jsonl.zstd
├── attachments/
│   └── v1/
└── cache/
    └── attachments/
        └── request-images/

<agentsHome>/
├── AGENTS.md
└── skills/
    ├── <name>/
    │   └── SKILL.md
    └── <name>.md
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `<DSH_HOME>/AGENTS.md` | DSH 用户级全局指令。 | [工作区指令](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.zh.md) |
| `<DSH_HOME>/.env`、`<DSH_HOME>/.credentials.yaml` | 用户级凭据后备文件和 DSH 管理的本机凭据文件。 | [本地凭据存储](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/credentials/credentials-local/README.zh.md) |
| `<DSH_HOME>/cordis.patch.yml` | 所有 profile 共用的本机 Cordis 配置覆盖层。 | [CLI profile 文档](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/README.zh.md#profiles) |
| `<DSH_HOME>/profiles/<profile>/package.json` | 记录 profile 清单 `dsh.profile`、组合包顺序及外部插件依赖。 | [CLI profile 文档](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/README.zh.md#profiles) |
| `<DSH_HOME>/profiles/<profile>/cordis.patch.yml` | 单个 profile 的本机配置覆盖层，可承载该 profile 的插件设置。 | [CLI profile 文档](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/README.zh.md#profiles) |
| `<DSH_HOME>/profiles/<profile>/node_modules/` | 由包管理器安装到 profile 的树外插件。 | [CLI profile 文档](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/README.zh.md#profiles) |
| `<DSH_HOME>/skills/<name>/SKILL.md`、`<DSH_HOME>/skills/<name>.md` | DSH 用户级技能。 | [技能子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.zh.md#本地发现优先级) |
| `<DSH_HOME>/sessions/<cwd-key>/<session-id>/session.vN.jsonl.zstd` | 基础组合使用的会话事件存储。后端以规范化后的工作目录分组，无工作目录时使用 `_no-cwd/`。目录编码、文件代际和压缩属于实现细节。早期文件名可能没有 `vN`，禁用压缩时为 `.jsonl`。 | [基础组合](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/bundle/base/cordis.patch.yml) · [会话后端](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/session/session-persistence-jsonl/README.zh.md) |
| `<DSH_HOME>/attachments/v1/` | 本地持久附件存储，内部按内容寻址。 | [附件本地存储](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/attachment/attachment-local/README.zh.md) |
| `<DSH_HOME>/cache/attachments/request-images/` | 生成的模型请求图片缓存，属于运行时实现细节。 | [附件本地存储](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/attachment/attachment-local/README.zh.md) |
| `<agentsHome>/AGENTS.md` | 共享用户级全局指令，在 DSH 用户全局指令之后加载。 | [工作区指令](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.zh.md) |
| `<agentsHome>/skills/<name>/SKILL.md`、`<agentsHome>/skills/<name>.md` | 共享用户级技能。 | [技能子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.zh.md#本地发现优先级) |

## 发现与加载规则

1. **指令。** 从会话工作目录向上找到最近的 `.git` 作为项目根。找不到默认根标记时，以会话工作目录为根。首次请求先加载用户级指令，再由项目根向会话工作目录加载每一级适用的指令。同一目录先读基础候选，再读本地补充候选。进入更深目录的受支持文件操作可发现新指令。profile 可调整候选名、根标记和预算。 [工作区指令](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.zh.md)
2. **技能。** 同一文件系统提供方的顺序为项目 `.dsh/skills/`、项目 `.agents/skills/`、配置的自定义目录、用户 DSH 技能、用户共享技能、配置的随包技能。没有 Git 根时使用当前工作目录。扫描技能根的直属文件和目录包。注册表跨插件作用域时由更近的作用域获得重名优先权。 [技能子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.zh.md)
3. **profile 与 MCP。** CLI 依次叠加组合包、profile 的 patch、用户 home 的 patch 和 `--patch` 指定的覆盖层。Web 和 Desktop profile 通过设置界面或 MCP 管理器的 `config.servers` 配置服务。单个 profile 的持久覆盖写在 `<DSH_HOME>/profiles/<profile>/cordis.patch.yml`，全局持久覆盖写在 `<DSH_HOME>/cordis.patch.yml`，单次 CLI 启动可用 `--patch`。插件也可以注册 MCP 服务，单个智能体预设还可挂载独立的 MCP 客户端。 [CLI profile 文档](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/README.zh.md#profiles) · [MCP 管理器](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/mcp/mcp-manager/README.zh.md) · [MCP 指南](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/guide/mcp-memory.zh.md)
4. **凭据。** 本地凭据后端依次查找管理的凭据文件、启动环境、启动目录的 `.env`、DSH home 中的 `.env`。 [本地凭据存储](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/credentials/credentials-local/README.zh.md)
5. **命令和扩展。** 斜杠命令由插件注册，项目技能也可按技能元数据开放用户调用。子智能体行为由 profile 中的智能体预设及相关插件提供。仓库里的 `.agents/references/` 属于按需查阅的团队资料。默认发现范围是项目指令和配置的技能根目录。可在项目指令或技能正文中指向具体参考文件，也可由会话直接读取。 [命令子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/commands.zh.md) · [技能子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.zh.md) · [预设注册表](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/preset/agent-preset-registry/README.zh.md)
6. **Hooks。** 官方仓库提供可选的 Claude Code 和 Codex hooks 桥接插件。启用桥接后，通过插件配置指定现有 `hooks.json`，桥接支持其中的 command 钩子。产品基础组合的项目目录发现规则仍以指令文件和技能目录为准。 [Hooks 协议](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/experimental/hook-protocol/README.zh.md) · [基础组合](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/bundle/base/cordis.patch.yml)

## 版本控制建议

- 提交团队共享的项目指令、技能正文及其依赖资源。跨智能体共用的技能可放在 `.agents/skills/`，DSH 专用技能可放在 `.dsh/skills/`。 [技能子系统](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.zh.md)
- 将含个人偏好的 `*.local.md`、实际 `.env`、凭据、会话、附件和缓存留在本机。团队如果共享 Cordis patch，提交仅含引用或占位值的独立示例文件，由使用者显式启用。 [本地凭据存储](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/credentials/credentials-local/README.zh.md) · [MCP 指南](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/user/guide/mcp-memory.zh.md)

## 核对说明

核对了当前 Desktop 安装内 `@deepseek-ai/dsh` `0.2.2-rc.5` 的 CLI 说明、工作区指令、技能、凭据、本地附件、会话后端和基础组合。当前宿主的 `DSH NEXT` 外壳版本与内置 DSH 核心包版本分别标记，本文采用核心包版本。自定义 profile 或第三方 bundle 可以替换提供方，因此会话存储、凭据、命令及插件配置以实际启用的组合为准。 [CLI npm 发布包](https://registry.npmjs.org/@deepseek-ai%2fdsh/0.2.2-rc.5) · [官方基础组合](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/bundle/base/cordis.patch.yml)
