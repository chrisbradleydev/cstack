#!/usr/bin/env python3
"""Check the collector and the installer against fixture session files.

Exits 1 and names each check that fails.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOS = HERE.parent / "skills/self-optimizing-system/scripts/sos.py"
EXPECTED = [
    ("cursor", "work", "2026-12-01T10:00:00Z", "keep the vlans aligned"),
    ("pi", "/work", "2026-12-01T10:00:02.000Z", "use American English"),
    ("pi", "/work", "2026-12-01T10:00:05.000Z", "never guess the author"),
    ("claude-code", "/work", "2026-12-01T10:00:10.000Z", "please fix"),
    ("codex", "/work", "2026-12-01T10:00:22.000Z", "put the newest log on top"),
]
failures = []


def expect(label: str, actual, wanted) -> None:
    if actual != wanted:
        failures.append(f"{label}:\n  wanted {wanted}\n  got    {actual}")


def main() -> int:
    with tempfile.TemporaryDirectory() as scratch:
        home, data = Path(scratch) / "home", Path(scratch) / "data"
        shutil.copytree(HERE / "fixtures/home", home)
        env = {"PATH": os.environ["PATH"], "XDG_DATA_HOME": str(data)}

        def run(script: Path, *args: str) -> str:
            done = subprocess.run([sys.executable, "-I", str(script), *args], env=env, capture_output=True, text=True)
            expect(f"{script.name} {' '.join(args)} exits cleanly", (done.returncode, done.stderr), (0, ""))
            return done.stdout.strip()

        def collect(*args: str) -> str:
            return run(HERE / "collect.py", "--home", str(home), *args)

        expect("first run", collect(), "5 new turns")
        pending = data / "cstack/turns/pending.jsonl"
        turns = [json.loads(line) for line in pending.read_text(encoding="utf-8").splitlines()]
        expect("turns", [(turn["tool"], turn["project"], turn["timestamp"], turn["text"]) for turn in turns], EXPECTED)
        expect("the reply before a turn", turns[2]["before"], "Done. The docs use American English.")
        expect("the digest is private", oct(pending.stat().st_mode & 0o777), "0o600")
        expect("second run", collect(), "0 new turns")
        expect("too few turns for a reminder", collect("--remind"), "")

        session = home / ".pi/agent/sessions/--work--/a.jsonl"
        def say(number: int, end: str = "\n") -> str:
            return json.dumps({
                "type": "message", "timestamp": f"2026-12-02T10:00:{number:02d}.000Z",
                "message": {"role": "user", "content": f"turn {number}"},
            }) + end
        with session.open("a", encoding="utf-8") as handle:
            handle.write("".join(say(number) for number in range(25)) + say(25, ""))
        expect("a harvest is due", "30 collected user turns" in collect("--remind"), True)
        expect("one reminder a day", collect("--remind", "--json", "cursor"), "{}")
        with session.open("a", encoding="utf-8") as handle:
            handle.write("\n")
        expect("a line that was half written", collect(), "1 new turns")

        mark = run(SOS, "pending").split()[-1]
        later = [
            "DB_PASSWORD=fake-Pa55word-99", "access_token: fake0123fake0123", "Authorization: Bearer fake0123fake0123fake",
            "the error says the password is incorrect. Fix it", "half an emoji \ud83d",
        ]
        with session.open("a", encoding="utf-8") as handle:
            for number, text in enumerate(later):
                handle.write(json.dumps({
                    "type": "message", "timestamp": f"2026-12-03T10:00:{number:02d}.000Z", "message": {"role": "user", "content": text},
                }) + "\n")
        expect("credentials are dropped, and prose and broken text are kept", collect(), "2 new turns")
        transcript = home / ".cursor/projects/work/agent-transcripts/e/e.jsonl"
        with transcript.open("a", encoding="utf-8") as handle:
            for text in ["yes", "other", "yes"]:
                handle.write(json.dumps({"role": "user", "message": {"content": f"<user_query>{text}</user_query>"}}) + "\n")
        expect("repeated words without a timestamp", collect(), "3 new turns")
        expect("harvest up to the mark", run(SOS, "harvested", mark), "31 turns marked as harvested, 5 still pending")
        again = subprocess.run([sys.executable, "-I", str(SOS), "harvested", mark], env=env, capture_output=True, text=True)
        expect("a second harvest of the same turns is refused", again.returncode, 1)
        os.utime(transcript)
        (data / "cstack/turns/collector.json").unlink()
        expect("harvested turns stay harvested", collect(), "0 new turns")

        with session.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps({
                "type": "message", "timestamp": "2026-12-05T10:00:00.000Z", "message": {"role": "user", "content": "a late turn"},
            }) + "\n")
        no_time = (
            "import runpy, sys; collector = runpy.run_path(sys.argv[1]); "
            "collector['main'].__globals__['TIME_BUDGET_SECONDS'] = -1; sys.argv = sys.argv[1:]; collector['main']()"
        )
        stopped = subprocess.run(
            [sys.executable, "-I", "-c", no_time, str(HERE / "collect.py"), "--home", str(home)],
            env=env, capture_output=True, text=True,
        )
        expect("a run that is out of time stops", stopped.stdout.strip(), "0 new turns")
        expect("the next run picks up where it stopped", collect(), "1 new turns")

        scripted = home / ".codex/sessions/scripted.jsonl"
        for source in ["exec", {"subagent": {"depth": 1}}]:
            scripted.write_text("".join(json.dumps(entry) + "\n" for entry in [
                {"type": "session_meta", "payload": {"id": "s", "cwd": "/work", "source": source}},
                {"type": "response_item", "timestamp": "2026-12-04T10:00:00Z", "payload": {
                    "type": "message", "role": "user", "content": [{"type": "input_text", "text": f"machine prompt {source}"}]}},
            ]), encoding="utf-8")
            expect(f"an unattended Codex run ({source})", collect(), "0 new turns")

        (home / ".claude/settings.json").write_text('{"model": "x", "hooks": {"Stop": []}}', encoding="utf-8")
        run(HERE / "install.py", "--home", str(home))
        first = (home / ".claude/settings.json").read_text(encoding="utf-8")
        settings = json.loads(first)
        expect("other settings survive", (settings["model"], settings["hooks"]["Stop"]), ("x", []))
        expect("one hook", len(settings["hooks"]["SessionStart"]), 1)
        run(HERE / "install.py", "--home", str(home))
        expect("a second install", (home / ".claude/settings.json").read_text(encoding="utf-8"), first)
        shared = {"hooks": {"SessionStart": [{"hooks": [
            {"type": "command", "command": "/old/collectors/collect.py --remind"}, {"type": "command", "command": "my-own-hook"},
        ]}]}}
        (home / ".claude/settings.json").write_text(json.dumps(shared), encoding="utf-8")
        run(HERE / "install.py", "--home", str(home))
        merged = (home / ".claude/settings.json").read_text(encoding="utf-8")
        expect("a hook that shares an entry survives", ("my-own-hook" in merged, "/old/" in merged), (True, False))
    print("\n".join(failures) or "collector checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
