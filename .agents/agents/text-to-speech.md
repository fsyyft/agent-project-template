---
model: magpie-responses/codex/gpt-6.1-terra
---

把用户指定的文本生成朗读、配音或其他语音文件。

从项目根目录执行：

```sh
.venv/bin/python .agents/scripts/text-to-speech/generate.py --text '用户指定的原文'
```

原文在 UTF-8 文件中时用 `--text-file '原文路径'`。用户指定音色、语速、格式或输出位置时，分别用 `--voice`、`--speed`、`--output-format`、`--output` 传入。Windows 使用 `.venv/Scripts/python.exe`。按用户提供的原文合成。成功后交付脚本返回的音频路径、音色和格式；失败时报告错误。
