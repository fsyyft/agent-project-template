"""建立项目的本地 Agent 入口。"""

import os
import sys
from pathlib import Path


# 路径均相对于项目根。目录链接需要在 Windows 上显式声明类型。
LINKS = (
    (".claude", ".agents", True),
    (".codex", ".agents", True),
    (".gemini", ".agents", True),
    (".github", ".agents", True),
    (".pi", ".agents", True),
    (".opencode", ".agents", True),
    (".dsh", ".agents", True),
    ("AGENTS.md", ".agents/AGENTS.md", False),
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
        raise FileExistsError(f"{link.name} 已链接到 {current_target}，预期目标为 {target}。")

    raise FileExistsError(f"{link.name} 已被现有文件或目录占用。")


def initialize_links(project_root: Path) -> None:
    """先检查所有目标和入口，再创建缺失的相对软链接。"""
    agents_directory = project_root / ".agents"
    if not agents_directory.is_dir() or agents_directory.is_symlink():
        raise OSError(f"项目需要实际目录 {agents_directory}。")

    for _, target, is_directory in LINKS:
        target_path = project_root / target
        target_exists = target_path.is_dir() if is_directory else target_path.is_file()
        if not target_exists:
            raise FileNotFoundError(f"缺少软链接目标 {target_path}。")

    pending = [
        (name, target, is_directory)
        for name, target, is_directory in LINKS
        if not link_is_ready(project_root / name, project_root / target)
    ]

    created = 0
    for name, target, is_directory in pending:
        link = project_root / name
        try:
            link.symlink_to(Path(target), target_is_directory=is_directory)
        except FileExistsError:
            # 另一个初始化进程可能在检查后创建了同一入口。
            if not link_is_ready(link, project_root / target):
                raise
        else:
            created += 1
            print(f"已创建 {name} → {target}")

    print(f"项目软链接已就绪，本次创建 {created} 个，复用 {len(LINKS) - created} 个。")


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
