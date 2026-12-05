# Agent Project Template

一个面向多语言、可搭配多种编码智能体使用的 Git 仓库模板。它提供统一的编辑器和 Git 约定、三平台本地初始化脚本、共享 Agent 配置、VS Code 工作区，以及用于验证 GitHub Actions 触发的最小 CI。新项目可以按需加入自己的语言工具链、依赖和测试。

## 在空目录创建项目

先进入一个完全空的目录。准备 Git 和 Python 3，macOS 和 Linux 还需要 Bash。下载入口默认使用模板的 `develop` 分支，也支持指定标签或分支。

**macOS 和 Linux**

```sh
curl -fsSL https://raw.githubusercontent.com/fsyyft/agent-project-template/develop/.github/scripts/bootstrap.sh | sh
```

**Windows PowerShell**

```powershell
$bootstrap = Join-Path ([IO.Path]::GetTempPath()) ('agent-bootstrap-{0}.ps1' -f [Guid]::NewGuid())
Invoke-WebRequest -UseBasicParsing `
    -Uri 'https://raw.githubusercontent.com/fsyyft/agent-project-template/develop/.github/scripts/bootstrap.ps1' `
    -OutFile $bootstrap -ErrorAction Stop
powershell.exe -NoProfile -File $bootstrap
```

下载入口从模板复制跟踪文件，创建独立的本地 Git 仓库，再准备 `.venv` 和 Agent 软链接。成功后，新项目的根 `README.md` 会清空，供你填写自己的说明并完成首次提交。模板仓库的历史和远端地址留在原仓库。分支与标签参数、Windows 权限及故障恢复见 [仓库模板使用指南](.github/docs/repository-template.md)。

## 已经克隆仓库时

进入仓库根目录，运行对应平台的本地初始化命令。此入口用于补建 `.venv` 和 Agent 软链接，也可以安全重跑并保留项目 README。使用 VS Code 时，还可以通过 **Tasks: Run Task → 初始化项目** 启动同一流程。 [初始化说明](.agents/scripts/init-project/README.md) · [VS Code 工作区说明](.vscode/README.md)

| 系统 | 命令 |
| --- | --- |
| macOS | `bash .agents/scripts/init-project/init-macos.sh` |
| Linux | `bash .agents/scripts/init-project/init-linux.sh` |
| Windows | `powershell.exe -NoProfile -File .agents/scripts/init-project/init-windows.ps1` |

## 目录与配置

| 需要查阅或维护的内容 | 入口 |
| --- | --- |
| Agent 指令、规则、配置及共享技能的归属 | [项目目录结构](.agents/rules/directory-structure.md) |
| Claude Code、Codex、Gemini CLI、Copilot CLI、Pi、OpenCode 和 DSH 的目录约定 | [Agent 目录参考](.agents/references/project-structure/) |
| GitHub 工作流和仓库配置 | [GitHub 仓库配置说明](.github/repository-guide.md) · [占位 CI](.github/workflows/ci.yml) |
| 编辑器约定和本地环境变量模板 | [EditorConfig](.editorconfig) · [环境变量模板](.env.example) |
