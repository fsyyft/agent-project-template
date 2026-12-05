# GitHub Copilot CLI 目录结构

适用范围：GitHub Copilot CLI 本地终端，涉及同名路径时补充 VS Code 与 Copilot 云端代理的差异。核对日期：2026-12-08。

## 官方入口

- 产品与文档：[GitHub Copilot](https://github.com/features/copilot) · [Copilot CLI 产品说明](https://docs.github.com/en/copilot/concepts/copilot-surfaces/copilot-cli) · [CLI 定制指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/overview)
- 仓库与参考：[github/copilot-cli](https://github.com/github/copilot-cli) · [稳定版 v1.0.122](https://github.com/github/copilot-cli/releases/tag/v1.0.122) · [CLI 命令参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) · [CLI 配置目录参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference)

## 项目目录结构

```text
<仓库根>/
├── AGENTS.md
├── CLAUDE.md
├── GEMINI.md
├── .mcp.json
├── .agents/skills/<名称>/SKILL.md
├── .claude/
│   ├── CLAUDE.md
│   ├── rules/**/*.md
│   ├── agents/**/*.{agent.md,md}
│   ├── skills/<名称>/SKILL.md
│   ├── commands/<名称>.md
│   ├── settings.json
│   └── settings.local.json
└── .github/
    ├── copilot-instructions.md
    ├── instructions/**/*.instructions.md
    ├── agents/**/*.{agent.md,md}
    ├── skills/<名称>/SKILL.md
    ├── hooks/<名称>.json
    ├── copilot/settings.json
    ├── copilot/settings.local.json
    ├── allowed_models.txt
    ├── mcp.json
    ├── lsp.json
    └── prompts/<名称>.prompt.md  [VS Code 等 IDE]
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `AGENTS.md`、`CLAUDE.md`、`GEMINI.md` | CLI 可合并的代理指令文件，可在仓库内按目录配置。不同文件的发现范围见下节 | [CLI 指令指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) |
| `.mcp.json` | 当前目录到 Git 根之间可发现的 MCP，有同目录优先级，常用于个人检出 | [项目 MCP](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers#adding-per-repository-mcp-servers) |
| `.agents/skills/<名称>/SKILL.md` | 项目通用 Skill 目录 | [Skill 发现位置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#skill-locations) |
| `.claude/CLAUDE.md`、`.claude/rules/**/*.md` | 兼容的代理指令和范围规则。规则 frontmatter 可用 `paths` 或 `applyTo` | [CLI 指令指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) · [指令路径参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#custom-instructions-locations) |
| `.claude/agents/**/*.{agent.md,md}` | 兼容的项目代理目录，同 ID 时低于 `.github/agents/` | [代理发现位置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#custom-agent-locations) |
| `.claude/skills/<名称>/SKILL.md` | 兼容的项目 Skill 目录 | [Skill 发现位置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#skill-locations) |
| `.claude/commands/<名称>.md` | CLI 支持的 Markdown 命令文件，作为简化 Skill，斜杠命令名取自文件名 | [Commands 参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#commands-alternative-skill-format) |
| `.claude/settings.json`、`.claude/settings.local.json` | 读取跨工具设置的受支持子集，包括 `hooks`、`disableAllHooks`、`enabledPlugins`、`extraKnownMarketplaces`、`companyAnnouncements` | [设置范围](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#configuration-file-settings) |
| `.github/copilot-instructions.md` | 仓库通用指令，CLI 和其他若干 Copilot 界面均支持 | [CLI 指令指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) · [跨端支持](https://docs.github.com/en/copilot/reference/custom-instructions-support) |
| `.github/instructions/**/*.instructions.md` | 按职责拆分的 Markdown 指令。可用 `applyTo` glob 约束目标文件 | [CLI 指令指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) |
| `.github/agents/**/*.{agent.md,md}` | 项目自定义代理。共享时可选 `.agent.md` 以便跨端识别 | [CLI 自定义代理](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli) · [代理配置参考](https://docs.github.com/en/copilot/reference/custom-agents-configuration) |
| `.github/skills/<名称>/SKILL.md` | 本地 CLI 中优先级最高的标准项目 Skill，每个 Skill 可带资源和脚本 | [Skill 发现位置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#skill-locations) · [创建 Skill](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-skills) |
| `.github/hooks/<名称>.json` | 仓库根的一组生命周期 hooks，独立文件使用 `version: 1` | [CLI hooks](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/use-hooks) · [Hooks 参考](https://docs.github.com/en/copilot/reference/hooks-reference#hooks-locations) |
| `.github/copilot/settings.json`、`.github/copilot/settings.local.json` | 共享仓库设置和个人仓库覆盖。支持的键受限，例如 `model`、`disabledSkills`、`hooks` | [仓库设置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#repository-settings-githubcopilotsettingsjson) · [设置保存范围](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/change-settings#choosing-where-to-save-a-setting) |
| `.github/allowed_models.txt` | 仓库内建模型白名单，须有 `fallback:`，自带 API key 的 BYOK 模型不受该文件限制 | [仓库模型白名单](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#repository-level-models-allowlist-githuballowed_modelstxt) |
| `.github/mcp.json` | 适合提交的共享 CLI MCP 配置，在工作目录向上至 Git 根查找 | [项目 MCP](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers#adding-per-repository-mcp-servers) |
| `.github/lsp.json` | 仓库 LSP 定义，依赖本机对应语言服务器 | [LSP 指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/add-lsp-servers#configuring-the-language-server) · [官方仓库 README](https://github.com/github/copilot-cli/blob/v1.0.122/README.md#configuring-lsp-servers) |
| `.github/prompts/<名称>.prompt.md` | VS Code 等 IDE 的可复用提示模板。CLI 的对应机制见 `.claude/commands/` 和 Skills | [Prompt files](https://docs.github.com/en/copilot/concepts/prompting-and-context/prompt-files) · [界面支持矩阵](https://docs.github.com/en/copilot/reference/customization-cheat-sheet#ide-and-surface-support) |

按需创建所选功能的目录即可。树中的 `.claude/`、`.agents/` 与 `.github/` 各自对应独立发现路径。 [CLI 定制指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/overview) · [CLI 命令参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference)

## 用户目录结构

```text
~/
├── .agents/skills/<名称>/SKILL.md
└── .copilot/                         [可用 COPILOT_HOME 改址]
    ├── settings.json
    ├── copilot-instructions.md
    ├── instructions/**/*.instructions.md
    ├── agents/**/*.{agent.md,md}
    ├── skills/<名称>/SKILL.md
    ├── hooks/<名称>.json
    ├── extensions/
    ├── mcp-config.json
    ├── lsp-config.json
    ├── providers.json
    ├── config.json
    ├── permissions-config.json
    ├── mcp-oauth-config/
    ├── mcp-secrets/
    ├── installed-plugins/
    ├── plugin-data/
    ├── ide/
    ├── logs/
    ├── command-history-state/
    ├── session-state/<会话ID>/events.jsonl
    └── session-store.db
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `~/.copilot/settings.json` | 用户主设置文件，支持 JSONC。`/settings` 和 `copilot config` 默认操作这层 | [用户设置参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#settingsjson) |
| `~/.copilot/copilot-instructions.md`、`~/.copilot/instructions/**/*.instructions.md` | 个人通用指令和模块化指令，可跨仓库复用 | [CLI 指令指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) |
| `~/.copilot/agents/**/*.{agent.md,md}` | 自定义代理。同 ID 时个人定义优先 | [CLI 自定义代理](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/create-custom-agents-for-cli) |
| `~/.agents/skills/<名称>/SKILL.md`、`~/.copilot/skills/<名称>/SKILL.md` | 两类个人 Skills，个人同名时 `.copilot` 路径优先 | [Skill 发现位置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#skill-locations) |
| `~/.copilot/hooks/<名称>.json` | 用户级 hook 配置文件。也可在用户 `settings.json` 的 `hooks` 中内联 | [Hooks 参考](https://docs.github.com/en/copilot/reference/hooks-reference#hooks-locations) |
| `~/.copilot/extensions/` | 用户编写的 CLI 扩展，加载受 `extensions.enabled`、信任和权限控制 | [扩展目录](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#extensions) |
| `~/.copilot/mcp-config.json` | 个人 MCP 配置，顶层为 `mcpServers`，`/mcp add` 可写入 | [加入 MCP](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers) |
| `~/.copilot/lsp-config.json` | 全项目共用的语言服务器定义 | [LSP 指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/set-up-copilot-cli/add-lsp-servers#configuring-the-language-server) |
| `~/.copilot/providers.json` | BYOK 提供方与模型表，可用 `COPILOT_PROVIDERS_CONFIG` 指定路径 | [BYOK 配置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#providersjson) |
| `~/.copilot/config.json`、`~/.copilot/permissions-config.json` | CLI 管理的应用与信任状态，以及按项目保存的工具、路径权限。实现细节 | [自动管理文件](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#automatically-managed-files) |
| `~/.copilot/mcp-oauth-config/`、`~/.copilot/mcp-secrets/` | 系统钥匙串存储不可用时的 OAuth 和 MCP 秘密回退数据。实现细节 | [MCP OAuth 状态](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#mcp-oauth-config) · [MCP 秘密](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#mcp-secrets) |
| `~/.copilot/installed-plugins/`、`~/.copilot/plugin-data/`、`~/.copilot/ide/` | 已安装插件、插件持久数据、IDE 集成锁文件及状态。实现细节 | [自动管理文件](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#automatically-managed-files) |
| `~/.copilot/logs/`、`~/.copilot/command-history-state/` | CLI 和扩展日志、交互命令历史。实现细节 | [日志](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#logs) · [命令历史](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#command-history-state) |
| `~/.copilot/session-state/<会话ID>/events.jsonl` | 会话事件记录。同目录也可保存计划、检查点和跟踪文件。具体落盘布局属实现细节 | [会话目录](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#session-state) |
| `~/.copilot/session-store.db` | 跨会话的本地 SQLite 索引及查询数据。实现细节 | [会话数据库](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#session-storedb) · [会话数据](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/session-data) |

CLI 按需创建运行目录和自动管理文件，个人指令等自定义目录按功能创建。`COPILOT_HOME` 替换配置与状态根，`--config-dir` 已弃用。缓存有独立位置，macOS 为 `~/Library/Caches/copilot`，Linux 为 `$XDG_CACHE_HOME/copilot` 或 `~/.cache/copilot`，Windows 为 `%LOCALAPPDATA%/copilot`，统一可用 `COPILOT_CACHE_HOME` 覆盖。 [改址与缓存](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#changing-the-location-of-the-configuration-directory) · [命令选项](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#command-line-options)

## 发现与加载规则

- **设置。** 一般从低到高为内建默认、MDM、用户、仓库、仓库本地、环境变量、命令行。`deniedUrls`、`disabledMcpServers`、`disabledSkills` 按集合加严，仓库只支持部分键。模型、推理强度与上下文级别的仓库覆盖要求信任。管理员的权限旁路禁用、沙箱限制和受管定制限制有单独的强制合并规则。`config.json` 管理应用状态，用户设置须写在 `settings.json`。 [配置优先级](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#configuration-file-settings) · [仓库支持键](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#repository-settings-githubcopilotsettingsjson) · [稳定版变更记录](https://github.com/github/copilot-cli/blob/v1.0.122/changelog.md)
- **指令。** 指南所称标准位置包括 Git 根、当前目录、两者之间的目录，以及正在处理文件路径中的目录。`.github/instructions/**/*.instructions.md` 跳过 Git 根与当前目录之间的中间目录，带 `applyTo` 的规则匹配时才注入。适用的指令内容合并，官方没有给出通用覆盖顺序，部分完全相同的内容会去重。`COPILOT_CUSTOM_INSTRUCTIONS_DIRS` 接受逗号分隔的附加目录，`/instructions` 查看或切换。`.github/copilot-instructions.md`、`AGENTS.md` 和 `CLAUDE.md` 的 `@相对路径` 支持递归引用，限制在仓库或本地指令目录内。 [CLI 指令指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) · [`.claude/rules` 兼容](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#custom-instructions-locations)
- **Skills 和命令。** 同名项目 Skill 优先级为 `.github/skills/`、`.agents/skills/`、`.claude/skills/`、继承的父级 `.github/skills/`，后接两个个人目录、插件和额外目录等。`COPILOT_SKILLS_DIRS` 接受逗号分隔的额外目录。每个 Skill 有 `SKILL.md`，通常含 `name`、`description`，可由代理选择或用 `/名称` 调用，修改后可 `/skills reload`。`.claude/commands/<名称>.md` 可作简单斜杠命令，和 Skill 同名时 Skill 优先。`.github/prompts/*.prompt.md` 的支持以 IDE 矩阵为准。 [Skills 与 Commands 参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#skills-reference) · [界面支持矩阵](https://docs.github.com/en/copilot/reference/customization-cheat-sheet#ide-and-surface-support)
- **自定义代理。** `description` 必填，`name` 用于显示，ID 由文件名生成，子目录层级用 `--` 拼入 ID。优先级从高到低为个人、项目 `.github/agents/`、项目 `.claude/agents/`、通过 `--add-dir` 等添加的目录、插件、组织或企业代理。项目两类路径各自从当前目录向 Git 根查找，类内近者优先。可用 `/agent` 或 `--agent` 选择，匹配同 ID 取最高优先级。通过委派运行的子代理默认不接收仓库指令，可用 `include-custom-instructions: true` 启用。CLI 支持 YAML `mcp-servers`，VS Code 的同名 agent 文件使用其自身 MCP 配置。 [CLI 代理参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#custom-agents-reference) · [跨端代理字段](https://docs.github.com/en/copilot/reference/custom-agents-configuration)
- **Hooks。** CLI 同一事件的配置按管理员策略、用户、项目、插件组合执行。仓库独立文件位于 Git 根的 `.github/hooks/`，在受信任仓库中本地启动即可加载未提交的配置。管理员独立文件位于 Linux/macOS 的 `/etc/github-copilot/policy.d/` 或 Windows 的 `C:\ProgramData\GitHub\Copilot\policy.d\`，Windows 也有注册表来源。系统策略 hooks 可在沙箱外运行，且不受 `disableAllHooks` 影响。云端仓库 hooks 用相同 `.github/hooks/*.json`，需进入默认分支，事件只支持子集，执行在云端临时 Linux 沙箱。VS Code 支持同名目录，事件及格式按其文档。 [Hooks 参考](https://docs.github.com/en/copilot/reference/hooks-reference) · [CLI 使用说明](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/use-hooks) · [云端 hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks) · [VS Code hooks](https://code.visualstudio.com/docs/copilot/customization/hooks)
- **MCP。** 同名配置从高到低为 `--additional-mcp-config`、插件、受信任的工作区配置、用户配置。在工作区中，越靠近当前目录越优先，同目录 `.mcp.json` 高于 `.github/mcp.json`。项目文件支持 `mcpServers` 包装或直接按服务器名组织。`copilot -p` 在已信任目录会加载项目配置，未信任时默认跳过。可通过 `GITHUB_COPILOT_PROMPT_MODE_WORKSPACE_MCP=true` 显式启用非交互模式的工作区 MCP。VS Code 的 `.vscode/mcp.json` 使用 `servers`，CLI 需要迁移到其识别的项目文件。云端代理共享 MCP 的入口是 GitHub.com 仓库设置，也支持适用的代理定义或插件。 [MCP 加载优先级](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#mcp-server-loading-priority) · [项目 MCP、信任及 VS Code 迁移](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers#adding-per-repository-mcp-servers) · [云端 MCP](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/configure-mcp-servers)
- **插件。** 独立插件项目使用自己的 `plugin.json`，默认项目目录之外另行按插件加载。Agent Plugins 1.0 在插件根使用 `skills/<名称>/SKILL.md`、`mcp.json`，Copilot 专属代理与 hooks 分别放在 `com.github.copilot/agents/` 和 `com.github.copilot/hooks/hooks.json`。旧格式可通过清单配置路径。仓库设置的 `enabledPlugins` 与 `extraKnownMarketplaces` 也可由云端读取。 [创建插件](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/plugins-creating#plugin-structure) · [仓库插件设置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#repository-settings-githubcopilotsettingsjson)
- **会话。** `--continue` 优先找当前仓库和分支最近的会话，`--resume` 或 `/resume` 可选择历史。按官方指南，CLI 会话默认同步到个人 GitHub 账户，受 `remoteExport` 和组织策略控制。直接删除 `session-state/` 中的会话目录只删除本地文件，同步副本与本地 SQLite 索引仍须分别考虑。 [会话管理](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/chronicle) · [会话数据与同步](https://docs.github.com/en/copilot/concepts/security-governance-and-network-settings/session-data)

## 版本控制建议

- 提交团队指令、共享代理、Skills、命令、经过审查的 hooks 及依赖脚本。团队默认设置用 `.github/copilot/settings.json`，共享 MCP 用 `.github/mcp.json` 并保留凭据变量引用，团队 LSP 定义用 `.github/lsp.json`。云端需要的 hooks 和共享代理按各自指南合入默认分支。 [仓库设置](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/change-settings#choosing-where-to-save-a-setting) · [项目 MCP](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-mcp-servers#adding-per-repository-mcp-servers) · [云端 hooks](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/use-hooks) · [云端代理](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/create-custom-agents)
- 将 `.github/copilot/settings.local.json`、个人 `.claude/settings.local.json` 和仅供当前检出使用的 `.mcp.json` 排除在提交之外。认证状态、权限决定、OAuth 数据、含密钥的 BYOK 设置、会话、日志和缓存留在个人环境。 [仓库本地设置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#local-settings-githubcopilotsettingslocaljson) · [自动管理文件](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#automatically-managed-files) · [认证凭据存放](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#copilot-login-options)

## 核对说明

- 核对 GitHub Docs 的 CLI 专用正文，以及 v1.0.122 的 README、发行说明和公开仓库内容。该发行仓库公开 README、更新日志、安装器及容器脚本，CLI 主体加载器没有出现在标签树中。文中内部会话、权限、日志及缓存路径来自官方配置目录参考，证据类型为官方文档，未在本机安装执行。 [v1.0.122 标签树](https://github.com/github/copilot-cli/tree/v1.0.122) · [更新日志](https://github.com/github/copilot-cli/blob/v1.0.122/changelog.md) · [配置目录](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference)
- 发现范围以 CLI 专用指南为主，并结合命令参考补齐 `.claude/rules/`、`.claude/agents/` 和 `.claude/commands/`。跨端矩阵另用于标明 IDE 的 prompt 文件和云端 hooks、MCP 差异。代理同 ID 的优先级以 CLI 命令参考为准。 [指令指南](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) · [CLI 命令参考](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference) · [跨端定制参考](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)
