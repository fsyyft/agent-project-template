# Claude Code 目录结构

适用范围：Claude Code 本地 CLI 的仓库配置、个人配置与会话数据，涉及 IDE、桌面端和云端时仅说明相关差异。核对日期：2026-12-08。

## 官方入口

- [Claude Code 产品页](https://claude.com/product/claude-code)
- [Claude Code 官方文档](https://code.claude.com/docs/en/overview) · [官方文档托管入口](https://claude-code.mintlify.app/docs/en/overview) · [`.claude` 目录参考](https://claude-code.mintlify.app/docs/en/claude-directory) · [CLI 参数参考](https://claude-code.mintlify.app/docs/en/cli-reference)
- [Anthropic 官方 GitHub 仓库](https://github.com/anthropics/claude-code) · [v2.1.339 发布记录](https://github.com/anthropics/claude-code/releases/tag/v2.1.339)

## 项目目录结构

树中 `./` 表示示例项目目录。可在仓库根维护团队配置，具体读取位置与嵌套发现规则见下节。只创建实际使用的文件及其父目录，安装 Claude Code 无须预建项目配置；会话产物由程序按需创建。[目录参考](https://claude-code.mintlify.app/docs/en/claude-directory) · [创建设置文件](https://claude-code.mintlify.app/docs/en/settings#find-or-create-your-settings-files)

```text
./
├── CLAUDE.md
├── CLAUDE.local.md
├── AGENTS.md
├── .mcp.json
├── .worktreeinclude
└── .claude/
    ├── CLAUDE.md
    ├── AGENTS.md
    ├── settings.json
    ├── settings.local.json
    ├── rules/<主题>.md
    ├── skills/<技能>/SKILL.md
    ├── commands/<命令>.md
    ├── agents/<子智能体>.md
    ├── hooks/<脚本>
    ├── output-styles/<样式>.md
    ├── workflows/<工作流>.js
    ├── agent-memory/<子智能体>/
    ├── agent-memory-local/<子智能体>/
    └── worktrees/<名称>/
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `./CLAUDE.md` | 团队项目指令，适合构建、测试、架构与协作约定。子目录可有自己的同名文件。 | [项目指令位置](https://claude-code.mintlify.app/docs/en/memory#choose-where-to-put-claude-md-files) |
| `./CLAUDE.local.md` | 个人在本项目的指令，通常加入 Git 忽略。 | [项目指令位置](https://claude-code.mintlify.app/docs/en/memory#choose-where-to-put-claude-md-files) |
| `./AGENTS.md`、`./.claude/AGENTS.md` | 跨工具项目指令，Claude Code 按项目指令模式选择性加载。 | [AGENTS.md 支持](https://claude-code.mintlify.app/docs/en/memory#agents-md) |
| `./.mcp.json` | 仓库根的团队 MCP 定义，顶层键为 `mcpServers`。 | [MCP 项目范围](https://claude-code.mintlify.app/docs/en/mcp#project-scope) |
| `./.worktreeinclude` | 列出创建 worktree 时要复制的 Git 已忽略文件，模式采用 `.gitignore` 语法。 | [worktree 文件复制](https://claude-code.mintlify.app/docs/en/worktrees#copy-gitignored-files-into-worktrees) |
| `./.claude/CLAUDE.md` | 项目指令的另一处放置位置。 | [项目指令位置](https://claude-code.mintlify.app/docs/en/memory#choose-where-to-put-claude-md-files) |
| `./.claude/settings.json` | 团队设置，包含 `permissions`、`hooks`、`env`、模型和插件等支持的键。 | [设置范围](https://claude-code.mintlify.app/docs/en/settings#where-settings-live) · [设置字段](https://claude-code.mintlify.app/docs/en/settings-reference) |
| `./.claude/settings.local.json` | 个人项目覆盖及部分持久授权。 | [项目本地设置](https://claude-code.mintlify.app/docs/en/settings#keep-personal-settings-out-of-a-repository) |
| `./.claude/rules/<主题>.md` | 递归发现的主题规则。YAML frontmatter `paths` 可按 glob 限定文件。 | [规则发现](https://claude-code.mintlify.app/docs/en/memory#organize-rules-with-claude/rules/) |
| `./.claude/skills/<技能>/SKILL.md` | 可复用技能入口。同目录可以随技能放脚本、参考资料和模板。 | [技能位置](https://claude-code.mintlify.app/docs/en/skills#where-skills-live) · [支持文件](https://claude-code.mintlify.app/docs/en/skills#add-supporting-files) |
| `./.claude/commands/<命令>.md` | 兼容的单文件自定义命令，可在子目录组织命名空间。 | [命令命名](https://claude-code.mintlify.app/docs/en/skills#how-a-skill-gets-its-command-name) |
| `./.claude/agents/<子智能体>.md` | 项目子智能体，YAML frontmatter 定义 `name`、`description` 及可选模型、工具等，正文提供提示。 | [子智能体配置](https://claude-code.mintlify.app/docs/en/sub-agents#configure-subagents) |
| `./.claude/hooks/<脚本>` | Hook 命令脚本的示例摆放位置。通过 hook 定义引用脚本，可用 `${CLAUDE_PROJECT_DIR}` 定位项目。 | [Hooks 配置](https://claude-code.mintlify.app/docs/en/hooks#configuration) |
| `./.claude/output-styles/<样式>.md` | 项目输出样式，供本地 CLI 选择。 | [输出样式](https://claude-code.mintlify.app/docs/en/output-styles) |
| `./.claude/workflows/<工作流>.js` | 启用动态工作流后发现的已保存流程，可通过 `/<名称>` 调用。 | [动态工作流](https://claude-code.mintlify.app/docs/en/workflows) · [目录参考](https://claude-code.mintlify.app/docs/en/claude-directory) |
| `./.claude/agent-memory/<子智能体>/` | `memory: project` 的子智能体持久记忆。可评审后共享。 | [子智能体持久记忆](https://claude-code.mintlify.app/docs/en/sub-agents#enable-persistent-memory) |
| `./.claude/agent-memory-local/<子智能体>/` | `memory: local` 的子智能体持久记忆，留在当前机器的项目内。 | [子智能体持久记忆](https://claude-code.mintlify.app/docs/en/sub-agents#enable-persistent-memory) |
| `./.claude/worktrees/<名称>/` | Claude Code 默认创建的隔离工作树。 | [worktree 默认位置](https://claude-code.mintlify.app/docs/en/worktrees) |

## 用户目录结构

默认用户根是 `~/.claude/`，Windows 对应 `%USERPROFILE%\.claude`。设置 `CLAUDE_CONFIG_DIR` 可迁移配置和数据位置，应用状态文件也改为 `<配置根>/.claude.json`。下列会话数据在启用相关功能时自动写入。[目录参考](https://claude-code.mintlify.app/docs/en/claude-directory) · [环境变量](https://claude-code.mintlify.app/docs/en/env-vars#variables)

```text
~/
├── .claude.json
└── .claude/
    ├── settings.json
    ├── CLAUDE.md
    ├── rules/<主题>.md
    ├── skills/<技能>/SKILL.md
    ├── commands/<命令>.md
    ├── agents/<子智能体>.md
    ├── output-styles/<样式>.md
    ├── workflows/<工作流>.js
    ├── keybindings.json
    ├── themes/<主题>.json
    ├── agent-memory/<子智能体>/
    ├── plugins/
    ├── .credentials.json
    ├── history.jsonl
    ├── projects/<项目>/
    │   ├── memory/MEMORY.md
    │   ├── <会话 ID>.jsonl
    │   └── <会话 ID>/
    │       ├── subagents/
    │       ├── tool-results/
    │       └── mcp-tasks/
    ├── file-history/<会话 ID>/
    ├── plans/
    ├── debug/
    └── backups/
```

| 路径 | 用途 | 来源 |
| --- | --- | --- |
| `~/.claude.json` | 应用状态，含账户信息、全局偏好、工作区信任和用户级／项目私有 MCP 定义。 | [全局配置](https://claude-code.mintlify.app/docs/en/settings-reference#global-config-settings) · [MCP 范围](https://claude-code.mintlify.app/docs/en/mcp#mcp-installation-scopes) |
| `~/.claude/settings.json` | 跨项目个人设置，也可在 `hooks` 配置节声明用户级 hooks。 | [设置范围](https://claude-code.mintlify.app/docs/en/settings#where-settings-live) · [Hooks 配置](https://claude-code.mintlify.app/docs/en/hooks#configuration) |
| `~/.claude/CLAUDE.md` | 跨项目个人指令。 | [用户指令](https://claude-code.mintlify.app/docs/en/memory#choose-where-to-put-claude-md-files) |
| `~/.claude/rules/<主题>.md` | 跨项目个人规则，可用 `paths` 按需加载。 | [用户级规则](https://claude-code.mintlify.app/docs/en/memory#user-level-rules) |
| `~/.claude/skills/<技能>/SKILL.md` | 本机跨项目技能。 | [技能位置](https://claude-code.mintlify.app/docs/en/skills#where-skills-live) |
| `~/.claude/commands/<命令>.md` | 本机跨项目的兼容命令文件。 | [目录参考](https://claude-code.mintlify.app/docs/en/claude-directory) |
| `~/.claude/agents/<子智能体>.md` | 本机跨项目子智能体定义。 | [子智能体范围](https://claude-code.mintlify.app/docs/en/sub-agents#choose-the-subagent-scope) |
| `~/.claude/output-styles/<样式>.md` | 个人输出样式。 | [输出样式](https://claude-code.mintlify.app/docs/en/output-styles) |
| `~/.claude/workflows/<工作流>.js` | 用户级已保存动态工作流。 | [动态工作流](https://claude-code.mintlify.app/docs/en/workflows) · [目录参考](https://claude-code.mintlify.app/docs/en/claude-directory) |
| `~/.claude/keybindings.json`、`~/.claude/themes/<主题>.json` | 终端个人快捷键和自定义主题。 | [快捷键](https://claude-code.mintlify.app/docs/en/keybindings) · [终端主题](https://claude-code.mintlify.app/docs/en/terminal-config#create-a-custom-theme) |
| `~/.claude/agent-memory/<子智能体>/` | `memory: user` 的子智能体持久记忆。 | [子智能体持久记忆](https://claude-code.mintlify.app/docs/en/sub-agents#enable-persistent-memory) |
| `~/.claude/plugins/` | 安装状态、插件版本缓存及数据，由插件命令管理。 | [插件在磁盘上的位置](https://claude-code.mintlify.app/docs/en/plugins/loading#find-plugins-on-disk) |
| `~/.claude/.credentials.json` | 文件式登录凭据。macOS 优先使用 Keychain，文档说明了无法写入时的文件回退。 | [凭据存放](https://claude-code.mintlify.app/docs/en/authentication#credential-management) |
| `~/.claude/history.jsonl` | 终端提示输入历史，用于召回和搜索。 | [应用数据](https://claude-code.mintlify.app/docs/en/claude-directory#kept-until-you-delete-them) |
| `~/.claude/projects/<项目>/memory/MEMORY.md` | 项目自动记忆索引，同目录还有按主题生成的笔记。 | [自动记忆位置](https://claude-code.mintlify.app/docs/en/memory#storage-location) |
| `~/.claude/projects/<项目>/<会话 ID>.jsonl` | 本地会话记录，用于恢复会话。记录格式属实现细节。 | [会话记录位置](https://claude-code.mintlify.app/docs/en/sessions#where-transcripts-are-stored) |
| `~/.claude/projects/<项目>/<会话 ID>/subagents/` | 子智能体会话记录，随父会话记录清理。 | [应用数据](https://claude-code.mintlify.app/docs/en/claude-directory#cleaned-up-automatically) |
| `~/.claude/projects/<项目>/<会话 ID>/tool-results/` | 超大工具输出和 MCP 工具返回的全尺寸图片。 | [应用数据](https://claude-code.mintlify.app/docs/en/claude-directory#cleaned-up-automatically) |
| `~/.claude/projects/<项目>/<会话 ID>/mcp-tasks/` | 恢复 MCP 后台任务所需的元数据和未读结果。 | [应用数据](https://claude-code.mintlify.app/docs/en/claude-directory#cleaned-up-automatically) |
| `~/.claude/file-history/<会话 ID>/`、`~/.claude/plans/`、`~/.claude/debug/`、`~/.claude/backups/` | 检查点快照、计划文件、调试日志和 `.claude.json` 备份。 | [应用数据](https://claude-code.mintlify.app/docs/en/claude-directory#cleaned-up-automatically) |

## 发现与加载规则

- **设置。** 同键通常按受管设置 → `--settings` → 项目本地 → 团队项目 → 用户取值。`permissions.allow` 等多数列表合并，模型列表和若干受管限制有单独规则。同一次会话从 Git 子目录启动时，团队 `settings.json` 读自会话主工作目录，`settings.local.json` 通常读写仓库根，链接 worktree 通常使用主检出根。Windows、仓库根等于家目录、所有权等情况按官方例外落点处理。[设置优先级](https://claude-code.mintlify.app/docs/en/settings#settings-precedence) · [设置文件查找](https://claude-code.mintlify.app/docs/en/settings#where-claude-code-looks-for-each-file)
- **项目指令与规则。** `CLAUDE.md` 和 `CLAUDE.local.md` 从祖先目录到启动目录拼接，目录内本地指令后加，子目录指令随文件访问按需加载。可用 `@path` 引用，外部引用受审批。`.claude/rules/` 递归找 `.md`，无 `paths` 的规则随启动加载，有 `paths` 的规则匹配文件后加载。指令及规则提供模型上下文，工具权限由设置和 hook 执行。[指令加载](https://claude-code.mintlify.app/docs/en/memory#how-claude-md-files-load) · [规则](https://claude-code.mintlify.app/docs/en/memory#organize-rules-with-claude/rules/) · [权限](https://claude-code.mintlify.app/docs/en/permissions)
- **`AGENTS.md`。** 官方文档记载 v2.1.277 起支持，部分环境到 v2.1.281 才可用。默认 `claude-md-or-agents-md`，当前目录或祖先出现项目 `CLAUDE.md`、`.claude/CLAUDE.md` 或 `CLAUDE.local.md` 时，启动时选用 Claude 指令。用户级 `~/.claude/CLAUDE.md` 不影响这个判断。可在 `/config` 选择 `claude-md-and-agents-md`，也可在 `CLAUDE.md` 中显式 `@AGENTS.md`。通过文件设置 `instructionFiles` 时，Claude Code 只读取用户设置、`--settings` 指定的文件或受管设置。`AGENTS.override.md` 和 `.agents/` 下的文件不属于原生项目指令发现范围。 [AGENTS.md 支持与模式](https://claude-code.mintlify.app/docs/en/memory#agents-md) · [指令模式的设置范围](https://claude-code.mintlify.app/docs/en/memory#choose-which-instruction-files-load)
- **技能与命令。** 项目技能从启动目录向上扫描至仓库根。位于启动目录下方的嵌套技能通常随首次读写该子目录加载，开启 Bash 沙箱时，这种按需发现有例外。企业、个人、项目技能同名时依次优先；技能优先于同名旧命令，插件技能另有命名空间。项目根与嵌套技能同名可以并存，嵌套版用目录前缀调用。旧命令可供 Claude 或用户调用，支持单个 Markdown 文件；新能力可用 `SKILL.md` 加辅助资料，并用 `disable-model-invocation` 或 `user-invocable` 控制调用方。[技能加载与冲突](https://claude-code.mintlify.app/docs/en/skills#where-skills-live) · [技能 frontmatter](https://claude-code.mintlify.app/docs/en/skills#frontmatter-reference)
- **子智能体。** 同名定义按受管 → `--agents` → 项目 → 用户 → 插件排序。项目定义从当前目录向上找至仓库根，最近的同名定义获选。项目及用户 `agents/` 递归扫描，以 frontmatter `name` 标识。`--add-dir` 或 `/add-dir` 可额外发现技能、命令及子智能体；设置里的 `permissions.additionalDirectories` 只扩展文件访问。额外目录的项目指令需显式启用 `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD` 才加载，按路径限定的规则仍不在这项扩展内。[子智能体范围](https://claude-code.mintlify.app/docs/en/sub-agents#choose-the-subagent-scope) · [额外目录](https://claude-code.mintlify.app/docs/en/permissions#additional-directories-grant-file-access-not-configuration) · [指令加载](https://claude-code.mintlify.app/docs/en/memory#load-from-additional-directories)
- **Hooks 与信任。** 项目、项目本地、用户或受管设置可声明 hooks，技能和子智能体可在 frontmatter 声明生命周期 hooks，插件另有 `hooks/hooks.json`。`.claude/hooks/` 中的脚本需被配置引用。授权依来源和运行模式而异，例如 `claude -p` 可使用未信任项目设置中的 hooks，项目子智能体的 frontmatter hooks 仍要求信任。对 `PreToolUse`，命中的拒绝权限规则在 hook 允许时仍会阻挡。[Hook 配置](https://claude-code.mintlify.app/docs/en/hooks#configuration) · [授权矩阵](https://claude-code.mintlify.app/docs/en/permissions#what-runs-before-you-trust-a-folder) · [权限与 hooks 的优先级](https://claude-code.mintlify.app/docs/en/permissions#precedence-among-rules-hooks-and-mods)
- **MCP。** `local`（默认）是当前项目私有定义，`user` 跨项目，两者均存于 `~/.claude.json`；`project` 存于项目根 `.mcp.json`。三个普通范围同名取 `local` → `project` → `user`，使用胜出来源的整条定义。交互式会话会要求审批项目 MCP；未受信任仓库不能靠提交设置为自身预先批准。非交互 `claude -p` 对项目 MCP 的行为不同，可能直接连接。管理员可通过系统目录的 `managed-mcp.json` 实行独占控制，或用受管设置提供及过滤服务器，独占模式仍有文档列出的例外。[MCP 范围和优先级](https://claude-code.mintlify.app/docs/en/mcp#mcp-installation-scopes) · [项目 MCP 审批](https://claude-code.mintlify.app/docs/en/mcp#project-server-approvals-and-workspace-trust) · [权限矩阵](https://claude-code.mintlify.app/docs/en/permissions#what-runs-before-you-trust-a-folder) · [受管 MCP](https://claude-code.mintlify.app/docs/en/managed-mcp#exclusive-control-with-managed-mcp-json)
- **受管目录。** 文件式设置为系统目录内的 `managed-settings.json` 和可选 `managed-settings.d/*.json`，同一目录也可放 `managed-mcp.json` 和受管 `CLAUDE.md`。系统目录为 macOS 的 `/Library/Application Support/ClaudeCode/`、Linux／WSL 的 `/etc/claude-code/` 或 Windows 的 `C:\Program Files\ClaudeCode\`。还可通过 MDM 和服务端设置交付，合成方式取决于管理策略。[受管设置交付](https://claude-code.mintlify.app/docs/en/managed-settings#delivery-mechanisms) · [受管来源合成](https://claude-code.mintlify.app/docs/en/managed-settings#how-claude-code-combines-managed-sources) · [受管指令](https://claude-code.mintlify.app/docs/en/memory#choose-where-to-put-claude-md-files)
- **会话与自动记忆。** 会话目录键通常由实际工作目录路径导出；自动记忆按 Git 仓库归集，子目录和 worktree 可共享同一记忆。启用自动记忆时索引启动最多读前 200 行或 25 KB，主题内容按需读。CLI 会话明文记录默认按 `cleanupPeriodDays` 的 30 天阈值清理，项目自动记忆文件和桌面端会话有分别说明的保留行为。恢复用 `/resume` 或 `claude --resume`，导出用 `/export`。云会话不会读取你机器的个人文件，仓库及受管配置如何传递取决于环境。[会话存储](https://claude-code.mintlify.app/docs/en/sessions#where-transcripts-are-stored) · [自动记忆](https://claude-code.mintlify.app/docs/en/memory#auto-memory) · [应用数据清理](https://claude-code.mintlify.app/docs/en/claude-directory#cleaned-up-automatically) · [云端配置范围](https://claude-code.mintlify.app/docs/en/cloud-environments#what-carries-over-from-your-setup)

## 版本控制建议

- 提交所有人共用的指令、规则、技能及配套文件、子智能体，以及团队认可的设置、hook 脚本和 MCP 描述。共享设置中的权限、`env`、hook 和 MCP 命令应按可执行改动评审。MCP 配置使用环境变量引用获取秘密，避免保存任何凭据值。[共享设置](https://claude-code.mintlify.app/docs/en/settings#share-settings-with-your-team) · [共享技能](https://claude-code.mintlify.app/docs/en/skills#share-skills) · [MCP 环境变量展开](https://claude-code.mintlify.app/docs/en/mcp#environment-variable-expansion-in-mcp-json)
- 忽略 `CLAUDE.local.md`、`.claude/settings.local.json`、`.claude/agent-memory-local/` 与 `.claude/worktrees/`。Claude Code 首次自行保存本地设置时会维护全局 Git 排除，手工创建文件时应补忽略规则。`memory: project` 的记忆按内容评审后才作为团队资料提交。[个人设置与 Git](https://claude-code.mintlify.app/docs/en/settings#keep-personal-settings-out-of-a-repository) · [本地指令](https://claude-code.mintlify.app/docs/en/memory#choose-where-to-put-claude-md-files) · [子智能体记忆](https://claude-code.mintlify.app/docs/en/sub-agents#enable-persistent-memory) · [Worktrees](https://claude-code.mintlify.app/docs/en/worktrees)
- 个人配置、信任记录、凭据、会话记录、自动记忆原稿和调试产物留在用户侧。转交会话时先检查导出内容，明文记录可能包含读到的文件内容和命令输出。[明文存储](https://claude-code.mintlify.app/docs/en/claude-directory#plaintext-storage) · [导出会话](https://claude-code.mintlify.app/docs/en/sessions#export-and-locate-session-data)

## 核对说明

核对了 Anthropic 官方文档正文，网络读取使用其 [Mintlify 文档站](https://claude-code.mintlify.app/docs/en/claude-directory.md)，章节链接使用同一文档站的托管入口。用 [官方仓库 README](https://github.com/anthropics/claude-code/blob/v2.1.339/README.md) 核对文档入口，并对照当日 GitHub [最新稳定发布 v2.1.339](https://github.com/anthropics/claude-code/releases/tag/v2.1.339)。官方仓库用于核对公开发布信息，具体加载行为以文档正文为证据。会话记录字段及内部写入布局随版本变化，脚本需要稳定输入时可采用官方导出入口。[会话记录格式](https://claude-code.mintlify.app/docs/en/sessions#where-transcripts-are-stored)
