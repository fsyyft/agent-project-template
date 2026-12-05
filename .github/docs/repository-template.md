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
