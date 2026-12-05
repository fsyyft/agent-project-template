# OpenCode 目录结构

适用范围：OpenCode V2 的本地 CLI、终端客户端和服务端项目、用户及会话目录，当前稳定版为 v2.4.6。核对日期：2026-12-08。

## 官方入口

- 产品入口为 [OpenCode 官网](https://opencode.ai/)，当前主文档为 [OpenCode V2 文档](https://opencode.ai/docs/)，配置可用 [官方 JSON Schema](https://opencode.ai/config.json) 校验。
- 当前源码仓库为 [anomalyco/opencode](https://github.com/anomalyco/opencode)，最新稳定发布为 [v2.4.6](https://github.com/anomalyco/opencode/releases/tag/v2.4.6)。旧 `sst/opencode` 的 GitHub 页面重定向至当前仓库。[旧仓库入口](https://github.com/sst/opencode)
- 仍使用 V1 的项目可查阅独立的 [V1 文档](https://opencode.ai/v1/docs/) 和 [V1 迁移指南](https://opencode.ai/docs/migrate-v1/)。

## 项目目录结构

以下各项按需创建。`(...)` 表示候选或扩展名，`<…>` 表示占位符。只共享规则时，提交一个 `AGENTS.md` 即可。配置文件可在工作目录的任意祖先出现，目录以下的规则会随读取和浏览发现。[配置位置](https://opencode.ai/docs/config/#locations) · [规则发现](https://opencode.ai/docs/instructions/#discovery)

```text
<项目目录>/
├── (AGENTS.md / CLAUDE.md)
├── opencode.(json / jsonc)
├── <子目录>/(AGENTS.md / CLAUDE.md)
├── .agents/skills/<ID>/SKILL.md
├── .claude/skills/<ID>/SKILL.md
└── .opencode/
    ├── opencode.(json / jsonc)
    ├── agents/<ID>.md
    ├── commands/<命令>.md
    ├── skills/(<ID>/SKILL.md 或 <ID>.md)
    ├── plugins/<直接脚本或插件包目录>
    └── themes/<主题>.json
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `AGENTS.md` / `CLAUDE.md` | 目录级项目规则，前者为推荐名称，后者为缺省兼容。 | [Instructions](https://opencode.ai/docs/instructions/#scope) |
| `opencode.json` / `opencode.jsonc` | 项目服务端配置，含 `instructions`、`agents`、`commands`、`skills`、`plugins`、`permissions` 和 `mcp` 等。 | [Config](https://opencode.ai/docs/config/) |
| `<子目录>/AGENTS.md` / `<子目录>/CLAUDE.md` | 子树规则。由启动位置的向上查找或会话浏览进入该目录时加载。 | [规则发现](https://opencode.ai/docs/instructions/#discovery) · [兼容回退](https://opencode.ai/docs/instructions/#claudemd-fallback) |
| `.agents/skills/<ID>/SKILL.md` | 兼容的项目技能入口，支持附属脚本和参考资料。 | [技能发现](https://opencode.ai/docs/skills/#discovery) |
| `.claude/skills/<ID>/SKILL.md` | 兼容的项目技能入口，可关闭发现。 | [技能发现](https://opencode.ai/docs/skills/#discovery) · [兼容开关](https://opencode.ai/docs/instructions/#claudemd-fallback) |
| `.opencode/` | 项目配置与资源根，从工作目录向上发现。 | [配置位置](https://opencode.ai/docs/config/#locations) |
| `.opencode/opencode.json` / `.opencode/opencode.jsonc` | 另一项目配置入口，所有发现的 `.opencode/` 配置均在直接配置之后加载。 | [配置位置](https://opencode.ai/docs/config/#locations) |
| `.opencode/agents/<ID>.md` | 文件式代理定义。支持嵌套路径。兼容 `agent/`、`mode/`、`modes/`。 | [Agents](https://opencode.ai/docs/agents/#locations) · [迁移指南](https://opencode.ai/docs/migrate-v1/#agent-files) |
| `.opencode/commands/<命令>.md` | 可复用斜杠提示词模板。支持嵌套路径。兼容 `command/`。 | [Commands](https://opencode.ai/docs/commands/#markdown) |
| `.opencode/skills/<ID>/SKILL.md` 或 `.opencode/skills/<ID>.md` | 技能目录或来源根下的单个 Markdown。兼容 `skill/`。 | [技能发现](https://opencode.ai/docs/skills/#discovery) · [迁移指南](https://opencode.ai/docs/migrate-v1/#skill-files) |
| `.opencode/plugins/<直接脚本或插件包目录>` | 发现直接 `.ts`、`.js` 和直接子插件包目录，承载服务器 hooks 等。兼容 `plugin/`。 | [Plugins](https://opencode.ai/docs/plugins/#discover) · [插件迁移](https://opencode.ai/docs/migrate-v1/#plugins) |
| `.opencode/themes/<主题>.json` | 项目终端主题文件，主题选择记在个人 CLI 设置。 | [Themes](https://opencode.ai/docs/themes/#files) |

## 用户目录结构

树采用本地运行的 XDG 默认路径。`XDG_CONFIG_HOME`、`XDG_DATA_HOME`、`XDG_STATE_HOME`、`XDG_CACHE_HOME` 可改各自根目录。使用远程服务时，服务配置、会话和凭据属于服务所在主机，终端客户端设置属于本机。[XDG 路径源码](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/util/src/global-roots.ts#L4-L18) · [CLI 设置](https://opencode.ai/docs/cli/config/#configuration-file) · [服务文件](https://opencode.ai/docs/troubleshooting/#service-files)

```text
~/.config/opencode/
├── opencode.(json / jsonc)
├── AGENTS.md
├── agents/<ID>.md
├── commands/<命令>.md
├── skills/(<ID>/SKILL.md 或 <ID>.md)
├── plugins/<直接脚本或插件包目录>
├── themes/<主题>.json
├── cli.json
├── tui.json                          # V1 迁移输入
├── service.json
└── project/<项目 ID>/                # 实验性个人项目覆盖层，实现细节
~/.claude/
├── CLAUDE.md
└── skills/<ID>/SKILL.md
~/.agents/skills/<ID>/SKILL.md
~/.opencode/plan/                      # 按需生成，实现细节
~/.local/share/opencode/
├── opencode.db
├── opencode.db-wal
├── opencode.db-shm
├── log/opencode.log
└── snapshot/<项目 ID>/<工作树哈希>/   # 实现细节
~/.local/state/opencode/
├── service.json
└── kv.json                           # V1 迁移输入
~/.cache/opencode/skills/<目录源哈希>/ # 实现细节
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `~/.config/opencode/opencode.json` / `~/.config/opencode/opencode.jsonc` | 跨项目服务端配置，如模型、供应商、权限、MCP 和插件。 | [配置位置](https://opencode.ai/docs/config/#locations) |
| `~/.config/opencode/AGENTS.md` | 全局用户级指令。 | [指令范围](https://opencode.ai/docs/instructions/#scope) |
| `~/.config/opencode/agents/<ID>.md` | 跨项目的文件式代理。 | [Agents](https://opencode.ai/docs/agents/#locations) |
| `~/.config/opencode/commands/<命令>.md` | 跨项目的斜杠命令。 | [Commands](https://opencode.ai/docs/commands/#markdown) |
| `~/.config/opencode/skills/<ID>/SKILL.md` 或 `~/.config/opencode/skills/<ID>.md` | 用户技能和支持文件。 | [技能发现](https://opencode.ai/docs/skills/#discovery) |
| `~/.config/opencode/plugins/<直接脚本或插件包目录>` | 用户全局服务端插件入口。 | [插件发现](https://opencode.ai/docs/plugins/#discover) |
| `~/.config/opencode/themes/<主题>.json` | 用户终端自定义主题。 | [主题文件](https://opencode.ai/docs/themes/#files) |
| `~/.config/opencode/cli.json` | V2 全局终端客户端配置，含快捷键、外观、会话显示和 TUI 插件。 | [CLI 设置](https://opencode.ai/docs/cli/config/#configuration-file) |
| `~/.config/opencode/tui.json` | V1 全局设置，仅在缺少 `cli.json` 时作为迁移输入。 | [CLI 旧设置迁移](https://opencode.ai/docs/cli/config/#legacy-tuijson) |
| `~/.config/opencode/service.json` | 后台服务的私有配置。 | [服务文件](https://opencode.ai/docs/troubleshooting/#service-files) |
| `~/.config/opencode/project/<项目 ID>/` | 启用实验性 `project_overlay` 时，供用户叠加单个项目配置和资源。**实现细节**。 | [覆盖层路径](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/core/src/config/discovery.ts#L60-L68) · [加载源码](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/core/src/config.ts#L409-L424) |
| `~/.claude/CLAUDE.md` | 缺少 OpenCode 全局 `AGENTS.md` 时的兼容用户规则。 | [规则回退](https://opencode.ai/docs/instructions/#claudemd-fallback) |
| `~/.claude/skills/<ID>/SKILL.md` | 用户级兼容技能。 | [技能发现](https://opencode.ai/docs/skills/#discovery) |
| `~/.agents/skills/<ID>/SKILL.md` | 用户级 Agent Skills 共享资源。 | [技能发现](https://opencode.ai/docs/skills/#discovery) |
| `~/.opencode/plan/` | 内建 Plan 代理应用户要求写入计划文件的位置。**实现细节**。 | [Plan 代理源码](https://github.com/anomalyco/opencode/blob/4940003eed63eee4168415c0d3d2e635fd0c8d70/packages/core/src/plugin/plan.ts#L11-L45) |
| `~/.local/share/opencode/opencode.db` | 默认服务端 SQLite 数据库。`OPENCODE_DB` 可改位置。会话、消息、内容片段和凭据表布局属于**实现细节**。 | [服务文件](https://opencode.ai/docs/troubleshooting/#service-files) · [会话表](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/core/src/session/sql.ts#L28-L128) · [凭据表](https://github.com/anomalyco/opencode/blob/4940003eed63eee4168415c0d3d2e635fd0c8d70/packages/core/src/credential/sql.ts) |
| `~/.local/share/opencode/opencode.db-wal` / `~/.local/share/opencode/opencode.db-shm` | SQLite 的 WAL 和共享内存伴随文件，按需出现。**实现细节**。 | [数据库打开源码](https://github.com/anomalyco/opencode/blob/4940003eed63eee4168415c0d3d2e635fd0c8d70/packages/core/src/database/database.ts#L33-L99) |
| `~/.local/share/opencode/log/opencode.log` | 已安装版本的运行日志。 | [日志文档](https://opencode.ai/docs/troubleshooting/#read-logs) |
| `~/.local/share/opencode/snapshot/<项目 ID>/<工作树哈希>/` | 支持撤销或还原的 Git 快照数据，启用且满足条件时生成。**实现细节**。 | [Snapshots](https://opencode.ai/docs/snapshots/) · [快照路径源码](https://github.com/anomalyco/opencode/blob/4940003eed63eee4168415c0d3d2e635fd0c8d70/packages/core/src/snapshot.ts#L89-L115) |
| `~/.local/state/opencode/service.json` | 正在运行的共享服务登记文件。 | [服务文件](https://opencode.ai/docs/troubleshooting/#service-files) |
| `~/.local/state/opencode/kv.json` | V1 已保存偏好，V2 的 CLI 配置迁移输入。 | [CLI 旧设置迁移](https://opencode.ai/docs/cli/config/#legacy-tuijson) |
| `~/.cache/opencode/skills/<目录源哈希>/` | HTTP 技能目录的本地下载缓存。**实现细节**。 | [缓存源码](https://github.com/anomalyco/opencode/blob/4940003eed63eee4168415c0d3d2e635fd0c8d70/packages/core/src/skill/discovery.ts#L100-L125) |

## 发现与加载规则

1. **服务端配置。** 本地文件从低到高依次是用户配置、所有直接 `opencode.json(c)`、所有 `.opencode/opencode.json(c)`、系统目录、macOS MDM。两组项目文件都从文件系统根向当前目录合并，同一位置 `.jsonc` 在 `.json` 后。系统目录是 Linux `/etc/opencode`、macOS `/Library/Application Support/opencode`、Windows `%ProgramData%\opencode`，还发现 agents、commands、skills、plugins。macOS 首选 `/Library/Managed Preferences/<用户>/ai.opencode.managed.plist`，再用同名机器级 plist。系统配置和 MDM 的 `policies` 具有更高的管控优先级，普通 `permissions` 是逐项匹配的工具规则，支持 `allow`、`ask`、`deny`，最后一条匹配规则生效。[配置位置](https://opencode.ai/docs/config/#locations) · [Policies](https://opencode.ai/docs/policies/#precedence) · [Permissions](https://opencode.ai/docs/permissions/)
2. **特殊配置源。** 已查阅实现中，Console 等集成下发配置与远程 `/.well-known/opencode` 在用户文件以下，受管控策略优先。显式文件夹覆盖变量 `OPENCODE_CONFIG_DIR` 改全局配置根，`OPENCODE_CONFIG` 指定的文件位于用户配置和直接项目配置之间。实验性个人项目覆盖层位于各项目 `.opencode` 之后，`OPENCODE_CONFIG_CONTENT` 位于它之后、受管控设置之前。`instructions`、`skills` 和 `plugins` 分层合并，仍须按各资源规则处理同名项。CLI 另读全局 `cli.json`，`OPENCODE_CLI_CONFIG_CONTENT` 叠加其上。V2 的客户端迁移只取全局 V1 `tui.json` 及状态偏好。[配置装配源码](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/core/src/config.ts#L312-L424) · [服务环境变量入口](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/cli/src/server-process.ts#L118-L136) · [全局根源码](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/util/src/global.ts#L63-L80) · [CLI 设置](https://opencode.ai/docs/cli/config/)
3. **规则。** 初始顺序为全局规则，再从会话工作目录向上加载至 home。工作目录在 home 之外时止于项目根，工作目录在项目根范围之外时只加载全局规则。每目录优先 `AGENTS.md`，缺少时回退 `CLAUDE.md`。设置 `OPENCODE_DISABLE_CLAUDE_CODE_PROMPT=1` 跳过所有兼容规则，`OPENCODE_DISABLE_CLAUDE_CODE=1` 还跳过 `.claude` 技能。`OPENCODE_DISABLE_PROJECT_CONFIG=1` 跳过项目检查，保留用户指令。`instructions` 位于发现的上下文指令之后，接收文件、glob、HTTP(S) URL。相对项从会话工作目录向项目根查找，`~/` 依 home 解析。读取文件或列目录会按需注入嵌套规则，会话保留其已注入状态。规则正文会组合进入上下文，冲突须在文件中协调。[Instructions](https://opencode.ai/docs/instructions/)
4. **技能。** V2 按精确、区分大小写的路径 ID 选择技能，`name` 只作展示。目录型取直接父目录名，根下 Markdown 取其文件名。自动发现按低到高为内建、兼容 `.claude`、兼容 `.agents`、用户原生目录、各级项目原生目录，命名撞车时后注册者取胜。项目源在每组由远到近，显式 `skills` 来源按配置优先级与数组顺序参与合并。系统目录也可提供技能。每个来源支持根下单文件或嵌套 `SKILL.md`，发现深度限六级。`description` 决定能否向模型展示，`metadata.opencode/autoinvoke: false` 可取消自动展示，权限及策略决定是否能加载。模型用 `skill` 工具按 ID 按需加载，用户可用 `@<ID>`。显式相对技能目录以 OpenCode 当前工作目录解析。[Skills](https://opencode.ai/docs/skills/) · [技能注册源码](https://github.com/anomalyco/opencode/blob/4940003eed63eee4168415c0d3d2e635fd0c8d70/packages/core/src/config/plugin/skill.ts#L115-L141)
5. **代理与命令。** 代理 Markdown 正文用作 `system`，frontmatter 支持 `mode`（`primary`、`subagent`、`all`）、`description`、`model`、`permissions` 等，显式 `name` 可改路径派生的 ID。JSONC 的 `agents.<ID>` 按同 ID 合并，后层标量覆盖，权限规则追加。`default_agent` 控制新会话的默认主代理。命令的 Markdown 正文是模板，JSONC 用 `commands.<名称>.template`，嵌套文件路径形成带 `/` 的命令名。后加载的同名命令替换旧定义，`$ARGUMENTS`、`$1` 等展开参数。`subagent: true` 可将命令交给后台子会话。模板内 `!` 加反引号的 shell 片段在提交提示词前运行，位于代理工具权限流程之外。[Agents](https://opencode.ai/docs/agents/) · [Commands](https://opencode.ai/docs/commands/)
6. **插件与 hooks。** `plugins` 接受包名、固定版本或本地插件目录。配置中相对插件路径以声明它的配置文件目录为基准。自动发现的插件可以是直接脚本或直接子包。服务器插件在 `Plugin.define({ id, setup })` 的 `setup` 注册 hooks，可返回清理函数。事件入口包括 `ctx.session.hook("prompt" / "context" / "compaction", ...)`、`ctx.permission.hook("evaluate", ...)`、`ctx.shell.hook("create.before", ...)` 与 `ctx.tool.hook("execute.before" / "execute.after", ...)`。项目自定义 hooks 通过插件 API 提供，无须创建 `hooks/`。V1 插件需移植入口、hooks 和导出后才能在 V2 运行。TUI 专用插件由 `cli.json` 管理。[Plugins](https://opencode.ai/docs/plugins/) · [服务器插件 hooks](https://opencode.ai/docs/build/plugins/server/#hooks) · [插件迁移](https://opencode.ai/docs/build/plugins/migrate-v1/)
7. **MCP。** 原生 V2 使用配置文件内 `mcp.servers.<名称>`，无须创建单独的 MCP 文件。高优先级的同名定义替换整个服务器对象。`type: "local"` 使用 stdio，配置 `command` 数组及可选 `cwd`、`environment`。`type: "remote"` 使用 Streamable HTTP，配置 `url`、`headers` 和可选 OAuth。`disabled: true` 保留定义并阻止连接。`mcp.timeout` 可设默认 `startup`、`catalog`、`execution`，同名超时由服务器条目覆盖。默认启用 Code Mode。可用 `{env:NAME}`、`{file:路径}` 引用凭据，OAuth 凭据由服务端记录在项目配置之外。使用 `/mcps` 或 `opencode mcp list` 查看状态。[MCP Servers](https://opencode.ai/docs/mcp-servers/) · [变量替换](https://opencode.ai/docs/config/#variables) · [OAuth 存储实现](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/core/src/mcp/oauth.ts#L318-L362)
8. **会话及诊断。** 会话由当前使用的服务保存到 SQLite。`opencode debug paths` 和 `opencode debug paths db` 可核对本地有效路径。使用 `opencode session list` 查看会话，`opencode session export <ID> --sanitize` 导出前脱敏。项目树里的规则、代理和命令是输入，业务仓库通常无须预建会话存储目录。[CLI Commands](https://opencode.ai/docs/cli/commands/) · [会话表源码](https://github.com/anomalyco/opencode/blob/v2.4.6/packages/core/src/session/sql.ts#L28-L128)

## 版本控制建议

- 提交团队共享的 `AGENTS.md`、最小项目 `opencode.jsonc`、代理与命令 Markdown、完整技能目录及需要共享的主题。直接配置与 `.opencode/` 中配置择一作为常规入口，避免同一配置项跨入口重复定义。跨工具共享技能可放 `.agents/skills/`，保持唯一、可移植的 ID。[配置位置](https://opencode.ai/docs/config/#locations) · [Instructions](https://opencode.ai/docs/instructions/) · [技能 ID](https://opencode.ai/docs/skills/#ids)
- MCP、带 shell 片段的命令及插件按可执行代码评审。可共享去除秘密的项目 MCP 定义，令牌和本机路径用变量或个人配置提供。插件用固定版本或完整提交可保持团队安装一致，管理端强制限制通过 `policies` 表达。[变量替换](https://opencode.ai/docs/config/#variables) · [命令 shell 片段](https://opencode.ai/docs/commands/#shell) · [插件版本](https://opencode.ai/docs/plugins/#manage) · [Policies](https://opencode.ai/docs/policies/)
- 将登录凭据、数据库及伴随文件、日志、会话导出、个人客户端设置、服务登记、快照和缓存留在本地。如果通过环境变量改到工作树内，将实际运行产物路径加到 Git 忽略规则。会话导出经脱敏后仍应人工核对内容再分享。[服务文件](https://opencode.ai/docs/troubleshooting/#service-files) · [CLI Commands](https://opencode.ai/docs/cli/commands/)

## 核对说明

V2 继续读取许多 V1 服务端配置，原生 V2 写法应按所用版本选择。下表为迁移时最容易混用的入口与字段。[V1 迁移指南](https://opencode.ai/docs/migrate-v1/)

| 项目 | V1 | 原生 V2 | 来源 |
| --- | --- | --- | --- |
| MCP | `mcp.<名称>`，`enabled`，数值 `timeout`，OAuth 使用 `clientId` 等驼峰字段。 | `mcp.servers.<名称>`，反向布尔值 `disabled`，按用途区分超时，OAuth 使用 `client_id` 等下划线字段。 | [MCP 迁移](https://opencode.ai/docs/migrate-v1/#mcp-servers) |
| 权限 | `permission` 对象按工具和效果组织，另有 `tools` 开关。访问项目外目录默认询问。 | `permissions` 为有序的 `action`、`resource`、`effect` 数组，原 `bash`、`task` 分别成为 `shell`、`subagent` 动作。`external_directory` 默认允许。 | [权限迁移](https://opencode.ai/docs/migrate-v1/#permissions-and-tools) |
| 代理、命令、技能目录 | `.opencode/` 下可用 `agent/`、`command/`、`skill/` 等单数目录，代理也可放 `mode/` 或 `modes/`。 | 新定义优先用 `agents/`、`commands/`、`skills/`，仍发现旧目录。V1 `mode/` 或 `modes/` 移至 `agents/` 时补 `mode: primary`。 | [代理、命令和技能文件迁移](https://opencode.ai/docs/migrate-v1/#agent-files) |
| 插件与 hooks | `plugin`，支持包和选项元组，插件目录可用 `plugin/`。 | `plugins`，选项用 `{ package, options }`，优先用 `plugins/`，仍发现 `plugin/`。V1 插件代码需移植到 V2 API。 | [插件迁移](https://opencode.ai/docs/migrate-v1/#plugins) |
| 终端设置 | 分层 `tui.json(c)`。 | 单一全局 `cli.json`，首次迁移仅使用全局旧文件 `tui.json` 和状态偏好。 | [终端配置迁移](https://opencode.ai/docs/migrate-v1/#terminal-client-configuration) |

以 OpenCode V2 官方网页正文、v2.4.6 标签源码和 `dev` 的 `4940003eed63eee4168415c0d3d2e635fd0c8d70` 源码交叉核对。V1 迁移指南用于确认尚可发现的目录和字段。具名 SQLite 表、缓存路径、快照路径、计划路径和实验性覆盖层按所引源码版本理解。此次核对采用文档及源码阅读。[V2 文档](https://opencode.ai/docs/) · [V1 迁移指南](https://opencode.ai/docs/migrate-v1/) · [v2.4.6 源码](https://github.com/anomalyco/opencode/tree/v2.4.6) · [核对提交](https://github.com/anomalyco/opencode/tree/4940003eed63eee4168415c0d3d2e635fd0c8d70)
