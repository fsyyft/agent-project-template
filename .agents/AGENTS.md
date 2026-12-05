## 用户偏好

与用户沟通时，先阅读 `.agents/rules/user-preferences.md`。

## Python 脚本与依赖

需要编写或执行脚本、管理 Python 环境或依赖时，先阅读 `.agents/rules/python-environment.md`。

## 多媒体委派

遇到图片识别、图片生成或编辑、视频生成、语音转写、文字转语音等任务时，按下表选择对应的子 Agent，并委派其处理该任务。

在 DSH 中，每次委派表中的角色前，先读取 `.agents/agents/<角色名>.md`。将正文作为角色指令，与本次任务一起传入 `subagent` 的 `prompt`。将文件头的 `model` 按第一个 `/` 拆成 `provider` 和 `model`，调用时显式传入两项。若模型未配置（含 `null`）或不可用，停止该角色的委派并告知用户原因，不使用替代模型。

| 任务 | 子 Agent |
| --- | --- |
| 图片识别或提取图片文字 | `image-vision` |
| 图片生成或编辑 | `image-generator` |
| 视频生成或查询生成任务 | `video-generator` |
| 语音转写或字幕 | `speech-to-text` |
| 文字转语音 | `text-to-speech` |
