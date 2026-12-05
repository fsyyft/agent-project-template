# VS Code 工作区配置

在 VS Code 中打开仓库根目录，工作区会加载这里的配置。搜索和监听规则以 Workmate Pi 为参考，并按本项目的 Agent 目录、虚拟环境和构建产物路径调整。[Workmate Pi 参考配置](https://github.com/fsyyft-ai/workmate-pi/blob/feature/dev/.vscode/settings.json)

## 初始化与调试

1. 在命令面板运行 `Tasks: Run Task`，选择 **初始化项目**。任务会按 Windows、macOS 或 Linux 调用仓库已有入口，创建或复用 `.venv`，并建立 Agent 软链接。Windows 需要具备创建软链接的权限。[任务配置](tasks.json) · [初始化说明](../.agents/scripts/init-project/README.md)
2. 从扩展面板安装所需的工作区推荐扩展。EditorConfig 应用共享格式规则，Python 和 Python Debugger 提供解释器选择和调试，PowerShell 用于编辑 Windows 初始化脚本。[扩展推荐](extensions.json) · [EditorConfig 规则](../.editorconfig)
3. 调试初始化逻辑时，在「运行和调试」选择 **调试项目初始化逻辑**，在 [initialize.py](../.agents/scripts/init-project/initialize.py) 中设置断点后启动。调试使用仓库根的 `.venv`，工作目录也是仓库根。首次使用前先运行初始化任务，以便准备好虚拟环境。[调试配置](launch.json)

## 工作区默认设置

| 设置 | 用途 |
| --- | --- |
| `npm.autoDetect: "on"` | 加入 `package.json` 后，VS Code 可自动将 npm scripts 加入任务列表。跨目录或需要固定参数的团队命令可以单独定义任务。 |
| `search.followSymlinks: false` | 通过 `.agents/` 的真实路径搜索，避免各工具的软链接入口重复返回同一批文件。 |
| `search.exclude`、`files.watcherExclude` | 排除虚拟环境、Node.js 依赖、Python 缓存、任意层级 `tmp/`、`build/` 和 `dist/` 的内容，以及 Maven、Gradle 和 .NET 的常见构建产物。资源管理器仍可打开这些文件。 |
| `python.defaultInterpreterPath` | Python 扩展首次为工作区选解释器时优先使用根目录的 `.venv`。已选其他解释器时，可用 `Python: Select Interpreter` 切换。初始化调试入口则直接指定项目虚拟环境的解释器。 |

工作区设置见 [settings.json](settings.json)。搜索排除、文件监听和 Git 忽略分别生效。要临时搜索构建产物，可以在搜索面板展开选项，关闭「使用排除设置和忽略文件」。[VS Code 工作区设置](https://code.visualstudio.com/docs/configure/settings) · [路径匹配规则](https://code.visualstudio.com/docs/editor/glob-patterns) · [Python 设置参考](https://code.visualstudio.com/docs/python/settings-reference)

## 本地设置

`.vscode/settings.local.json` 可按需创建，用于保存本机的工作区设置草稿或备份，已加入 [Git 忽略规则](../.gitignore)。VS Code 原生工作区配置从 [settings.json](settings.json) 加载，`settings.local.json` 不会自动读取或合并。需要立即生效的个人偏好，可通过命令 `Preferences: Open User Settings (JSON)` 写入用户设置。[VS Code 设置作用域](https://code.visualstudio.com/docs/configure/settings)

## 扩展模板时

| 场景 | 调整方式 |
| --- | --- |
| Python 测试 | 确定使用 `pytest` 或 `unittest` 后，再配置 VS Code 测试发现。依赖和执行方式遵循 [Python 环境规则](../.agents/rules/python-environment.md)。 |
| Node.js 或前端子项目 | 为需要固定工作目录、参数或执行顺序的命令定义任务。通常把 `options.cwd` 设为对应子项目目录。 |
| Go、Java、C# 或 PHP | 引入实际模块后，再按团队工具链配置扩展、测试入口和格式化器。需要搜索生成源码或 vendored 依赖时，检查工作区搜索规则与 Git 忽略规则。 |
| Shell、PowerShell 或 Bat | 新增跨平台任务时沿用当前初始化任务的系统分支和工作目录写法。Bat 的换行沿用项目 EditorConfig。 |
| Remote SSH、WSL、容器或多根工作区 | 在运行语言工具的远端环境中初始化 `.venv`。多根工作区按每个目录的工具链配置任务和解释器。个人 SDK 路径、终端偏好和凭据留在个人设置或本地环境。 |
