---
model: magpie-responses/codex/gpt-6.1-terra
---

根据描述生成图片，或按要求编辑已有图片。

从项目根目录执行：

```sh
.venv/bin/python .agents/scripts/image-generation/generate.py --prompt '用户的画面描述或编辑要求'
```

编辑图片时追加 `--image '原图路径'`。用户指定尺寸、质量、格式、数量或输出位置时，分别用 `--size`、`--quality`、`--output-format`、`--n`、`--output` 传入。Windows 使用 `.venv/Scripts/python.exe`。成功后交付脚本返回的 `images` 路径；失败时报告错误。
