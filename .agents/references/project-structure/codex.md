# Codex 目录结构

适用范围：OpenAI Codex 本地 CLI 的仓库配置、个人配置和会话数据，涉及 IDE 与桌面端时仅说明相关差异。核对日期：2026-12-08。

## 官方入口

- [OpenAI Codex 产品页](https://openai.com/codex/)
- [Codex CLI 官方文档](https://learn.chatgpt.com/docs/codex/cli) · [配置基础](https://learn.chatgpt.com/docs/config-file/config-basic) · [配置字段参考](https://learn.chatgpt.com/docs/config-file/config-reference)
- [OpenAI 官方源码仓库](https://github.com/openai/codex) · [稳定发布 rust-v0.174.0](https://github.com/openai/codex/releases/tag/rust-v0.174.0)

## 项目目录结构

树示范仓库根的常用入口。只维护存在需求的文件及父目录，整个 `.codex/` 或 `.agents/` 都可省略。单独的 `hooks.json` 可被发现，无须为它配空的 `config.toml`。子目录也可独立放指令、配置层或技能，发现范围见下节。[配置基础](https://learn.chatgpt.com/docs/config-file/config-basic) · [Hooks 查找位置](https://learn.chatgpt.com/docs/hooks#where-codex-looks-for-hooks) · [本地技能来源](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

```text
./
├── AGENTS.md
├── AGENTS.override.md
├── .agents/
│   └── skills/<技能>/
│       ├── SKILL.md
│       ├── agents/openai.yaml
│       ├── scripts/
│       ├── references/
│       └── assets/
└── .codex/
    ├── config.toml
    ├── agents/<子智能体>.toml
    ├── rules/<规则>.rules
    ├── hooks.json
    ├── hooks/<脚本>
    └── skills/<技能>/SKILL.md
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `./AGENTS.md` | 仓库或子目录的自然语言指令，适合协作约定、本地构建和测试入口。 | [项目指令](https://learn.chatgpt.com/docs/agent-configuration/agents-md) |
| `./AGENTS.override.md` | 同目录的优先指令文件，适合有意替换该级 `AGENTS.md`。 | [指令发现](https://learn.chatgpt.com/docs/agent-configuration/agents-md#how-codex-discovers-guidance) |
| `./.agents/skills/<技能>/SKILL.md` | 文档推荐的项目级技能入口。每技能一个目录，必填 frontmatter `name` 与 `description`。 | [创建技能](https://learn.chatgpt.com/docs/build-skills#create-a-skill) · [本地技能来源](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) |
| `./.agents/skills/<技能>/agents/openai.yaml` | 可选的技能界面元数据、调用策略和依赖，例如 MCP 依赖。该文件属于技能。 | [可选元数据](https://learn.chatgpt.com/docs/build-skills#optional-metadata) |
| `./.agents/skills/<技能>/scripts/`、`./.agents/skills/<技能>/references/`、`./.agents/skills/<技能>/assets/` | 可选脚本、参考材料和静态资源，由技能按需使用。 | [技能组成](https://learn.chatgpt.com/docs/build-skills) |
| `./.codex/config.toml` | 受信任项目的配置层。可含模型默认值、权限配置、`[agents]`、`[hooks]` 和 `[mcp_servers.<名称>]` 等。 | [项目配置](https://learn.chatgpt.com/docs/config-file/config-advanced#project-config-files-codexconfigtoml) · [配置字段](https://learn.chatgpt.com/docs/config-file/config-reference) |
| `./.codex/agents/<子智能体>.toml` | 项目子智能体，一份 TOML 定义一个角色，必填 `name`、`description`、`developer_instructions`。 | [自定义子智能体](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agents) |
| `./.codex/rules/<规则>.rules` | 受信任项目的命令执行策略文件，主要控制匹配的命令能否在沙箱外运行。 | [Rules](https://learn.chatgpt.com/docs/agent-configuration/rules) |
| `./.codex/hooks.json` | 受信任项目的独立生命周期 hook 声明，可与内联 `[hooks]` 二选一。 | [Hooks 查找位置](https://learn.chatgpt.com/docs/hooks#where-codex-looks-for-hooks) |
| `./.codex/hooks/<脚本>` | 官方配置示例中的脚本位置，由 hook 声明显式引用。 | [内联 hooks 示例](https://learn.chatgpt.com/docs/config-file/config-advanced#hooks) |
| `./.codex/skills/<技能>/SKILL.md` | 实现细节。核对的源码也将项目 `.codex` 配置层下的 `skills/` 列入搜索，团队配置优先采用文档明确列出的 `./.agents/skills/`。 | [技能根目录源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/ext/skills/src/host_roots.rs#L128-L166) |

## 用户目录结构

`$CODEX_HOME` 默认是 `~/.codex`，可用同名环境变量改位置。`~/.agents/skills/` 采用用户家目录，独立于 `$CODEX_HOME`。下树用默认路径表示，存储项由程序按需生成。[配置与状态位置](https://learn.chatgpt.com/docs/config-file/config-advanced#config-and-state-locations) · [本地技能来源](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

```text
~/
├── .agents/
│   └── skills/<技能>/SKILL.md
└── .codex/
    ├── config.toml
    ├── <配置档>.config.toml
    ├── AGENTS.md
    ├── AGENTS.override.md
    ├── agents/<子智能体>.toml
    ├── rules/<规则>.rules
    ├── hooks.json
    ├── skills/
    │   ├── <技能>/SKILL.md
    │   └── .system/
    ├── prompts/<命令>.md
    ├── auth.json
    ├── history.jsonl
    ├── sessions/YYYY/MM/DD/rollout-<时间>-<线程 ID>.jsonl[.zst]
    ├── archived_sessions/rollout-….jsonl[.zst]
    ├── session_index.jsonl
    ├── state_5.sqlite
    └── logs_2.sqlite
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `~/.agents/skills/<技能>/SKILL.md` | 文档列出的个人技能，在各项目可发现。 | [本地技能来源](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) |
| `~/.codex/config.toml` | 个人默认配置、项目的信任记录、用户 MCP、内联 hooks 等。 | [配置基础](https://learn.chatgpt.com/docs/config-file/config-basic) · [配置字段](https://learn.chatgpt.com/docs/config-file/config-reference) |
| `~/.codex/<配置档>.config.toml` | 通过 `--profile <配置档>` 选用的个人配置。v0.134.0 起采用独立文件。 | [Profiles](https://learn.chatgpt.com/docs/config-file/config-advanced#profiles) |
| `~/.codex/AGENTS.md`、`~/.codex/AGENTS.override.md` | 跨项目个人指令。依文件优先顺序读取第一个内容非空的文件。 | [指令发现](https://learn.chatgpt.com/docs/agent-configuration/agents-md#how-codex-discovers-guidance) |
| `~/.codex/agents/<子智能体>.toml` | 用户级子智能体定义。 | [自定义子智能体](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agents) |
| `~/.codex/rules/<规则>.rules` | 个人命令执行策略。在 TUI 中为命令添加永久允许规则时，写入其中的 `default.rules`。 | [Rules](https://learn.chatgpt.com/docs/agent-configuration/rules#create-a-rules-file) |
| `~/.codex/hooks.json` | 用户级 hook 声明，独立于仓库信任，非受管 hook 仍需审核其定义。 | [Hooks 查找与信任](https://learn.chatgpt.com/docs/hooks#where-codex-looks-for-hooks) |
| `~/.codex/skills/<技能>/SKILL.md`、`~/.codex/skills/.system/` | 实现细节。前者为源码保留的个人技能兼容位置，后者为程序展开内置技能的缓存。 | [技能根目录源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/ext/skills/src/host_roots.rs#L151-L173) · [内置技能缓存源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/skills/src/lib.rs#L61-L90) |
| `~/.codex/prompts/<命令>.md` | 旧版 `/prompts:<命令>` 的个人 Markdown 提示目录。官方专页仍保留旧用法并标明废弃，当前 CLI 的创建方式采用技能。 | [Custom Prompts](https://learn.chatgpt.com/docs/custom-prompts) · [现行 CLI 命令](https://learn.chatgpt.com/docs/developer-commands?surface=cli) |
| `~/.codex/auth.json` | 文件式凭据，明文保存。按配置也可用系统凭据存储或仅保存在进程内存。 | [凭据存储](https://learn.chatgpt.com/docs/auth#credential-storage) |
| `~/.codex/history.jsonl` | 输入消息历史。实现细节为每行包含会话 ID、时间戳和消息；`history.persistence` 控制该记录。 | [输入历史源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/message-history/src/lib.rs#L1-L14) · [历史设置](https://learn.chatgpt.com/docs/config-file/config-advanced#history-persistence) |
| `~/.codex/sessions/YYYY/MM/DD/rollout-<时间>-<线程 ID>.jsonl[.zst]` | 实现细节。活动会话的事件记录按本地日期分层，新建为 JSONL，另有压缩版本和带额外 rollout ID 的变体。 | [会话记录器源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/rollout/src/recorder.rs#L1672-L1689) · [文件名源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/rollout/src/rollout_file_name.rs#L60-L75) · [压缩源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/rollout/src/compression.rs#L62-L95) |
| `~/.codex/archived_sessions/rollout-….jsonl[.zst]` | 实现细节。归档移动会话文件至这里，归档与删除是不同的 CLI 操作。 | [归档源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/thread-store/src/local/archive_thread.rs#L77-L125) · [归档操作](https://learn.chatgpt.com/docs/developer-commands?surface=cli#codex-archive-and-codex-unarchive) |
| `~/.codex/session_index.jsonl` | 实现细节。会话名称索引，含名称更新记录。 | [会话索引源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/rollout/src/session_index.rs#L23-L51) |
| `~/.codex/state_5.sqlite`、`~/.codex/logs_2.sqlite` | 实现细节。所核对提交中的本地状态和日志库文件名，实际目录可由 SQLite 和日志设置调整。其他功能还可能生成独立数据库。 | [SQLite 文件名源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/state/src/sqlite.rs#L48-L102) · [配置字段](https://learn.chatgpt.com/docs/config-file/config-reference) · [日志与 SQLite 位置](https://learn.chatgpt.com/docs/environments/network-file-systems) |

## 发现与加载规则

- **配置层。** 从高到低为 CLI flags 和 `-c`／`--config` → 受信任项目的 `.codex/config.toml`（沿项目根到当前工作目录，较近的层优先）→ 所选 profile 文件 → 用户配置 → 云端下发的默认值 → 系统配置 → 内置默认值。项目 TOML 中的相对路径以所在 `.codex/` 为基准。诸如 `model_provider`、`openai_base_url`、`notify` 的项目覆盖会被忽略并提示。管理员的 `requirements.toml` 可约束有效配置，例如限制审批和沙箱模式。[配置优先级](https://learn.chatgpt.com/docs/config-file/config-basic#configuration-precedence) · [高级配置](https://learn.chatgpt.com/docs/config-file/config-advanced) · [受管配置](https://learn.chatgpt.com/docs/enterprise/managed-configuration)
- **项目指令。** 先读全局指令，再从项目根走到当前工作目录。Git 项目默认以 `.git` 为根标记，可用 `project_root_markers` 调整；找不到根就只查当前目录。每级最多选一份，顺序为 `AGENTS.override.md` → `AGENTS.md` → `project_doc_fallback_filenames`。较近目录的内容在上下文中排后。源码以 `project_doc_max_bytes` 为项目指令合计预算，文档给出的默认值为 32 KiB。明确不信任的项目会跳过项目指令。所核对源码先按文件是否存在选取候选，之后才丢弃空白正文，团队不要留空的项目 `AGENTS.override.md` 来期待回退。[指令发现](https://learn.chatgpt.com/docs/agent-configuration/agents-md#how-codex-discovers-guidance) · [项目指令加载源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/core/src/agents_md.rs#L60-L105) · [候选与预算源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/core/src/agents_md.rs#L144-L188) · [候选判定源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/core/src/agents_md.rs#L355-L394)
- **规则。** 从活跃配置层收集 `rules/*.rules`。`.rules` 使用 Starlark，`prefix_rule` 针对命令前缀。多条规则命中以 `forbidden` → `prompt` → `allow` 取最严格结果；不信任的项目跳过项目 `.codex/` 的规则。普通编码约定写入 `AGENTS.md`。[Rules](https://learn.chatgpt.com/docs/agent-configuration/rules#understand-rule-fields) · [配置优先级与信任](https://learn.chatgpt.com/docs/config-file/config-basic#configuration-precedence)
- **技能与命令。** `.agents/skills/` 从当前目录逐级发现到项目根，其他来源包括家目录、管理员的 `/etc/codex/skills/`、内置技能和插件。支持链接到技能目录。同名技能可同时出现在选择器，配置禁用时最后一个匹配的 `[[skills.config]]` 生效。按任务隐式使用或在 CLI 用 `$技能名` 显式引用，`/skills` 打开选择器。`/resume`、`/hooks`、`/mcp` 等是内置斜杠命令。官方仍保留个人自定义提示的废弃专页，但当前命令参考和核对的 CLI 源码没有展示 `/prompts:` 注册入口。项目共享命令采用技能，无须创建 `.codex/commands/`。[技能发现与配置](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [调用技能](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills) · [CLI 命令](https://learn.chatgpt.com/docs/developer-commands?surface=cli) · [CLI 斜杠命令源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/tui/src/slash_command.rs) · [旧版 Custom Prompts](https://learn.chatgpt.com/docs/custom-prompts)
- **子智能体。** `agents/*.toml` 定义角色，`[agents]` 设置编排默认值。身份使用 TOML 内 `name`。自定义角色可覆盖同名内置角色。所核对源码递归查找各活跃配置层 `agents/` 的 TOML，跨层同名时高层提供的字段在先，缺失字段从低层补齐。角色继承父会话的权限、提供方和 MCP，角色文件可调整模型和开发者指令。[Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents#custom-agents) · [子智能体装载源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/agent-roles/src/loader.rs#L23-L113) · [文件发现源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/agent-roles/src/discovery.rs#L7-L39)
- **Hooks。** 系统、用户、受信任项目层可读 `hooks.json` 或 `config.toml` 的 `[hooks]`，插件可随包带 hooks，管理员还可在 `requirements.toml` 声明受管 hooks。系统 hook 路径在 macOS／Linux 是 `/etc/codex/hooks.json`，Windows 是 `%ProgramData%\OpenAI\Codex\hooks.json`。匹配来源会合并，同层双写或跨层重复配置可触发两次。非受管 hook 要在 `/hooks` 按定义哈希审核，改动后重新审核。链接 worktree 的项目层可以读取主检出对应目录的 hooks。[Hooks 查找、合并与信任](https://learn.chatgpt.com/docs/hooks#where-codex-looks-for-hooks) · [受管 hooks](https://learn.chatgpt.com/docs/hooks#managed-hooks-from-requirementstoml)
- **MCP。** 本地 MCP 服务器在 `config.toml` 的 `[mcp_servers.<名称>]` 定义，配置层可选用户或受信任项目。支持本地 STDIO 和 Streamable HTTP，可从 CLI 用 `codex mcp` 管理，用 `/mcp` 检查当前会话。插件也可提供 MCP，项目无须创建 `.mcp.json`。[MCP 功能与配置](https://learn.chatgpt.com/docs/extend/mcp#connect-codex-to-an-mcp-server) · [CLI MCP 命令](https://learn.chatgpt.com/docs/developer-commands?surface=cli)
- **会话。** 使用 `/resume` 或 `codex resume` 恢复，使用 `/fork` 或 `codex fork` 另开分支会话，使用 `codex archive` 或 `codex unarchive` 管理归档。交互式 `resume --last` 默认限定当前工作目录，`--all` 扩到其他目录。`[history].persistence` 管理输入历史，需避免 `codex exec` 保存会话记录时使用该命令的 `--ephemeral`。SQLite 可经 `sqlite_home` 或 `CODEX_SQLITE_HOME` 改址，默认落在 `$CODEX_HOME`，日志数据库另受日志目录配置和受管策略影响。[CLI 会话命令](https://learn.chatgpt.com/docs/developer-commands?surface=cli) · [输入历史源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/message-history/src/lib.rs#L76-L114) · [配置字段](https://learn.chatgpt.com/docs/config-file/config-reference) · [日志与 SQLite 位置](https://learn.chatgpt.com/docs/environments/network-file-systems)

## 版本控制建议

- 提交项目 `AGENTS.md`、有意共享的目录级覆盖、`./.agents/skills/` 和需要随技能分发的文件。团队共用的 `.codex/config.toml`、子智能体、执行规则、hook 定义与脚本可以提交，评审核对项目配置键、规则放行范围、脚本入口和工作目录。共享 hook 每层采用一种声明格式。[共享指令](https://learn.chatgpt.com/docs/agent-configuration/agents-md#layer-project-instructions) · [本地技能来源](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [Hooks 合并](https://learn.chatgpt.com/docs/hooks#where-codex-looks-for-hooks)
- 个人默认值和配置档留在 `$CODEX_HOME`。共享 MCP 文件内容通过环境变量或认证流程提供敏感信息，仓库只保留连接所需的非敏感定义。`auth.json`、个人信任和授权记录、输入历史、会话与归档、SQLite 和日志保留在用户侧；如需共享排查记录，先检查是否包含凭据、提示或工具输出。[MCP 配置](https://learn.chatgpt.com/docs/extend/mcp#configure-with-configtoml) · [凭据存储](https://learn.chatgpt.com/docs/auth) · [配置与状态位置](https://learn.chatgpt.com/docs/config-file/config-advanced#config-and-state-locations)

## 核对说明

核对了 OpenAI 当前 [Codex CLI 文档](https://learn.chatgpt.com/docs/codex/cli) 和各配置专题的正文。GitHub 所列稳定版为 [rust-v0.174.0](https://github.com/openai/codex/releases/tag/rust-v0.174.0)，实现证据固定到 [2026-12-08 的 `main` 提交 `39d657f`](https://github.com/openai/codex/commit/39d657f50782ac62b8c65734fd575ce28d92e23e)。

文档与实现存在几处容易误读的差别。高级配置将 `history.jsonl` 放在会话转录的说明里，源码将它用于输入历史，独立的 rollout 才保存会话事件。指令专题称预算按合计字节数计算，高级配置的短说明写成逐文件，所核对源码使用合计预算。已废弃的 Custom Prompts 仅作为旧目录说明保留。源码确认的存储布局和兼容目录标有“实现细节”。[高级配置](https://learn.chatgpt.com/docs/config-file/config-advanced) · [指令专题](https://learn.chatgpt.com/docs/agent-configuration/agents-md#how-codex-discovers-guidance) · [输入历史源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/message-history/src/lib.rs#L1-L14) · [指令项目预算源码](https://github.com/openai/codex/blob/39d657f50782ac62b8c65734fd575ce28d92e23e/codex-rs/core/src/agents_md.rs#L144-L188) · [Custom Prompts](https://learn.chatgpt.com/docs/custom-prompts)
