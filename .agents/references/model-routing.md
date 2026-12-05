# DSH 提供方 ID 与 Magpie 网关路由前缀

## 配置速查

| 配置位置 | 示例 | 读取方和用途 |
| --- | --- | --- |
| [角色文件](../agents/image-generator.md)的 `model` | `magpie-responses/codex/gpt-6.1-terra` | DSH 用 `magpie-responses` 选择模型提供方，由该提供方请求 `codex/gpt-6.1-terra`，启动子 Agent。 |
| 项目根目录 `.env` 的 `IMAGE_MODEL`，或生图脚本的 `--model` | `openai/gpt-image-2` | 脚本将完整值传给 Magpie 的图片接口。Magpie 用 `openai/` 指定上游路由，并在该路由上调用 `gpt-image-2`。 |
| 项目根目录 `.env` 的 `VIDEO_MODEL`，或视频脚本的 `--model` | `grok/grok-imagine-video-1.5` | 视频脚本用 `grok/` 选择 Magpie 的 Grok 视频路由。[视频角色](../agents/video-generator.md)通过 DSH 运行并调用该脚本。 |
| 项目根目录 `.env` 的 `TTS_MODEL`，或语音脚本的 `--model` | `openai/gpt-4o-mini-tts` | 语音脚本把完整模型 ID 传给 Magpie 的语音合成接口。音色由 `TTS_VOICE` 或 `--voice` 指定。[文字转语音角色](../agents/text-to-speech.md) |
| 项目根目录 `.env` 的 `STT_MODEL`，或转写脚本的 `--model` | `openai/whisper-1` | 转写脚本把完整模型 ID 传给 Magpie 的语音转写接口。[语音转文字角色](../agents/speech-to-text.md) |

## DSH 提供方 ID

提供方 ID 是 DSH 配置中模型连接的标识。以 `magpie-responses` 为例，该连接负责将 DSH 的模型请求送往配置好的 Magpie 地址。角色文件采用 `提供方ID/模型ID`，委派时只按**第一个 `/`** 拆分，保留模型 ID 内部的斜杠。上表的角色配置实际传入 `subagent` 的参数如下。[项目委派规则](../AGENTS.md#多媒体委派)

```json
{
  "provider": "magpie-responses",
  "model": "codex/gpt-6.1-terra"
}
```

在 DSH 中确认某个组合是否允许显式委派，查 `list_subagent_models`。工具返回的提供方 ID 和模型 ID 分别对应上面的两个参数。

## Magpie 网关路由前缀

网关路由前缀由 Magpie 在收到模型 ID 后解析。例如 `codex/gpt-6.1-terra` 中的 `codex/` 选择 Codex 路由，`openai/gpt-image-2` 中的 `openai/` 选择 OpenAI 路由。省略前缀时，Magpie 按自身的路由配置选择上游。例如此前直接请求 `gpt-image-2` 时，网关实际选中了 OpenAI 路由。

查询视频模型时，访问 Magpie 的 `GET /v1/models?kind=video`。本机返回的模型列表含 `grok/grok-imagine-video-1.5`。

生图脚本通过 `IMAGE_BASE_URL` 直接连接网关，向 `/images/generations` 或 `/images/edits` 发送请求。`IMAGE_MODEL` 填网关接受的模型 ID，`--model` 可为单次调用覆盖该值。例如 `IMAGE_MODEL=openai/gpt-image-2`。`magpie-responses/openai/gpt-image-2` 会作为完整模型 ID 原样发给网关，本项目实测该写法返回 HTTP 404。[脚本实现](../scripts/image-generation/generate.py) · [环境变量示例](../../.env.example)

## 一次生图涉及两个模型

生成财神图时，DSH 通过 `magpie-responses` 运行 `codex/gpt-6.1-terra` 子 Agent。子 Agent 调用脚本，脚本再通过 Magpie 的 OpenAI 路由请求 `gpt-image-2`，网关返回 HTTP 200。要换执行任务的子 Agent 模型，改角色文件里的 `model`。要换真正绘制图片的模型，改 `IMAGE_MODEL` 或本次调用的 `--model`。
