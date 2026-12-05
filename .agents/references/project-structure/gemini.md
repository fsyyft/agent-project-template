# Gemini CLI 目录结构

适用范围：Google Gemini CLI，本地终端为主，包含系统级配置与本地会话产物。核对日期：2026-12-08。

## 官方入口

- 产品与文档：[Gemini CLI](https://geminicli.com/) · [官方文档](https://geminicli.com/docs/) · [配置参考](https://geminicli.com/docs/reference/configuration/)
- 仓库与版本：[google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) · [稳定版 v0.72.1](https://github.com/google-gemini/gemini-cli/releases/tag/v0.72.1) · [设置 JSON Schema](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/schemas/settings.schema.json)
- 产品官网标明，免费层和 Google One 用户自 2026-06-18 起转用 Antigravity CLI。本文目录适用于 Gemini CLI。 [官方文档](https://geminicli.com/docs/)

## 项目目录结构

树中的 `<项目根>` 指 CLI 选定的工作区目录，默认是启动时的当前目录。项目设置和 Skills 从该目录下解析。`GEMINI.md` 另有向祖先目录查找的规则，因此从 Git 仓库的子目录启动时，可能读到 Git 根的 `GEMINI.md`，同时从子目录解析项目设置和 Skills。 [CLI 工作目录](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/config.ts#L663-L674) · [项目路径源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L344-L361) · [上下文层级](https://geminicli.com/docs/cli/gemini-md/#understand-the-context-hierarchy)

```text
<项目根>/
├── GEMINI.md
├── <子目录>/GEMINI.md
├── .geminiignore
├── .env
├── .agents/skills/<名称>/SKILL.md
└── .gemini/
    ├── settings.json
    ├── .env
    ├── system.md
    ├── sandbox-macos-custom.sb
    ├── sandbox.Dockerfile
    ├── skills/<名称>/SKILL.md
    ├── agents/<名称>.md
    ├── commands/[<命名空间>/]<名称>.toml
    ├── hooks/<脚本>
    └── policies/<规则>.toml
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `GEMINI.md` | 全项目上下文，默认文件名 | [项目上下文](https://geminicli.com/docs/cli/gemini-md/) |
| `<子目录>/GEMINI.md` | 工具访问该目录或其中的文件时按需发现的上下文 | [上下文层级](https://geminicli.com/docs/cli/gemini-md/#understand-the-context-hierarchy) |
| `.geminiignore` | 让支持此机制的工具跳过匹配项，例如 `@` 文件引用。语法接近 `.gitignore` | [忽略文件](https://geminicli.com/docs/cli/gemini-ignore/) |
| `.env` | 通用环境变量文件，受信任状态及本地环境加载选项约束 | [配置参考](https://geminicli.com/docs/reference/configuration/#environment-variables-and-env-files) · [加载器](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/settings.ts#L617-L653) |
| `.agents/skills/<名称>/SKILL.md` | 项目级通用 Skill 入口，同层同名时优先于 `.gemini/skills/` | [Skill 发现顺序](https://geminicli.com/docs/cli/skills/#discovery-tiers) |
| `.gemini/settings.json` | 项目 JSON 设置。可定义 `context`、`hooks`、`mcpServers`、`agents.overrides`、沙箱等 | [配置参考](https://geminicli.com/docs/reference/configuration/#settings-files) |
| `.gemini/.env` | Gemini 专用环境变量文件。同一目录内优先于通用 `.env`，由受信任的工作区启用 | [环境加载器](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/settings.ts#L617-L653) |
| `.gemini/system.md` | `GEMINI_SYSTEM_MD=1` 或 `true` 时加载的默认系统提示覆盖文件。也可用该变量指定路径 | [系统提示覆盖](https://geminicli.com/docs/cli/system-prompt/) |
| `.gemini/sandbox-macos-custom.sb` | 自定义 macOS Seatbelt 沙箱配置文件示例 | [沙箱](https://geminicli.com/docs/cli/sandbox/) · [配置参考](https://geminicli.com/docs/reference/configuration/#the-gemini-directory-in-your-project) |
| `.gemini/sandbox.Dockerfile` | 自定义容器沙箱镜像的 Dockerfile | [沙箱](https://geminicli.com/docs/cli/sandbox/) · [配置参考](https://geminicli.com/docs/reference/configuration/#the-gemini-directory-in-your-project) |
| `.gemini/skills/<名称>/SKILL.md` | Gemini 项目级 Skill 入口。一个目录对应一个 Skill，可附带脚本、参考文档和资源 | [Agent Skills](https://geminicli.com/docs/cli/skills/) · [创建 Skills](https://geminicli.com/docs/cli/creating-skills/) |
| `.gemini/agents/<名称>.md` | 项目子代理定义，Markdown 加 YAML frontmatter，可定义本地或远程 A2A 代理 | [子代理](https://geminicli.com/docs/core/subagents/#agent-definition-files) · [远程子代理](https://geminicli.com/docs/core/remote-agents/) |
| `.gemini/commands/[<命名空间>/]<名称>.toml` | 项目自定义斜杠命令，允许多层子目录 | [自定义命令](https://geminicli.com/docs/cli/custom-commands/) |
| `.gemini/hooks/<脚本>` | 项目 hook 脚本的示例位置。实际入口是 `settings.json` 中的 `hooks`，脚本路径由 `command` 指定 | [Hooks 配置](https://geminicli.com/docs/hooks/#configuration) |
| `.gemini/policies/<规则>.toml` | 工作区策略预留位置，v0.72.1 默认禁用该层 | [策略引擎](https://geminicli.com/docs/reference/policy-engine/#policy-locations) · [稳定版开关源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/policy.ts#L38-L49) |

以上按功能创建实际要用的文件和目录。只使用默认设置时无需预建项目 `.gemini/`、`.agents/`、`hooks/` 或 `policies/`。项目目录中的 `.agents/skills/` 是发现入口。 [配置参考](https://geminicli.com/docs/reference/configuration/#settings-files) · [Skill 发现位置](https://geminicli.com/docs/cli/skills/#discovery-tiers)

## 用户目录结构

```text
~/
├── .env
├── .agents/skills/<名称>/SKILL.md
└── .gemini/
    ├── settings.json
    ├── GEMINI.md
    ├── .env
    ├── trustedFolders.json
    ├── keybindings.json
    ├── skills/<名称>/SKILL.md
    ├── agents/<名称>.md
    ├── commands/[<命名空间>/]<名称>.toml
    ├── policies/<规则>.toml
    ├── extensions/<扩展>/gemini-extension.json
    ├── oauth_creds.json
    ├── mcp-oauth-tokens.json
    ├── a2a-oauth-tokens.json
    ├── projects.json
    ├── history/<项目ID>/
    └── tmp/<项目ID>/
        ├── chats/session-*.jsonl
        ├── chats/<父会话ID>/<子会话ID>.jsonl
        ├── shell_history
        ├── checkpoints/
        ├── memory/
        └── <会话ID>/{plans,tracker,tasks}/
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `~/.env`、`~/.gemini/.env` | 用户级环境文件回退位置。受信任时先尝试 Gemini 专用文件 | [环境加载器](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/settings.ts#L617-L653) |
| `~/.agents/skills/<名称>/SKILL.md`、`~/.gemini/skills/<名称>/SKILL.md` | 两个个人 Skill 位置。同层同名时前者优先 | [Skill 发现顺序](https://geminicli.com/docs/cli/skills/#discovery-tiers) |
| `~/.gemini/settings.json` | 所有项目的个人设置，含用户级 MCP、hooks 及模型配置 | [配置参考](https://geminicli.com/docs/reference/configuration/#settings-files) |
| `~/.gemini/GEMINI.md` | 所有项目的个人上下文 | [上下文层级](https://geminicli.com/docs/cli/gemini-md/#understand-the-context-hierarchy) |
| `~/.gemini/trustedFolders.json` | 本机目录信任决定，路径可覆盖 | [受信任目录](https://geminicli.com/docs/cli/trusted-folders/) |
| `~/.gemini/keybindings.json` | 自定义键位，路径由稳定版源码确认 | [键位参考](https://geminicli.com/docs/reference/keyboard-shortcuts/) · [存储源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L150-L159) |
| `~/.gemini/agents/<名称>.md` | 跨项目的个人子代理定义 | [子代理](https://geminicli.com/docs/core/subagents/#agent-definition-files) |
| `~/.gemini/commands/[<命名空间>/]<名称>.toml` | 跨项目复用的自定义命令 | [自定义命令](https://geminicli.com/docs/cli/custom-commands/#file-locations-and-precedence) |
| `~/.gemini/policies/<规则>.toml` | 用户级工具策略，可定义许可、拒绝和询问规则 | [策略引擎](https://geminicli.com/docs/reference/policy-engine/#policy-locations) |
| `~/.gemini/extensions/<扩展>/gemini-extension.json` | 已安装扩展的清单，可附带上下文、命令、hooks、Skills、子代理、策略和 MCP | [扩展格式](https://geminicli.com/docs/extensions/reference/#extension-format) |
| `~/.gemini/oauth_creds.json`、`~/.gemini/mcp-oauth-tokens.json`、`~/.gemini/a2a-oauth-tokens.json` | 认证敏感文件，分别为 Google 登录凭据和 MCP/A2A OAuth 本地状态。实现细节 | [存储源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L22-L76) · [登录凭据路径](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L255-L257) · [MCP Token 管理](https://geminicli.com/docs/tools/mcp-server/#token-management) |
| `~/.gemini/projects.json` | 项目路径与短标识登记。实现细节 | [项目存储初始化](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L267-L323) |
| `~/.gemini/history/<项目ID>/`、`~/.gemini/tmp/<项目ID>/checkpoints/` | 启用检查点后保存影子 Git 快照及恢复元数据。目录命名属实现细节 | [检查点](https://geminicli.com/docs/cli/checkpointing/) · [存储源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L311-L365) |
| `~/.gemini/tmp/<项目ID>/chats/session-*.jsonl`、`~/.gemini/tmp/<项目ID>/chats/<父会话ID>/<子会话ID>.jsonl` | 本地对话记录，父会话与子代理记录分层保存，旧 `.json` 记录可在续接时迁移。文件布局属实现细节 | [会话管理](https://geminicli.com/docs/cli/tutorials/session-management/) · [记录源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/services/chatRecordingService.ts#L738-L840) |
| `~/.gemini/tmp/<项目ID>/shell_history` | Gemini CLI 内嵌 shell 的项目历史 | [Shell 历史](https://geminicli.com/docs/reference/configuration/#shell-history) · [存储源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L476-L483) |
| `~/.gemini/tmp/<项目ID>/memory/` | 项目私有记忆及实验性 Auto Memory 相关状态，具体布局属实现细节 | [Auto Memory](https://geminicli.com/docs/cli/auto-memory/) · [存储源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L326-L342) |
| `~/.gemini/tmp/<项目ID>/<会话ID>/{plans,tracker,tasks}/` | 按会话分组的计划、跟踪与任务路径。无会话 ID 时源码提供项目级路径，计划位置可配置。实现细节 | [存储源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L372-L411) |

运行目录由 CLI 和相应功能按需创建。macOS Seatbelt 沙箱下，v0.72.1 的运行状态根切换为 `~/.cache/.gemini`，配置根仍是 `~/.gemini`。容器沙箱的运行目录行为也由启动器和挂载决定。 [运行目录源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L82-L107)

## 发现与加载规则

- **设置和环境变量。** 单值从低到高为内建默认、系统默认、用户、受信任项目、系统强制设置，以及对应功能支持的环境变量和命令行参数。结构化键按各自策略合并。Linux 系统根为 `/etc/gemini-cli/`，macOS 为 `/Library/Application Support/GeminiCli/`，Windows 为 `C:\ProgramData\gemini-cli\`，两份系统文件分别是 `system-defaults.json` 和 `settings.json`，可分别用 `GEMINI_CLI_SYSTEM_DEFAULTS_PATH`、`GEMINI_CLI_SYSTEM_SETTINGS_PATH` 改址。设置字符串支持 `$VAR`、`${VAR}`、`${VAR:-DEFAULT}`。v0.72.1 自动查找环境文件时逐层向上，在同层优先尝试 `.gemini/.env`，一般保留 shell 已定义的变量。 [配置层级](https://geminicli.com/docs/reference/configuration/#configuration-layers) · [合并源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/settings.ts#L268-L290) · [环境加载源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/settings.ts#L617-L786)
- **上下文和忽略规则。** CLI 拼接个人上下文、工作区及祖先目录上下文，并在工具访问时向受信任的根按需查找更细的上下文。`context.fileName` 接受字符串或数组，可显式加入 `AGENTS.md`。Markdown 可用 `@./相对路径.md` 引入可访问的文件，`/memory show` 和 `/memory reload` 分别查看及重扫。`.geminiignore` 影响支持它的工具，更新后重启会话生效。 [上下文层级](https://geminicli.com/docs/cli/gemini-md/) · [导入处理器](https://geminicli.com/docs/reference/memport/) · [忽略文件](https://geminicli.com/docs/cli/gemini-ignore/)
- **工具策略。** TOML 策略由最高优先级的匹配规则决定，稳定版层级从高到低为管理员、用户、工作区、扩展、内建，其中工作区目录加载被关闭。`policyPaths` 和 `--policy` 可显式追加用户层策略。管理员可在系统根的 `policies/` 管理策略，标准目录含策略时补充管理员路径会被忽略。 [策略引擎](https://geminicli.com/docs/reference/policy-engine/) · [策略实现](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/policy/config.ts#L89-L94) · [禁用开关](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/policy.ts#L38-L49)
- **Skills。** 同名 Skill 从高到低为工作区、用户、扩展、内建。同层 `.agents/skills/` 优先于 `.gemini/skills/`。两类工作区 Skill 只在工作区受信任时加载。启动时读取启用项的名称和描述，激活时才加入正文与资源。可用 `/skills list` 和 `/skills reload` 检查发现结果。 [Agent Skills](https://geminicli.com/docs/cli/skills/) · [信任及优先级源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/skills/skillManager.ts#L71-L98)
- **子代理。** `name` 和 `description` 为必填，正文作为系统提示。可配 `tools`、`model`、执行上限及 `agents.overrides`。本地代理的内联 MCP 在稳定标签的 Markdown frontmatter 用 `mcp_servers`，远程 A2A 定义用 `kind: remote` 与 `agent_card_url` 或 `agent_card_json`。稳定版实现只扫描代理目录直接子文件，跳过 `_` 前缀，按内建、项目、用户、活跃扩展注册，本地代理以 `name` 为键，后注册的启用项可覆盖。受信任的项目远程代理仍可能需确认。 [子代理](https://geminicli.com/docs/core/subagents/) · [远程子代理](https://geminicli.com/docs/core/remote-agents/) · [frontmatter 源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/agents/agentLoader.ts#L92-L116) · [扫描源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/agents/agentLoader.ts#L640-L670) · [注册顺序](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/agents/registry.ts#L161-L280) · [同名注册](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/agents/registry.ts#L381-L405)
- **命令。** TOML 的 `prompt` 必填，`description` 可选。`commands/git/review.toml` 暴露 `/git:review`，项目同名优先于用户，冲突的扩展命令以扩展名称区分。`{{args}}` 注入参数，`@{...}` 注入文件内容，`!{...}` 会请求确认后执行 shell。改动后用 `/commands reload`。 [自定义命令](https://geminicli.com/docs/cli/custom-commands/) · [扩展冲突规则](https://geminicli.com/docs/extensions/reference/#conflict-resolution)
- **Hooks。** 官方 Hooks 指南给出的层级从高到低为项目、用户、系统、扩展，各层的事件定义可合并。`hooks` 按 `BeforeTool`、`AfterTool`、`SessionStart`、`SessionEnd` 等事件配置，可加 `matcher`，命令类型为 `command`，超时单位为毫秒。项目 hook 的名称或命令变化会触发重新识别与警告。 [Hooks 配置](https://geminicli.com/docs/hooks/#configuration) · [Hooks 参考](https://geminicli.com/docs/hooks/reference/) · [指纹与风险](https://geminicli.com/docs/hooks/#security-and-risks)
- **MCP。** 项目和用户配置均使用 `settings.json` 的顶层 `mcpServers`，扩展清单也能提供服务器。`command` 对应 stdio，`url` 对应 SSE，`httpUrl` 对应 Streamable HTTP。`mcp.allowed`、`mcp.excluded` 管理服务器范围，`includeTools`、`excludeTools` 管理单服务器工具，排除优先。目录信任的受限模式阻止 MCP 连接和自定义 TOML 命令。 [MCP 配置](https://geminicli.com/docs/tools/mcp-server/#how-to-set-up-your-mcp-server) · [扩展参考](https://geminicli.com/docs/extensions/reference/#gemini-extensionjson) · [受信任目录](https://geminicli.com/docs/cli/trusted-folders/#why-trust-matters-the-impact-of-an-untrusted-workspace)
- **会话与保留。** 可使用 `--list-sessions`、`--resume`、`/resume` 查看或续接。配置参考列出 `general.sessionRetention` 默认启用、默认最大年龄 `30d`，还可配 `maxCount`。检查点默认关闭，需启用 `general.checkpointing.enabled`。 [会话管理](https://geminicli.com/docs/cli/tutorials/session-management/) · [保留设置](https://geminicli.com/docs/reference/configuration/#general) · [检查点](https://geminicli.com/docs/cli/checkpointing/)

## 版本控制建议

- 提交团队共同维护的 `GEMINI.md`、按路径生效的上下文、`.geminiignore`、共享 Skills、子代理和自定义命令。项目 `settings.json` 只放可迁移的团队默认值，MCP 地址与变量引用应在同一提交中说明所需环境。 [项目上下文](https://geminicli.com/docs/cli/gemini-md/) · [配置参考](https://geminicli.com/docs/reference/configuration/#settings-files) · [Agent Skills](https://geminicli.com/docs/cli/skills/)
- 将共享 hooks 及其脚本作为可执行代码审查。清查命令的 `!{...}`、Skill 脚本和 MCP 启动命令，避免提交含凭据的 `.env`、授权状态、个人绝对路径、会话记录、检查点和私有记忆。需要共享变量名时可提供脱敏示例文件。 [Hooks 风险](https://geminicli.com/docs/hooks/#security-and-risks) · [命令执行](https://geminicli.com/docs/cli/custom-commands/) · [MCP Token 管理](https://geminicli.com/docs/tools/mcp-server/#token-management) · [Auto Memory 与隐私](https://geminicli.com/docs/cli/auto-memory/)

## 核对说明

- 对照官网正文、v0.72.1 标签下的文档与加载源码。工作区策略以该标签默认禁用的代码为准。文档中的 `<project_hash>` 是部分历史路径的写法，稳定标签源码以项目短标识组织并迁移旧路径。 [稳定版](https://github.com/google-gemini/gemini-cli/releases/tag/v0.72.1) · [策略开关](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/policy.ts#L38-L49) · [存储迁移](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/config/storage.ts#L267-L324)
- 子代理网页的内联 MCP 示例写作 `mcpServers`，v0.72.1 严格 frontmatter schema 接受 `mcp_servers`。环境文件的搜索边界与非信任目录下的过滤按稳定源码描述，源码在受限状态下仍可从通用 `.env` 读取经清理的认证白名单变量。以上为文档和源码核对，未进行本地安装或执行验证。 [子代理网页](https://geminicli.com/docs/core/subagents/#configuration-schema) · [frontmatter 源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/core/src/agents/agentLoader.ts#L92-L116) · [环境加载源码](https://github.com/google-gemini/gemini-cli/blob/v0.72.1/packages/cli/src/config/settings.ts#L617-L786)
