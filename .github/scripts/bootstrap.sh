#!/bin/sh
set -eu

# 将错误写到标准错误，并以非零状态退出。
die() {
  printf '%s\n' "$1" >&2
  exit 1
}

require_empty_directory() {
  # 直接匹配目录项，检查普通文件、隐藏文件和悬空软链接。
  for entry in "$project"/* "$project"/.[!.]* "$project"/..?*; do
    if [ -e "$entry" ] || [ -L "$entry" ]; then
      die "当前目录必须为空。检测到已有内容：$project"
    fi
  done
}

main() {
  if [ "$#" -gt 1 ]; then
    die '用法：sh bootstrap.sh [分支或标签]'
  fi
  ref=${1-develop}
  project=$(pwd -P)
  require_empty_directory

  # 按系统选择模板自带的项目初始化入口。
  case $(uname -s) in
    Darwin) initializer=.agents/scripts/init-project/init-macos.sh ;;
    Linux) initializer=.agents/scripts/init-project/init-linux.sh ;;
    *) die '此脚本适用于 macOS 和 Linux。Windows 请使用 bootstrap.ps1。' ;;
  esac

  command -v git >/dev/null 2>&1 || die '未找到 Git，请先安装 Git。'
  command -v bash >/dev/null 2>&1 || die '未找到 Bash，请先安装 Bash。'
  git check-ref-format "refs/heads/$ref" || die "分支或标签名称无效：$ref"

  # 清除从调用环境继承的仓库路径，保留 Git 的用户配置和网络设置。
  for variable in $(git rev-parse --local-env-vars); do
    case "$variable" in
      GIT_CONFIG|GIT_CONFIG_COUNT|GIT_CONFIG_PARAMETERS) ;;
      *) unset "$variable" ;;
    esac
  done

  # 下载到独立的临时目录，在成功、失败或中断退出时清理。
  temporary=$(mktemp -d "${TMPDIR:-/tmp}/agent-project-bootstrap.XXXXXXXX")
  trap 'rm -rf -- "$temporary"' 0
  trap 'exit 129' HUP
  trap 'exit 130' INT
  trap 'exit 143' TERM

  clone="$temporary/template"
  git clone --no-local --no-checkout --depth 1 --single-branch --branch "$ref" -- \
    https://github.com/fsyyft/agent-project-template.git "$clone"
  git -C "$clone" cat-file -e "HEAD:$initializer" || die "模板分支或标签 $ref 中缺少初始化脚本：$initializer"
  git -C "$clone" read-tree HEAD

  require_empty_directory
  # 只导出 Git 跟踪的文件，并由 Git 拒绝覆盖已占用的路径。
  git -C "$clone" checkout-index --all --prefix="$project/"
  git init --template= -- "$project"

  if bash "$project/$initializer"; then
    # 初始化成功后保留空 README，供新项目填写自己的说明。
    readme="$project/README.md"
    if [ ! -f "$readme" ] || [ -L "$readme" ]; then
      die "项目的 README 必须是普通文件：$readme"
    fi
    : > "$readme"
    printf '本地项目已初始化：%s\n' "$project"
  else
    status=$?
    printf '项目文件已保留。修复上述错误后，在项目根目录重新运行：bash %s\n' "$initializer" >&2
    exit "$status"
  fi
}

# 读完函数定义再执行，避免子命令从下载脚本的输入流读取内容。
main "$@" </dev/null
