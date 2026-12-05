# 多媒体子 Agent 配置与转换

## 角色配置

只需维护 `.agents/agents/<角色>.md`。在文件头的 `model` 字段填 `provider/model`，例如 `model: gateway/vision-model-id`。按第一个 `/` 分成提供方和模型 ID。`null` 表示角色未启用。正文首行是角色描述，其余是角色指令。凭据与可用模型由当前宿主提供。

## DSH 接入

DSH 通过 profile 中的预设和委派工具提供子 Agent。要按角色名委派，需在打开项目会话前配置角色提示和模型，并为主 Agent 提供对应的委派入口。DSH 的进程内委派工具支持用 `agentPreset` 绑定角色预设，用 `agentOptions` 设置子 Agent 的模型路由。检查时可用 `list_subagent_models` 核对新会话允许的路由。

当前模板提供角色 Markdown。DSH 的通用 `subagent` 工具可接收角色提示及显式的 `provider`、`model`，但工作区的角色文件不会自动注册为 DSH 预设。

## 按需转换至其他宿主

需要在 Claude Code、Codex 或 OpenCode 使用原生媒体子角色时，从项目根运行下列命令。将 `<claude|codex|opencode>` 替换为当前要同步的一个宿主。Windows 使用 `.venv/Scripts/python.exe`。

```text
.venv/bin/python .agents/scripts/media-agents/sync.py --target <claude|codex|opencode>
```

每次转换只同步所选宿主。修改角色 Markdown 后，按需重新同步该宿主。Claude Code 和 Codex 的注册文件位于 `.agents/agents/registered/`，使用模型 ID。OpenCode 的注册文件通过 `.opencode/agents/` 加载，使用完整的 `provider/model`。这些文件由脚本生成并由 Git 忽略。

打开项目会话前，可运行 `.venv/bin/python .agents/scripts/media-agents/sync.py --resolve <宿主> <角色>`，检查本地注册是否与源文件一致。打开会话后，在宿主的子 Agent 列表中确认角色可用。若会话已加载旧注册，重新打开后再检查。
