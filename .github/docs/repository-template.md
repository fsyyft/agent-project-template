# GitHub 仓库模板使用指南

GitHub 仓库模板用于用同一套初始文件创建独立的新项目。`agent-project-template` 提供多语言仓库约定、Agent 配置、VS Code 工作区和初始化脚本。新项目从模板创建后，在自己的仓库提交和维护代码。

## 开启模板

1. 使用有仓库管理员权限的账号打开仓库。
2. 进入 **Settings → General**，勾选 **Template repository**。
3. 回到仓库首页，确认文件列表上方出现 **Use this template**。

维护者也可用已认证的 GitHub CLI 执行以下命令。 [GitHub 官方开启说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository) · [GitHub CLI 参考](https://cli.github.com/manual/gh_repo_edit)

```bash
gh repo edit fsyyft/agent-project-template --template
```

## 从模板创建项目

1. 打开模板仓库首页，选择 **Use this template → Create a new repository**。
2. 选择 Owner，填写新仓库名和可选描述，设置可见性。
3. 保持 **Include all branches** 关闭，即可使用模板默认分支上的文件。本仓库默认分支为 `develop`。若确实需要复制全部分支，可以开启该选项。GitHub 会为生成的各分支分别建立独立历史，无法按普通共享历史的分支方式直接合并或开 PR。
4. 选择 **Create repository from template**，然后克隆新仓库。已有模板读取权限的账号可以使用模板创建仓库。 [GitHub 官方创建说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template)

下面的命令以私有项目为例，将建仓与克隆合为一步。将 `fsyyft/my-new-project` 换成实际的所有者和仓库名。 [GitHub CLI 创建仓库参考](https://cli.github.com/manual/gh_repo_create)

```bash
gh repo create fsyyft/my-new-project \
  --template fsyyft/agent-project-template \
  --private \
  --clone
```

克隆后进入新仓库根目录，按对应平台的入口运行一次项目初始化。这一步会创建或复用 `.venv`，并建立本地 Agent 指令及配置软链接。模板分发的是已提交的文件，初始化产物由各检出自行生成。 [项目初始化说明](../../.agents/scripts/init-project/README.md)

## 直接初始化本地仓库

先在终端进入一个完全空的目录。隐藏文件和悬空软链接也算已有内容。两个入口用 Git 下载模板，默认取 `develop`，也可指定标签或分支。脚本只导出模板的跟踪文件，再用 `git init` 建立独立的本地仓库。此方式无需 `gh` 或 GitHub 的模板开关，首次提交及远端设置由新项目维护者完成。

### macOS 和 Linux

需要 Git、POSIX `sh`、Bash 和 Python 3。管道方式还需要 `curl`。

```sh
curl -fsSL https://raw.githubusercontent.com/fsyyft/agent-project-template/develop/.github/scripts/bootstrap.sh | sh
```

要指定已有标签，可下载脚本到目标目录之外，查阅后再运行。标签决定下载哪版模板文件，脚本本身来自命令中的 URL。

```sh
bootstrap_file=$(mktemp)
curl -fsSL https://raw.githubusercontent.com/fsyyft/agent-project-template/develop/.github/scripts/bootstrap.sh -o "$bootstrap_file" &&
  sh "$bootstrap_file" v0.0.1
```

### Windows

需要 Windows PowerShell 5.1 或 PowerShell 7、Git 和 Python 3。启动脚本下载到系统临时目录，执行时保留当前空目录作为项目根。Windows 还需要有权创建文件和目录软链接，可使用开发者模式。 [Windows 初始化说明](../../.agents/scripts/init-project/README.md)

```powershell
$bootstrap = Join-Path ([IO.Path]::GetTempPath()) ('agent-bootstrap-{0}.ps1' -f [Guid]::NewGuid())
Invoke-WebRequest -UseBasicParsing `
    -Uri 'https://raw.githubusercontent.com/fsyyft/agent-project-template/develop/.github/scripts/bootstrap.ps1' `
    -OutFile $bootstrap -ErrorAction Stop
powershell.exe -NoProfile -File $bootstrap
```

使用 PowerShell 7 时可将最后一行的 `powershell.exe` 改为 `pwsh`。指定标签时，在 `-File $scriptPath` 后加 `-Ref v0.0.1`。

脚本会调用当前平台的项目初始化入口，准备 `.venv` 和 Agent 软链接。全部成功后，下载入口将新项目的根 `README.md` 清空，文件保留供填写项目说明。如果模板文件已经写入，但项目初始化报错，模板 README 会保留。解决错误后，从项目根重跑对应平台的初始化入口，再按需替换 README。例如 Linux 上缺少 `venv` 或 `ensurepip` 时，先补齐发行版的 Python 虚拟环境组件。如果失败留下了残缺的 `.venv`，先检查并处理该目录，再重跑初始化。 [项目初始化命令](../../.agents/scripts/init-project/README.md)

## 模板创建与克隆的区别

| 要点 | 从模板创建仓库 | `git clone` |
| --- | --- | --- |
| 结果 | GitHub 上的独立新仓库。 | 某个现有仓库的本地副本。 |
| 历史 | 以模板文件生成新的初始提交。 | 普通克隆保留原仓库的提交历史。 |
| 后续推送 | 克隆生成的仓库后，`origin` 默认指向新仓库。 | `origin` 默认指向被克隆的仓库。 |
| 后续更新 | 已创建的项目独立维护。 | 可通过 `git fetch` 或 `git pull` 获取所克隆仓库的新提交。 |

维护模板时直接克隆 `agent-project-template`。开发一个新项目时，先从模板建仓，再克隆生成的仓库。 [GitHub 模板仓库说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-repository-from-a-template) · [Git 克隆参考](https://git-scm.com/docs/git-clone)

## 继续维护模板

- 开启模板后，原仓库仍可正常提交、开 PR 和打标签。要让改动进入今后新建的项目，将改动合入模板默认分支。默认创建会使用创建时默认分支的文件快照。 [GitHub 模板仓库说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository)
- 已经创建的项目不会自动接收模板改动。若要给某个旧项目补同一项改动，可以在该项目中单独应用并提交。
- GitHub 要求模板仓库不包含实际存储于 Git LFS 的文件。在加入会命中仓库 LFS 规则的图片、视频等素材前，先检查是否仍要通过 GitHub 模板功能分发。可用 `git lfs ls-files` 查看当前检出跟踪的 LFS 文件。 [GitHub 模板的 LFS 限制](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-template-repository) · [本仓库 LFS 规则](../../.gitattributes)
