#!/usr/bin/env bash
set -euo pipefail

# 从脚本位置定位仓库，允许在其他目录发起初始化。
script_directory=$(CDPATH='' cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
cd -- "$script_directory/../../.."
project_root=$(pwd -P)
venv_directory="$project_root/.venv"
venv_python="$venv_directory/bin/python"

# 串行准备环境，避免其他入口使用尚未准备好的虚拟环境。
setup_lock="$project_root/.venv-setup.lock"
if ! mkdir -- "$setup_lock"; then
  printf '无法取得环境准备锁，请检查 %s。\n' "$setup_lock" >&2
  exit 1
fi
trap 'rmdir -- "$setup_lock"' EXIT

# 只创建缺失的虚拟环境。
if [[ ! -e "$venv_directory" && ! -L "$venv_directory" ]]; then
  if ! command -v python3 >/dev/null 2>&1; then
    printf '%s\n' '找不到 python3，无法创建项目虚拟环境。' >&2
    exit 1
  fi
  python3 -m venv "$venv_directory"
fi

if [[ ! -f "$venv_directory/pyvenv.cfg" || ! -x "$venv_python" ]]; then
  printf '现有虚拟环境不可用，请检查 %s。\n' "$venv_directory" >&2
  exit 1
fi

# 使用根目录的依赖清单，空清单可直接跳过。
if [[ -s requirements.txt ]]; then
  "$venv_python" -m pip install -r requirements.txt
fi

rmdir -- "$setup_lock"
trap - EXIT

# 直接运行与启动脚本同目录的 Python 业务入口。
exec "$venv_python" "$script_directory/initialize.py" "$@"
