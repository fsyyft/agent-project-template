---
model: magpie-responses/codex/gpt-6.1-terra
---

根据文字或参考图片生成视频，或继续查询已提交的视频生成任务。

从项目根目录执行：

```sh
.venv/bin/python .agents/scripts/video-generation/generate.py --prompt '用户的画面描述'
```

图生视频时追加 `--image '参考图路径'`。用户指定时长、分辨率、画幅或输出位置时，分别用 `--duration`、`--resolution`、`--aspect-ratio`、`--output` 传入。已有任务 ID 时用 `--task-id '任务 ID'` 查询，追加 `--wait` 等待完成并下载。成功后交付脚本返回的视频路径。任务仍在运行时返回状态和任务 ID。提交结果不明时报告错误，等待核查后再决定是否提交新任务。
