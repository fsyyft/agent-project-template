# 视频生成

从项目根目录使用项目虚拟环境执行脚本。脚本使用 Python 标准库，向配置的网关提交视频任务，并将下载的 MP4 保存到本地。

## 生成视频

```bash
.venv/bin/python .agents/scripts/video-generation/generate.py --prompt '固定机位，一只狐狸在清晨转头。' --duration 3 --resolution 480p --aspect-ratio 16:9
```

文生默认 15 秒、720p、9:16。`--duration` 支持 1–15 秒，`--resolution` 支持 480p、720p、1080p。`--aspect-ratio` 支持 16:9、9:16、1:1、4:3、3:4、3:2、2:3。模型实际交付参数由网关和上游决定。

图生使用 `--image` 指定本地 PNG、JPEG 或 WebP，大小上限为 32 MiB。图生同时省略 `--resolution` 和 `--aspect-ratio` 时由上游决定尺寸。若只提供其中一个，另一个使用文生默认值。

```bash
.venv/bin/python .agents/scripts/video-generation/generate.py --prompt '让照片里的狐狸缓缓转头。' --image ./fox.png --duration 3
```

生成默认等待并下载。`--output` 可以指定新文件，省略时写到 `.agents/cache/video-generation/<随机标识>.mp4`。脚本限制下载大小、核对服务提供的长度并检查 MP4 文件类型。成功回执包含 `task_id`、`video_path` 和 `bytes`。文件发布使用输出所在文件系统的硬链接，已有文件不会被覆盖。只提交并返回任务 ID 时，追加 `--submit-only`。

## 查询和下载已有任务

```bash
.venv/bin/python .agents/scripts/video-generation/generate.py --task-id '已有任务 ID'
.venv/bin/python .agents/scripts/video-generation/generate.py --task-id '已有任务 ID' --wait
.venv/bin/python .agents/scripts/video-generation/generate.py --task-id '已完成任务 ID' --output ./clip.mp4
```

单独使用 `--task-id` 查询一次状态。配合 `--wait` 等待完成并下载，默认等待上限 1200 秒，可以用 `--timeout` 调整。配合 `--output` 且省略 `--wait` 时，任务须已完成。这些用法只发 GET。

生成只提交一次。轮询或下载失败时，使用错误回执的 `task_id` 继续。如果回执为 `submission_unknown: true` 且任务 ID 为空，请先在网关侧核对任务是否已创建。脚本不会自动重新提交。回执不包含提示词、凭据或上游下载链接。

## 配置网关

脚本读取项目根目录的 `.env`，字段见[环境变量示例](../../../.env.example)。`VIDEO_BASE_URL` 支持 `${BASE_URL}`，地址需带网关要求的版本前缀。`VIDEO_MODEL` 是生成用的模型 ID，也可用 `--model` 覆盖。

网关免认证时可将 `VIDEO_API_KEY` 留空。可设置 `VIDEO_API_KEY_ENV` 指定密钥变量，脚本先读进程环境，再读 `${DSH_HOME}/.env`，未设置 `DSH_HOME` 时使用 `~/.dsh/.env`。使用 `--base-url` 换到其他网关时，脚本只使用由 `--api-key-env` 显式选定的密钥变量。可用 `--env-file` 指定此变量的后备文件，或用 `--api-key-env ''` 明确关闭认证。

Magpie 使用 `POST /videos` 提交，其中 `--duration` 对应 `seconds`，尺寸通过 `size` 传入，图片通过 multipart 的 `input_reference` 上传。查询和下载分别使用 `GET /videos/{task_id}` 和 `GET /videos/{task_id}/content`。脚本拒绝 HTTP 重定向。

## 离线测试

```bash
.venv/bin/python -B .agents/scripts/video-generation/test_generate.py -v
```

测试使用模拟网关和本地临时文件，覆盖请求格式、Magpie 任务 ID、任务恢复、配置与鉴权、下载失败和文件排他发布。上游的部署和验收历史见原仓库的[验收记录](https://github.com/fsyyft-ai/workmate-video/blob/5492857fec20af26a7693765cd7edd7290d38b6f/.agents/scripts/video-generation/ACCEPTANCE.md)。
