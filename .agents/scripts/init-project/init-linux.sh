#!/usr/bin/env bash
set -euo pipefail

# Linux 入口，交由共用脚本准备 Python 环境并启动初始化。
exec bash "$(dirname -- "${BASH_SOURCE[0]}")/init-unix.sh" "$@"
