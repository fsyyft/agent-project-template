# GitHub 仓库配置目录

`.github/` 是仓库中的真实目录，用于存放 GitHub 平台读取的配置，例如 GitHub Actions 的 `workflows/*.yml`、Issue 和 PR 模板，以及 Dependabot 配置。这些文件按 GitHub 约定放在本目录，并随仓库提交。

## 仓库模板

需要直接初始化本地仓库、开启 **Template repository**、用模板创建 GitHub 仓库，或确认模板更新如何影响下游项目时，查阅 [GitHub 仓库模板使用指南](docs/repository-template.md)。

## Copilot CLI 与共享技能

GitHub Copilot CLI 官方支持从 `.agents/skills/<技能名>/SKILL.md` 发现仓库技能。跨智能体共用的技能直接维护在 `.agents/skills/`，只使用这些技能时无需创建 `.github/skills/`。Copilot CLI 也支持 `.github/skills/`，同名仓库技能优先采用该目录中的定义。[官方技能发现位置](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-command-reference#skill-locations)

本模板的 Copilot CLI 项目配置原件位于 [`.agents/settings/copilot/settings.json`](../.agents/settings/copilot/settings.json)。初始化在真实的 `.github/` 下创建 `copilot` 目录软链接，使 CLI 能通过官方路径 `.github/copilot/settings.json` 读取该配置。该软链接由 Git 忽略。新检出后，运行对应平台的初始化入口即可创建。[官方仓库设置路径](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-config-dir-reference#repository-settings-githubcopilotsettingsjson) · [项目初始化说明](../.agents/scripts/init-project/README.md)

| 要维护的内容 | 存放位置 |
| --- | --- |
| 多个智能体共用的技能 | `.agents/skills/<技能名>/` |
| Copilot CLI 的项目设置 | [配置原件](../.agents/settings/copilot/settings.json) |
| GitHub Actions 工作流 | `.github/workflows/` |
| Issue、PR 模板或 Dependabot 配置 | `.github/` 下对应的 GitHub 约定路径 |

本地初始化生成的 Copilot 配置入口只在该检出中存在。需要由 GitHub 平台读取的文件，应按对应功能的路径提交到仓库。[项目目录规则](../.agents/rules/directory-structure.md)
