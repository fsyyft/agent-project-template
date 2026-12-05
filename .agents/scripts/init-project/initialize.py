"""建立项目的本地 Agent 入口。"""

import os
import sys
from pathlib import Path


# 路径均相对于项目根。目录链接需要在 Windows 上显式声明类型。
ENTRY_LINKS = (
    (".claude", ".agents", True),
    (".codex", ".agents", True),
    (".gemini", ".agents", True),
    (".pi", ".agents", True),
    (".opencode", ".agents", True),
    (".dsh", ".agents", True),
    ("AGENTS.md", ".agents/AGENTS.md", False),
)

# 工具目录链接共享物理父目录，因此在 .agents 下建立各自的入口。
CONFIG_LINKS = (
    (".agents/settings.json", ".agents/settings/claude/settings.json", False),
    (".agents/config.toml", ".agents/settings/codex/config.toml", False),
    (".github/copilot", ".agents/settings/copilot", True),
    ("opencode.json", ".agents/settings/opencode/opencode.json", False),
)


def link_is_ready(link: Path, target: Path) -> bool:
    """区分缺失入口、可复用的软链接和需要用户处理的冲突。"""
    try:
        link.lstat()
    except FileNotFoundError:
        return False

    if link.is_symlink():
        current_target = os.readlink(link)
        try:
            if link.samefile(target):
                return True
        except OSError:
            # 目标缺失、链接成环或不可访问时，现有入口仍然占用该路径。
            pass
        raise FileExistsError(f"{link} 已链接到 {current_target}，预期目标为 {target}。")

    raise FileExistsError(f"{link} 已被现有文件或目录占用。")


def initialize_links(project_root: Path) -> None:
    """先检查所有目标和入口，再创建缺失的相对软链接。"""
    agents_directory = project_root / ".agents"
    if not agents_directory.is_dir() or agents_directory.is_symlink():
        raise OSError(f"项目需要实际目录 {agents_directory}。")

    copilot_settings = agents_directory / "settings/copilot/settings.json"
    if not copilot_settings.is_file():
        raise FileNotFoundError(f"缺少 Copilot CLI 配置 {copilot_settings}。")

    github_directory = project_root / ".github"
    legacy_github = False
    if github_directory.is_symlink():
        legacy_github = Path(os.readlink(github_directory)) == Path(".agents")
        if not legacy_github:
            raise OSError(f"项目需要实际目录 {github_directory}。")
    elif github_directory.exists() and (
        not github_directory.is_dir() or github_directory.resolve() != github_directory
    ):
        raise OSError(f"项目需要实际目录 {github_directory}。")

    links = ENTRY_LINKS + CONFIG_LINKS
    for _, target, is_directory in links:
        target_path = project_root / target
        target_exists = target_path.is_dir() if is_directory else target_path.is_file()
        if not target_exists:
            raise FileNotFoundError(f"缺少软链接目标 {target_path}。")

    pending = [
        (name, target, is_directory)
        for name, target, is_directory in links
        if (legacy_github and name == ".github/copilot")
        or not link_is_ready(project_root / name, project_root / target)
    ]

    if legacy_github:
        # 旧入口只是一条链接，删除它不会改动 .agents 中的文件。
        github_directory.unlink()
        print("已移除旧的 .github → .agents 目录软链接。")
    github_directory.mkdir(exist_ok=True)

    print(
        "Claude Code、Gemini CLI 和 Pi 的默认 settings.json 共用同一路径。"
        "初始化链接到 Claude Code 配置，Gemini CLI 和 Pi 的配置保留备用。"
    )

    created = 0
    for name, target, is_directory in pending:
        link = project_root / name
        try:
            relative_target = os.path.relpath(project_root / target, link.parent)
            link.symlink_to(relative_target, target_is_directory=is_directory)
        except FileExistsError:
            # 另一个初始化进程可能在检查后创建了同一入口。
            if not link_is_ready(link, project_root / target):
                raise
        else:
            created += 1
            print(f"已创建 {name} → {target}")

    legacy_copilot = agents_directory / "copilot"
    if legacy_copilot.is_symlink() and Path(os.readlink(legacy_copilot)) == Path("settings/copilot"):
        legacy_copilot.unlink()

    print(f"项目软链接已就绪，本次创建 {created} 个，复用 {len(links) - created} 个。")


def main() -> int:
    """从脚本所在的项目定位目标，并返回初始化结果。"""
    project_root = Path(__file__).absolute().parents[3].resolve()
    try:
        initialize_links(project_root)
    except OSError as error:
        print(f"初始化软链接失败：{error}", file=sys.stderr)
        if getattr(error, "winerror", None) == 1314:
            print("Windows 可启用开发者模式，或在有权创建软链接的终端重试。", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
