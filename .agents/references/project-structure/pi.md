# Pi 目录结构

适用范围：Earendil Pi 终端编码代理 `pi` 及其项目、用户和本机会话目录，当前稳定版为 v1.8.0。核对日期：2026-12-08。

## 官方入口

- 产品与发行信息见 [Pi 官网](https://pi.dev/) 和 [Pi v1.8.0](https://github.com/earendil-works/pi/releases/tag/v1.8.0)。
- 文档入口为 [Pi Documentation](https://docs.pi.dev/latest)，正文源码位于 [coding-agent/docs](https://github.com/earendil-works/pi/tree/main/packages/coding-agent/docs)。
- 当前仓库为 [earendil-works/pi](https://github.com/earendil-works/pi)，当前 npm 包为 `@earendil-works/pi-coding-agent`。旧 `badlogic/pi-mono` 的 GitHub 页面重定向至同一仓库，Pi 1.0 官方公告也指向新地址。[旧仓库入口](https://github.com/badlogic/pi-mono) · [Pi 1.0 发布公告](https://earendil.com/posts/pi-1-0/) · [npm 包元数据](https://registry.npmjs.org/@earendil-works%2fpi-coding-agent/latest)

## 项目目录结构

树以 Pi 当前工作目录为起点。`(...)` 表示同组候选或扩展名，`<…>` 表示占位符。只添加实际使用的文件即可，单独创建空 `.pi/` 目录没有必要。[配置](https://docs.pi.dev/latest/configuration) · [项目可信资源](https://docs.pi.dev/latest/security#resources-protected-by-project-trust)

```text
<工作目录>/
├── (AGENTS.override.md / AGENTS.md / AGENTS.MD / CLAUDE.md / CLAUDE.MD)
├── .agents/
│   └── skills/<名称>/SKILL.md
└── .pi/
    ├── settings.json
    ├── mcp.json
    ├── SYSTEM.md
    ├── APPEND_SYSTEM.md
    ├── extensions/<入口或包目录>
    ├── skills/<名称>/SKILL.md
    ├── prompts/<命令>.md
    ├── themes/<主题>.json
    ├── npm/                      # 实现细节，项目包安装产物
    └── git/                      # 实现细节，项目 Git 包检出
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `AGENTS.override.md` / `AGENTS.md` / `AGENTS.MD` / `CLAUDE.md` / `CLAUDE.MD` | 目录级上下文指令，同目录取首个可读候选。仓库默认优先维护 `AGENTS.md`。 | [配置](https://docs.pi.dev/latest/configuration#context-files) · [加载源码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/resource-loader.ts#L214-L232) |
| `.agents/` | 通用 Agent Skills 目录的父级，Pi 在这里查找 `skills/`。 | [Skills](https://docs.pi.dev/latest/skills#add-it-to-pi) |
| `.agents/skills/<名称>/SKILL.md` | 兼容 Agent Skills 的项目入口，可放配套脚本和参考文件。向上发现同名目录。 | [Skills](https://docs.pi.dev/latest/skills#add-it-to-pi) · [项目可信资源](https://docs.pi.dev/latest/security#resources-protected-by-project-trust) |
| `.pi/` | 当前工作目录的 Pi 项目配置根。 | [配置](https://docs.pi.dev/latest/configuration) |
| `.pi/settings.json` | 项目设置、资源路径和 `packages` 声明。 | [Settings](https://docs.pi.dev/latest/settings) · [Pi Packages](https://docs.pi.dev/latest/packages#install-and-manage-packages) |
| `.pi/mcp.json` | 本项目的原生 MCP 服务声明。 | [MCP Servers](https://docs.pi.dev/latest/mcp#configure-servers) |
| `.pi/SYSTEM.md` | 替代默认系统提示词，可信项目文件优先于同名用户文件。 | [配置](https://docs.pi.dev/latest/configuration) |
| `.pi/APPEND_SYSTEM.md` | 追加系统提示词，可信项目文件优先于同名用户文件。 | [配置](https://docs.pi.dev/latest/configuration) |
| `.pi/extensions/<入口或包目录>` | 自动发现的可执行扩展，可注册工具、斜杠命令和事件处理器。 | [Extensions](https://docs.pi.dev/latest/extensions) |
| `.pi/skills/<名称>/SKILL.md` | Pi 原生项目技能目录，支持分组嵌套和技能配套文件。 | [Skills](https://docs.pi.dev/latest/skills) |
| `.pi/prompts/<命令>.md` | 可复用提示词模板，文件名映射为 `/<命令>`。 | [Prompt Templates](https://docs.pi.dev/latest/prompt-templates) |
| `.pi/themes/<主题>.json` | 项目自定义终端主题。 | [Themes](https://docs.pi.dev/latest/themes) |
| `.pi/npm/` | 项目级 npm 包的安装根，按需生成。**实现细节**。 | [安装路径源码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/package-manager.ts#L2325-L2373) |
| `.pi/git/` | 项目级 Git 包的检出根，按需生成。**实现细节**。 | [检出路径源码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/package-manager.ts#L2403-L2427) |

## 用户目录结构

默认 `<agent-dir>` 是 `~/.pi/agent/`。CLI `--agent-dir` 优先于 `PI_CODING_AGENT_DIR`，SDK 可指定 `agentDir`。运行产物按功能需要生成。[配置](https://docs.pi.dev/latest/configuration#agent-directory) · [CLI](https://docs.pi.dev/latest/cli)

```text
~/.pi/agent/                     # <agent-dir>
├── settings.json
├── keybindings.json
├── models.json
├── auth.json
├── trust.json
├── mcp.json
├── mcp-auth.json
├── mcp.log(.1)
├── (AGENTS.override.md / AGENTS.md / AGENTS.MD / CLAUDE.md / CLAUDE.MD)
├── SYSTEM.md
├── APPEND_SYSTEM.md
├── extensions/<入口或包目录>
├── skills/<名称>/SKILL.md
├── prompts/<命令>.md
├── themes/<主题>.json
├── sessions/<编码后的工作目录>/<时间戳>_<会话 ID>.jsonl
├── tmp/extensions/
├── npm/                         # 实现细节，用户 npm 包安装产物
└── git/                         # 实现细节，用户 Git 包检出
~/.agents/skills/<名称>/SKILL.md   # 独立的用户兼容入口
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `<agent-dir>/settings.json` | 个人默认模型、工具、交互、终端、压缩、包与资源设置。 | [Settings](https://docs.pi.dev/latest/settings) |
| `<agent-dir>/keybindings.json` | TUI 和应用快捷键。 | [Keybindings](https://docs.pi.dev/latest/keybindings) |
| `<agent-dir>/models.json` | 自定义供应商、兼容端点、模型及覆盖。 | [Models Configuration](https://docs.pi.dev/latest/models-configuration) |
| `<agent-dir>/auth.json` | 保存 API 密钥与模型供应商 OAuth 凭据。 | [配置](https://docs.pi.dev/latest/configuration#agent-directory) |
| `<agent-dir>/trust.json` | 以规范化路径记录项目可信决定。 | [项目可信判定](https://docs.pi.dev/latest/security#how-pi-chooses-a-trust-decision) |
| `<agent-dir>/mcp.json` | 用户全局 MCP 服务声明。 | [MCP 配置](https://docs.pi.dev/latest/mcp#configure-servers) |
| `<agent-dir>/mcp-auth.json` | MCP OAuth 登录凭据，按服务器名称和 URL 识别。 | [MCP OAuth](https://docs.pi.dev/latest/mcp#authenticate-with-oauth) |
| `<agent-dir>/mcp.log` / `<agent-dir>/mcp.log.1` | MCP 服务器日志与轮转文件，运行时按需生成。 | [MCP 连接诊断](https://docs.pi.dev/latest/mcp#diagnose-connection-problems) |
| `<agent-dir>/AGENTS.override.md` / `<agent-dir>/AGENTS.md` / `<agent-dir>/AGENTS.MD` / `<agent-dir>/CLAUDE.md` / `<agent-dir>/CLAUDE.MD` | 跨项目用户指令，同目录取首个可读候选。 | [配置](https://docs.pi.dev/latest/configuration#context-files) · [加载源码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/resource-loader.ts#L214-L232) |
| `<agent-dir>/SYSTEM.md` | 默认系统提示词的用户替代文本。 | [配置](https://docs.pi.dev/latest/configuration#agent-directory) |
| `<agent-dir>/APPEND_SYSTEM.md` | 用户系统提示词追加文本。 | [配置](https://docs.pi.dev/latest/configuration#agent-directory) |
| `<agent-dir>/extensions/<入口或包目录>` | 跨项目启用的扩展。 | [Extensions](https://docs.pi.dev/latest/extensions) |
| `<agent-dir>/skills/<名称>/SKILL.md` | 跨项目技能。 | [Skills](https://docs.pi.dev/latest/skills) |
| `<agent-dir>/prompts/<命令>.md` | 跨项目斜杠提示词模板。 | [Prompt Templates](https://docs.pi.dev/latest/prompt-templates) |
| `<agent-dir>/themes/<主题>.json` | 个人主题。 | [Themes](https://docs.pi.dev/latest/themes) |
| `<agent-dir>/sessions/<编码后的工作目录>/<时间戳>_<会话 ID>.jsonl` | 按工作目录归组的会话记录。单个 JSONL 保存一棵可分支的追加式会话树。目录编码和文件名属于**实现细节**。 | [会话存储](https://docs.pi.dev/latest/sessions#control-session-storage) · [文件格式](https://docs.pi.dev/latest/session-format) · [目录编码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/session-manager.ts#L590-L596) · [文件命名](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/session-manager.ts#L1094-L1101) |
| `<agent-dir>/tmp/extensions/` | `-e` 临时包的缓存，启动与 `/reload` 时按来源和固定版本检查。 | [Pi Packages](https://docs.pi.dev/latest/packages#install-and-manage-packages) |
| `<agent-dir>/npm/` | 用户级 Pi npm 包的托管安装根，按需生成。**实现细节**。 | [安装路径源码](https://github.com/earendil-works/pi/blob/v1.8.0/packages/coding-agent/src/core/package-manager.ts#L2320-L2329) |
| `<agent-dir>/git/` | 用户级 Git 包的检出根。**实现细节**。 | [检出路径源码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/package-manager.ts#L2403-L2427) |
| `~/.agents/skills/<名称>/SKILL.md` | Agent Skills 共享的用户入口，独立于 `<agent-dir>`。 | [Skills](https://docs.pi.dev/latest/skills#add-it-to-pi) |

## 发现与加载规则

1. **配置和工作目录。** Pi 从当前工作目录读 `.pi/settings.json`。通过信任判定后，项目设置覆盖用户同名值，嵌套对象递归合并，`packages` 与资源列表按各自规则合并。`extensions`、`skills`、`prompts`、`themes` 的相对路径分别以其来源的 `<agent-dir>` 或工作目录下的 `.pi/` 为基准。`defaultProjectTrust` 等部分设置限用户级。可用 `/reload` 刷新编辑后的设置、指令和资源。[Settings](https://docs.pi.dev/latest/settings) · [设置合并源码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/settings-manager.ts#L125-L160)
2. **上下文指令与系统提示词。** 同一目录依次尝试 `AGENTS.override.md`、`AGENTS.md`、`AGENTS.MD`、`CLAUDE.md`、`CLAUDE.MD`。先加载用户指令，再按远到近合并工作目录的各级祖先及其自身，向上可达文件系统根。`AGENTS.override.md` 只替换本目录候选，使用 `--no-context-files` 可跳过上下文文件发现。若链接工作树嵌在主检出目录下，且工作树根选中了可读指令文件，Pi 会跳过主检出根同文件名的指令，避免同一仓库范围重复加入。这个特例属于**实现细节**。可信项目的 `SYSTEM.md` 与 `APPEND_SYSTEM.md` 分别替代对应的用户文件，二者各自承担替换和追加职责。[配置](https://docs.pi.dev/latest/configuration#context-files) · [CLI](https://docs.pi.dev/latest/cli) · [指令顺序与链接工作树源码](https://github.com/earendil-works/pi/blob/v1.8.0/packages/coding-agent/src/core/resource-loader.ts#L235-L303)
3. **可信范围。** `.pi/` 下列出的配置和资源、祖先中的项目 `.agents/skills/` 均受项目可信判定约束。`--approve` 或 `--no-approve` 优先，其次是首个给出明确决定的用户或命令行扩展 `project_trust` 钩子，然后是最近祖先的已保存决定，最后回退用户 `defaultProjectTrust`（默认 `ask`）。非交互模式下 `ask` 会跳过受保护资源。普通上下文指令仍会加载，项目 `sessionDir` 也会在信任判定前参与定位。工具和扩展继承 Pi 进程的系统权限，可信判定只控制项目资源加载。[安全指南](https://docs.pi.dev/latest/security#understand-project-trust)
4. **Skills。** Pi 递归发现 `SKILL.md`，也接受部分独立 Markdown 技能。祖先 `.agents/skills/` 搜到仓库根为止，存在仓库根时包含该根。启动时只向模型提供可用技能的名称、描述和路径，按需读取正文。`/skill:<名称>` 可显式调用。前置元数据用 `name` 和 `description`，`disable-model-invocation: true` 限制为显式入口。同名技能首个获胜并告警。在已核对源码中，资源优先级从高到低为项目显式路径、项目自动发现、用户显式路径、用户自动发现、包资源。自动发现时同范围内 `.pi` 的技能先于 `.agents`。具体排序属于**实现细节**。[Skills](https://docs.pi.dev/latest/skills) · [排序源码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/package-manager.ts#L251-L268) · [自动发现源码](https://github.com/earendil-works/pi/blob/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent/src/core/package-manager.ts#L2690-L2806)
5. **Agents、命令和 hooks。** Pi 本体无内建子代理和自动扫描的 `agents/`、`commands/` 或 `hooks/` 约定。常规 `prompts/` 只自动发现直接 `.md` 子文件，支持 `$1`、`$@` 等参数，设置或包可选嵌套文件。扩展用 `pi.registerCommand()` 注册可执行斜杠命令，同名扩展命令可先接管输入。扩展入口可用直接 `.ts`、`.js`、下级目录 `index.ts`、`index.js` 或带 `pi.extensions` 的包清单。`pi.on()` 订阅 `project_trust`、`session_start`、`before_agent_start`、`tool_call`、`tool_result`、`session_shutdown` 等事件。子代理由扩展或包实现，具体配套目录由相应扩展定义。[Pi 官网](https://pi.dev/) · [Prompt Templates](https://docs.pi.dev/latest/prompt-templates) · [Extensions](https://docs.pi.dev/latest/extensions)
6. **Pi 包。** `packages` 可引用 npm、Git 或本地资源。个人安装写用户配置，`pi install --local` 写项目配置。包通常提供扩展、技能、模板或主题，也可用 `package.json` 的 `pi` 字段明确资源路径。按 npm 包名、去除 ref 的 Git 仓库地址或解析后的本地绝对路径识别同包，项目声明通常替代用户声明，项目 `autoload: false` 的条目用作对用户包的过滤增量。[Pi Packages](https://docs.pi.dev/latest/packages)
7. **MCP。** Pi 1.0 起内建 MCP，使用 `mcp.json` 的 `mcpServers`。可信项目的完整同名定义替换用户定义。项目条目省略 `command`、`url`、`type` 时可仅覆盖 `enabled`、`exposure`、`toolExposure`，沿用用户连接参数。stdio 用 `command`、`args`、`env`、`cwd`，远端用 Streamable HTTP 的 `url`、`headers`、`oauth`，支持 `${NAME}` 环境变量。引用供应商现有凭据的 `auth` 限用户级。默认通过 Codemode 暴露工具，也可选 `deferred`、`direct` 或 `hidden`。`--no-mcp` 可禁用一次，注册 `/mcp` 的第三方扩展可接管内建会话 MCP。[Pi 1.0 公告](https://earendil.com/posts/pi-1-0/) · [MCP Servers](https://docs.pi.dev/latest/mcp)
8. **会话。** 存储位置从高到低为 `--session-dir`、`PI_CODING_AGENT_SESSION_DIR`、`sessionDir`、按工作目录分组的默认位置。`sessionDir` 的相对路径按工作目录解析。`--no-session` 创建仅在本次进程有效的会话。`/export` 可导出 HTML 或 JSONL，`/share` 会向共享服务上传会话。[Settings](https://docs.pi.dev/latest/settings#sessions-and-context) · [会话存储与分享](https://docs.pi.dev/latest/sessions#control-session-storage)

## 版本控制建议

- 团队共享的目录级规则优先放仓库或适当子目录的 `AGENTS.md`。按需提交可移植的 `.pi/settings.json`、项目系统提示词、主题、模板及完整技能目录。项目相对资源路径以 `.pi/` 为基准，个人绝对路径和机器专属偏好留在用户配置。[配置](https://docs.pi.dev/latest/configuration) · [资源设置](https://docs.pi.dev/latest/settings#resources)
- 将 `.pi/extensions/`、项目包声明和启动 MCP 的项目 `mcp.json` 作为可执行代码评审。包引用优先固定版本或提交，项目 MCP 配置只保留团队所需服务和环境变量引用。MCP 的 `env`、`headers` 也支持执行整段 `!command` 来取值，项目评审应检查这类值。[安全指南](https://docs.pi.dev/latest/security) · [Pi Packages](https://docs.pi.dev/latest/packages) · [MCP 配置规则](https://docs.pi.dev/latest/mcp#configuration-rules)
- 将 `auth.json`、`mcp-auth.json`、`trust.json`、日志、会话及其导出、包检出和安装缓存保留在个人环境。若团队把会话目录设在仓库内，可将该实际路径加入 Git 忽略规则。保留团队手写的 `.pi/` 配置和资源供评审。[MCP OAuth](https://docs.pi.dev/latest/mcp#authenticate-with-oauth) · [项目可信判定](https://docs.pi.dev/latest/security#how-pi-chooses-a-trust-decision) · [会话存储](https://docs.pi.dev/latest/sessions#control-session-storage)

## 核对说明

以 Pi 官方站点与文档正文为准，交叉核对 v1.8.0 随附文档及 `main` 的 `0e971d1d6448327c2533f40e13220f0675b7ae88` 源码。默认目录编码、资源精确排序和安装布局按所引提交理解。此次核对采用文档及源码阅读。[Pi Documentation](https://docs.pi.dev/latest) · [v1.8.0 随附文档](https://github.com/earendil-works/pi/tree/v1.8.0/packages/coding-agent/docs) · [核对源码](https://github.com/earendil-works/pi/tree/0e971d1d6448327c2533f40e13220f0675b7ae88/packages/coding-agent)
