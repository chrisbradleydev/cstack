#!/usr/bin/env python3
"""Run the collector at the start of every Claude Code, Codex, and Cursor session.

Adds one session-start hook to each tool's user-level hook file and keeps every other
setting. Skips a tool that has no config directory. Running it again changes nothing.
Pi uses an extension instead of a hook file. See README.md in this directory.

  install.py                 Add the hooks.
  install.py --home DIR      Use the config directories under DIR.
"""

import argparse
import json
import shlex
from pathlib import Path

COLLECTOR = Path(__file__).resolve().parent / "collect.py"
COMMAND = f"/usr/bin/env python3 {shlex.quote(str(COLLECTOR))} --remind"
MARKER = "collectors/collect.py"


def nested_hook() -> dict:
    return {"matcher": "startup|resume", "hooks": [{"type": "command", "command": COMMAND, "timeout": 20}]}


def cursor_hook() -> dict:
    return {"command": f"{COMMAND} --json cursor", "timeout": 20}


TOOLS = [
    ("Claude Code", ".claude/settings.json", "SessionStart", nested_hook, {}),
    ("Codex", ".codex/hooks.json", "SessionStart", nested_hook, {}),
    ("Cursor", ".cursor/hooks.json", "sessionStart", cursor_hook, {"version": 1}),
]


def without_collector(entry: dict):
    if MARKER in entry.get("command", ""):
        return None
    if "hooks" not in entry:
        return entry
    kept = [hook for hook in entry["hooks"] if MARKER not in hook.get("command", "")]
    return {**entry, "hooks": kept} if kept or not entry["hooks"] else None


def install(path: Path, event: str, hook: dict, defaults: dict) -> str:
    settings = json.loads(path.read_text(encoding="utf-8")) if path.exists() else dict(defaults)
    entries = settings.setdefault("hooks", {}).setdefault(event, [])
    others = [kept for kept in map(without_collector, entries) if kept is not None]
    if [*others, hook] == entries:
        return "already installed"
    settings["hooks"][event] = [*others, hook]
    temporary = path.with_name(f"{path.name}.tmp")
    temporary.write_text(json.dumps(settings, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if path.exists():
        temporary.chmod(path.stat().st_mode)
    temporary.replace(path.resolve())
    return "installed"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--home", type=Path, default=Path.home())
    home = parser.parse_args().home
    for name, file, event, make_hook, defaults in TOOLS:
        path = home / file
        result = install(path, event, make_hook(), defaults) if path.parent.is_dir() else "not on this machine"
        print(f"{name}: {result}")


if __name__ == "__main__":
    main()
