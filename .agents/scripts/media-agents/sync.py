"""将 DSH 媒体角色按需转换为指定宿主的原生注册文件。"""

import argparse
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCES = ROOT / ".agents/agents"
SHARED_TARGET = SOURCES / "registered"
OPENCODE_TARGET = ROOT / ".agents/settings/opencode/project/agents"
HOSTS = {
    "claude": (SHARED_TARGET, ".md", ".claude/agents/registered"),
    "codex": (SHARED_TARGET, ".toml", ".codex/agents/registered"),
    "opencode": (OPENCODE_TARGET, ".md", ".opencode/agents"),
}
MARKER = "# 由 .agents/scripts/media-agents/sync.py 生成。"
ROLE_NAME = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
MODEL_ID = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./:@+#-]*")


def quote(value):
    return json.dumps(value, ensure_ascii=False)


def read_role(name):
    if not ROLE_NAME.fullmatch(name):
        raise ValueError(f"无效的角色名：{name}。")
    source = SOURCES / f"{name}.md"
    text = source.read_text(encoding="utf-8")
    opening, _, rest = text.partition("\n")
    header, closing, body = rest.partition("\n---\n")
    field, separator, value = header.partition(":")
    summary, _, instructions = body.strip().partition("\n")
    if (
        opening != "---" or not closing or field != "model" or not separator
        or not summary or not instructions.strip()
    ):
        raise ValueError(f"{source.name} 需要 model 字段、首行描述与角色正文。")

    value = value.strip()
    if value == "null":
        return None
    if len(value) >= 2 and value[0] in "\"'" and value[-1] == value[0]:
        value = value[1:-1]
    provider, _, model = value.partition("/")
    if not MODEL_ID.fullmatch(provider) or not MODEL_ID.fullmatch(model) or model.lower() in {"default", "inherit"}:
        raise ValueError(f"{source.name} 的 model 应为 provider/model 或 null。")
    return {"name": name, "description": summary, "instructions": instructions.strip(), "provider": provider, "model": model}


def registration_path(host, name):
    directory, suffix, _ = HOSTS[host]
    return directory / f"{name}{suffix}"


def registration(host, role):
    name = role["name"]
    model = role["model"]
    description = quote(role["description"])
    instructions = role["instructions"]
    if host == "codex":
        fields = [MARKER, f"name = {quote(name)}", f"description = {description}", f"model = {quote(model)}",
                  f"developer_instructions = {quote(instructions)}"]
    else:
        fields = ["---", MARKER, f"name: {name}", f"description: {description}"]
        if host == "opencode":
            fields.append("mode: subagent")
            model = f"{role['provider']}/{model}"
        fields.extend((f"model: {quote(model)}", "---", "", instructions))
    return registration_path(host, name), "\n".join((*fields, ""))


def sync(host):
    expected = {}
    for source in sorted(SOURCES.glob("*.md")):
        role = read_role(source.stem)
        if role is not None:
            path, text = registration(host, role)
            expected[path] = text

    directory, suffix, _ = HOSTS[host]
    if directory.resolve() != directory:
        raise ValueError(f"注册目录不可指向其他位置：{directory}。")
    directory.mkdir(parents=True, exist_ok=True)
    current = {}
    for path in directory.glob(f"*{suffix}"):
        if path.is_symlink() or not path.is_file():
            continue
        content = path.read_text(encoding="utf-8")
        if MARKER in content.splitlines()[:2]:
            current[path] = content

    for path in expected:
        if (path.exists() or path.is_symlink()) and path not in current:
            raise ValueError(f"注册文件已被本地文件占用：{path}。")
    for path, text in expected.items():
        if current.get(path) != text:
            path.write_text(text, encoding="utf-8")
    for path in current.keys() - expected.keys():
        if path.resolve() != path:
            raise ValueError(f"注册文件位置已变化：{path}。")
        path.unlink()
    print(f"已同步 {host} 媒体角色（{len(expected)} 份本地文件）。")


def resolve(host, name):
    role = read_role(name)
    if role is None:
        raise ValueError(f"请先在 {name}.md 中配置 model。")
    if host != "dsh":
        path, expected = registration(host, role)
        if not path.is_file() or path.read_text(encoding="utf-8") != expected:
            raise ValueError(f"{name} 的 {host} 注册待同步，请运行 sync.py --target {host}。")
        entry = ROOT / HOSTS[host][2] / path.name
        if not entry.is_file() or not entry.samefile(path):
            raise ValueError(f"{host} 的原生角色入口未就绪，请运行项目初始化。")
    print(json.dumps(role, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--target", choices=HOSTS, help="只生成所选宿主的原生注册文件。")
    action.add_argument("--resolve", nargs=2, metavar=("宿主", "角色"), help="只读检查角色和模型路由。")
    args = parser.parse_args()
    try:
        if args.target:
            sync(args.target)
        elif args.resolve:
            host, name = args.resolve
            if host not in {*HOSTS, "dsh"}:
                raise ValueError(f"不支持的宿主：{host}。")
            resolve(host, name)
        else:
            parser.print_help()
        return 0
    except (OSError, ValueError) as error:
        print(f"多媒体子 Agent 配置失败：{error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.exit(main())
