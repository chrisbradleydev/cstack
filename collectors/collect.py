#!/usr/bin/env python3
"""Collect the user's turns from every agent tool on this machine.

Reads the session files that Pi, Claude Code, Codex, and Cursor write, and appends each
new user turn to the pending digest that the self-optimizing-system skill harvests.
Session files are only read. A turn that holds a credential is dropped, not redacted.

  collect.py                 Collect, and print the number of new turns.
  collect.py --remind        Collect, then print a reminder for the agent when a harvest
                             is due. Prints nothing otherwise.
  collect.py --remind --json FORMAT
                             Print the reminder as the JSON that a tool's session-start
                             hook expects. FORMAT is "cursor".
  collect.py --home DIR      Read the session files under DIR instead of the home directory.

Uses only the Python standard library (3.9 or later).
"""

import argparse
import datetime as dt
import importlib.util
import json
import os
import re
import sys
import time
from pathlib import Path

SOS_PATH = Path(__file__).resolve().parent.parent / "skills/self-optimizing-system/scripts/sos.py"
SPEC = importlib.util.spec_from_file_location("sos", SOS_PATH)
sos = importlib.util.module_from_spec(SPEC)
sys.dont_write_bytecode = True
SPEC.loader.exec_module(sos)

MAX_TEXT = 12000
MAX_BEFORE = 600
TIME_BUDGET_SECONDS = 8
REMIND_AT_TURNS = 25
REMIND_EVERY = dt.timedelta(hours=20)
CREDENTIAL = re.compile(
    r"-----BEGIN [A-Z ]*PRIVATE KEY|\bgh[pousr]_\w{20}|\bgithub_pat_\w{20}|\bglpat-[\w-]{16}|\bsk-[\w-]{20}"
    r"|\b(?:AKIA|ASIA)[0-9A-Z]{16}|\bxox[abprs]-[\w-]{10}|\bhvs\.\w{20}|\bhf_\w{20}|\beyJ[\w-]{10,}\.[\w-]{10,}\."
    r"|://[^/\s:@]+:[^/\s@]{4,}@"
    r"|\bbearer\s+[\w.~+/-]{16,}|\bauthorization[\"']?\s*:\s*\S+\s+\S{8,}"
    r"|(?:password|passwd|passphrase|secret|token|api[ _-]?key|access[ _-]?key)[\w-]*[\"']?\s*[:=]\s*[\"']?[^\s\"']{8,}"
    r"|(?:password|passwd|passphrase|secret|token|api[ _-]?key|access[ _-]?key)\s+is\s+[\"']?(?=\S*\d)\S{8,}",
    re.I,
)
SECRET_NAME = re.compile(r"PASSWORD|SECRET|TOKEN|API_KEY|ACCESS_KEY|TOTP", re.I)
INJECTED_BLOCK = re.compile(
    r"<(system-reminder|system_reminder|skill|manually_attached_skills|attached_files|open_and_recently_viewed_files|"
    r"environment_context|user_info|timestamp|mcp_server_catalog|available_subagent_types)\b[^>]*>.*?</\1>",
    re.S,
)
PASTE = re.compile(r"<pasted_content\b[^>]*>(.*?)</pasted_content\b[^>]*>", re.S)
INJECTED_TURN = re.compile(
    r"\s*(?:<(?:command-|local-command|bash-|task-notification|user_shell_command|user_instructions|turn_aborted|teammate-message)"
    r"|\[Request interrupted|# AGENTS\.md instructions|Caveat: The messages below|This session is being continued from"
    r"|Briefly inform the user about the task result and perform|Perform any necessary follow-up actions in response to the subagent"
    r"|Implement the plan as specified, it is attached for your reference)"
)
UNATTENDED = {"sdk-cli", "sdk-ts", "sdk-py"}
USER_QUERY = re.compile(r"<user_query>(.*?)(?:</user_query>|\Z)", re.S)
SPOKEN_TIME = re.compile(r"<timestamp>\w+, (\w{3}) (\d+), (\d{4}), (\d+):(\d\d) ([AP]M) \(UTC([+-]\d+)?(?::(\d\d))?\)</timestamp>")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if not isinstance(content, list):
        return ""
    return "\n".join(
        part["text"] for part in content
        if isinstance(part, dict) and part.get("type") in {"text", "input_text", "output_text"} and isinstance(part.get("text"), str)
    )


def own_words(text: str) -> str:
    text = INJECTED_BLOCK.sub("", text)
    typed = PASTE.sub("", text).strip()
    return typed or PASTE.sub(r"\1", text).strip()


def encodable(text: str) -> str:
    return text.encode("utf-8", "replace").decode("utf-8")


def utc(moment: dt.datetime) -> str:
    return moment.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_pi(entry, state):
    if entry.get("type") == "session":
        state["session"], state["project"] = entry.get("id"), entry.get("cwd")
    if entry.get("type") != "message":
        return None
    message = entry["message"]
    return message.get("role"), text_of(message.get("content")), entry.get("timestamp")


def read_claude_code(entry, state):
    if entry.get("type") not in {"user", "assistant"} or entry.get("isMeta") or entry.get("isSidechain"):
        return None
    if entry.get("entrypoint") in UNATTENDED:
        return None
    if entry.get("isCompactSummary") or (entry.get("origin") or {}).get("kind", "human") != "human":
        return None
    state["session"], state["project"] = entry.get("sessionId"), entry.get("cwd")
    return entry["type"], text_of(entry["message"].get("content")), entry.get("timestamp")


def read_codex(entry, state):
    payload = entry.get("payload") or {}
    if entry.get("type") == "session_meta":
        state["session"], state["project"] = payload.get("id"), payload.get("cwd")
        state["unattended"] = payload.get("source") == "exec" or isinstance(payload.get("source"), dict)
    if state.get("unattended") or entry.get("type") != "response_item" or payload.get("type") != "message":
        return None
    return payload.get("role"), text_of(payload.get("content")), entry.get("timestamp")


def read_cursor(entry, state):
    text = text_of((entry.get("message") or {}).get("content"))
    if entry.get("role") != "user":
        return entry.get("role"), text, None
    spoken = SPOKEN_TIME.search(text)
    timestamp = None
    if spoken:
        month, day, year, hour, minute, half, offset, offset_minutes = spoken.groups()
        hours = int(offset or 0)
        zone = dt.timezone(dt.timedelta(hours=hours, minutes=int(offset_minutes or 0) * (-1 if hours < 0 else 1)))
        timestamp = utc(dt.datetime(
            int(year), MONTHS.index(month) + 1, int(day), int(hour) % 12 + (12 if half == "PM" else 0), int(minute), tzinfo=zone))
    query = USER_QUERY.search(text)
    return "user", query.group(1) if query else "", timestamp


def pi_sessions(home: Path) -> Path:
    if os.environ.get("PI_CODING_AGENT_SESSION_DIR"):
        return Path(os.environ["PI_CODING_AGENT_SESSION_DIR"]).expanduser()
    return home / ".pi/agent/sessions"


def sources(home: Path):
    pi = pi_sessions(home)
    yield "pi", read_pi, [*pi.glob("*.jsonl"), *pi.glob("*/*.jsonl")]
    yield "claude-code", read_claude_code, (home / ".claude/projects").glob("*/*.jsonl")
    yield "codex", read_codex, (home / ".codex/sessions").glob("**/*.jsonl")
    yield "cursor", read_cursor, (home / ".cursor/projects").glob("*/agent-transcripts/*/*.jsonl")


def known_secrets() -> list:
    return [value for name, value in os.environ.items() if SECRET_NAME.search(name) and len(value) >= 8 and not value.startswith("/")]


def holds_secret(text: str, secrets: list) -> bool:
    return bool(CREDENTIAL.search(text)) or any(secret in text for secret in secrets)


def new_turns(tool: str, read, path: Path, state: dict, secrets: list, deadline: float):
    size = path.stat().st_size
    if size < state.get("offset", 0):
        state.clear()
    if size == state.get("offset", 0):
        return
    with path.open("rb") as handle:
        handle.seek(state.get("offset", 0))
        for line in handle:
            if not line.endswith(b"\n") or time.monotonic() > deadline:
                break
            start = state.get("offset", 0)
            state["offset"] = start + len(line)
            try:
                found = read(json.loads(line), state)
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
            if not found:
                continue
            role, text, timestamp = found
            is_secret = holds_secret(text, secrets)
            text = encodable(own_words(text))
            if not text or role not in {"user", "assistant"}:
                continue
            if role == "assistant":
                state["before"] = "" if is_secret else text[-MAX_BEFORE:]
                continue
            if is_secret or INJECTED_TURN.match(text):
                continue
            turn = {
                "session": str(state.get("session") or path.stem),
                "timestamp": timestamp or utc(dt.datetime.fromtimestamp(path.stat().st_mtime, dt.timezone.utc)),
                "project": str(state.get("project") or path.parents[2].name),
                "text": text[:MAX_TEXT],
                "before": state.get("before", ""),
                "tool": tool,
            }
            if tool == "cursor":
                turn["id"] = f"{path.stem}:{start}"
            yield turn


def collect(home: Path, state: dict) -> int:
    secrets = known_secrets()
    deadline = time.monotonic() + TIME_BUDGET_SECONDS
    seen = {sos.turn_key(turn) for path in sos.turn_files() for turn in sos.read_turns(path)}
    files = state.setdefault("files", {})
    found = []
    for tool, read, paths in sources(home):
        for path in sorted(paths):
            try:
                for turn in new_turns(tool, read, path, files.setdefault(str(path), {}), secrets, deadline):
                    if sos.turn_key(turn) not in seen:
                        seen.add(sos.turn_key(turn))
                        found.append(turn)
            except OSError as err:
                print(f"{path}: {err}", file=sys.stderr)
    found.sort(key=lambda turn: turn["timestamp"])
    sos.append_pending(found)
    return len(found)


def reminder(state: dict, now: dt.datetime):
    waiting = len(sos.read_turns(sos.pending_file()))
    last = state.get("remindedAt")
    if waiting < REMIND_AT_TURNS or (last and now - dt.datetime.fromisoformat(last) < REMIND_EVERY):
        return None
    state["remindedAt"] = now.isoformat()
    return (
        f"The self-optimizing-system skill has {waiting} collected user turns that nobody has harvested. "
        "Do the user's task first. When it is done, and before your final report, follow the skill's "
        "\"Harvest\" section, and give the result one line in that report. "
        "If the user only asked a quick question, answer it and leave the harvest for a later session."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--remind", action="store_true")
    parser.add_argument("--json", choices=["cursor"])
    parser.add_argument("--home", type=Path, default=Path.home())
    args = parser.parse_args()
    with sos.turns_lock():
        state_path = sos.turns_dir() / "collector.json"
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            state = {}
        count = collect(args.home, state)
        message = f"{count} new turns"
        if args.remind:
            is_unattended = os.environ.get("CLAUDE_CODE_ENTRYPOINT") in UNATTENDED
            message = None if is_unattended else reminder(state, dt.datetime.now(dt.timezone.utc))
        sos.write_private(state_path, json.dumps(state))
    if args.json == "cursor":
        print(json.dumps({"additional_context": message} if message else {}))
    elif message:
        print(message)
    return 0


if __name__ == "__main__":
    sys.exit(main())
