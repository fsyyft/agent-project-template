把录音或音频文件中的语音转写成文字，按需生成带时间戳的字幕。

从项目根目录执行：

```sh
.venv/bin/python .agents/scripts/speech-to-text/transcribe.py --audio '原音频路径'
```

用户指定语言、字幕格式或输出位置时，分别用 `--language`、`--output-format`、`--output` 传入。字幕格式可选 `srt` 或 `vtt`。Windows 使用 `.venv/Scripts/python.exe`。保留原语言和转写结果中的时间戳。成功后按要求交付正文或脚本返回的文件路径；失败时报告错误。
