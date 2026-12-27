#!/usr/bin/env python3
"""Read and write the self-optimizing-system archive.

Uses only the Python standard library (3.9 or later), so it runs under any agent tool.

  sos.py dir                          Print the archive directory, creating it.
  sos.py write KIND SLUG [FILE]       Write one artifact from JSON in FILE or stdin.
  sos.py check [FILE ...]             Validate artifacts. Defaults to the whole archive.
  sos.py list [--kind K] [--since T] [--signals]
                                      Print one line per artifact: file, status, and
                                      summary, or the signal with --signals.
  sos.py pending                      Print the pending digest's path, how many turns wait
                                      in it, and the mark of the last one.
  sos.py harvested MARK               Move the pending turns up to that mark out of the
                                      pending digest, once you have harvested them.
  sos.py digest [FILE] [--out DIR] [--slices N] [--max-go-words N]
                                      Validate a digest (the pending one by default),
                                      drop turns already archived,
                                      split the rest into even slices, and count
                                      go-word turns (written to DIR/go-words.jsonl).
                                      Exits 1 when they exceed --max-go-words.
  sos.py closers [FILE]               Print each sentence in the last two paragraphs of a
                                      reply (FILE or stdin) that asks the user for a
                                      word on a routine step. Exits 1 if any.
  sos.py notes PATH ...               Print each memory note (a .md file, or every .md
                                      in a directory) that makes the agent wait on the
                                      user without a quote of the user stating that
                                      wait. Exits 1 if any.
  sos.py selftest FILE                Run closers or notes over each fixture line
                                      {"check", "text", "flag"} and exit 1 on a mismatch.

The archive is $CSTACK_ARCHIVE if set, else ${XDG_DATA_HOME:-~/.local/share}/cstack/archive.
Collected turns wait in the `turns` directory next to the archive.

The JSON for `write` has the archive's own shape, minus what the script adds:
  {"data": {"summary": ..., "signal": ..., "context": ..., "outcome": ...},
   "metadata": {"annotations": {"priority": "high"}}}
The script sets data.kind and metadata.creationTimestamp.

Exits 0 on success and 1 on any failure, including invalid lines in a digest.
"""

import argparse
import contextlib
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import sys
from pathlib import Path

SHARED_KEYS = ["kind", "summary", "signal", "context", "outcome"]
PROPOSAL_KEYS = ["proposalType", "title", "rationale", "draft", "evidence", "noveltyCheck"]
KINDS = {"interaction", "proposal"}
UTC_STAMP = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")
RFC3339 = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")
SLUG = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FILENAME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}-\d{2}-\d{2}Z-(interaction|proposal)-[a-z0-9-]+\.json$")
DIGEST_KEYS = {"session", "timestamp", "project", "text"}
SUBSTRING_MATCH_MIN_CHARS = 24
GO_WORDS = {
    "merge", "merge it", "land it", "land", "ship it", "ship", "proceed", "go", "go ahead", "do it", "write it",
    "commit", "push", "push it", "promote", "continue", "approved", "approve", "lgtm", "run it",
    "proceed with recommendations", "proceed with recommendation",
    "proceed with the recommendations", "proceed with all recommendations",
    "proceed with your recommendations",
}
TARGET_VERBS = {"merge", "land", "ship", "promote", "push", "approve", "approved"}
NOT_TARGETS = {"failed", "fails", "failing", "conflict", "conflicts", "error", "errors", "blocked", "broke", "broken", "status"}
CLOSER = re.compile(
    r"\bsay [\"'“][^\"'”]{1,40}[\"'”],? (?:and i\b|to\b|when you(?:'re| are)? (?:want|ready)|if you want)"
    r"|\bsay the word\b"
    r"|\b(?:shall|should) i\b[^.?]*\?"
    r"|\b(?:do you )?want me to\b"
    r"|\bwant the [^.?]{1,40}\?"
    r"|\bif you(?:'d)? (?:want|like)\b[^.]*\bi(?:'ll| will| can(?!'t|not))\b"
    r"|\bi(?:'ll| will| can(?!'t|not))\b[^.]*\bif you(?:'d)? (?:want|like)\b"
    r"|\bready when you are\b"
    r"|\bgo ahead with\b[^.?]*\?"
    r"|\btell me to go ahead\b"
    r"|\breply \**go\**"
    r"|\b(?:until|only when) you say\b"
    r"|\bwaiting for your (?:word|go|ok|okay|approval|[\"'“])"
    r"|\bstill needs (?:a|your) [\"'“]"
    r"|\blet me know\b"
    r"|\b(?:after|once|when) you merge\b[^.]*,? i(?:'ll| will)\b",
    re.I,
)
USAGE_LIMIT = re.compile(r"\busage limit\b|\bhit your [^.]*limit\b|\blimit\b[^.]*\bresets\b", re.I)
WRITING_PASS = re.compile(r"^/?(?:(?:please )?(?:run|do|apply)(?: a| the)? )?(?:technical[- ]writing|writing pass|unslop)\b", re.I)
GATE = re.compile(
    r"only (?:when|if) (?:asked|told|(?:the user|the owner|you|they) (?:asks?|says?|approves?|tells?))"
    r"|ask (?:the user )?(?:first|before)|without asking|until approved|approval from"
    r"|wait (?:for|until) (?:the user|approval|their|your|the owner)"
    r"|until (?:the user|you|they) says?"
    r"|(?:user|owner) (?:runs|merges|applies) (?:it|them|the|this|these|those|every|any|all|sudo|root)\b"
    r"|runs? \w+ themselves|your call|on (?:their|your) word",
    re.I,
)
STATES_A_WAIT = re.compile(r"\b(?:ask|asks|asked|wait|until|only|before|hold|stop|approv\w*|permission|for now|otherwise|myself|when i say)\b", re.I)
NAMES_A_STOP_CASE = re.compile(r"\bcase [1-5]\b", re.I)
ONLY_THE_USER_HAS = re.compile(r"only the user (?:has|holds|knows)|credential|password|passphrase|second factor|hardware|physical", re.I)
QUOTE = re.compile(r"[\"“]([^\"”\n]{12,})[\"”]")


def die(message: str):
    sys.exit(message)


def archive_dir() -> Path:
    if os.environ.get("CSTACK_ARCHIVE"):
        path = Path(os.environ["CSTACK_ARCHIVE"]).expanduser()
    else:
        base = os.environ.get("XDG_DATA_HOME") or "~/.local/share"
        path = Path(base).expanduser() / "cstack" / "archive"
    try:
        path.mkdir(parents=True, exist_ok=True)
    except OSError as err:
        die(f"cannot create the archive directory {path}: {err}")
    return path


def turns_dir() -> Path:
    path = archive_dir().parent / "turns"
    path.mkdir(mode=0o700, exist_ok=True)
    return path


def pending_file() -> Path:
    return turns_dir() / "pending.jsonl"


def turn_files() -> list:
    return sorted(turns_dir().glob("*.jsonl"))


@contextlib.contextmanager
def turns_lock():
    with (turns_dir() / ".lock").open("w") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def read_turns(path: Path) -> list:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def turn_key(turn: dict) -> str:
    identity = turn.get("id") or f"{turn['timestamp'][:19]}\0{turn['text']}"
    return hashlib.sha256(identity.encode("utf-8", "surrogatepass")).hexdigest()[:16]


def write_private(path: Path, text: str) -> None:
    temporary = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    with open(os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w", encoding="utf-8") as handle:
        handle.write(text)
    temporary.replace(path)


def write_turns(path: Path, turns: list) -> None:
    write_private(path, "".join(json.dumps(turn) + "\n" for turn in turns))


def append_pending(turns: list) -> None:
    if turns:
        write_turns(pending_file(), read_turns(pending_file()) + turns)


def normalize(text: str) -> str:
    return " ".join(text.lower().split())


def quotes(signal: str) -> list:
    return [q for q in (part.strip() for part in signal.split(" | ")) if q]


def is_string_map(value) -> bool:
    return isinstance(value, dict) and all(isinstance(v, str) for v in value.values())


def artifact_errors(doc) -> list:
    if not isinstance(doc, dict) or set(doc) - {"data", "metadata"}:
        return ["top level must be an object with only 'data' and 'metadata'"]
    errors = []
    data = doc.get("data", {})
    meta = doc.get("metadata", {})
    if not is_string_map(data):
        errors.append("data must map strings to strings")
        data = {}
    if not isinstance(meta, dict) or set(meta) - {"annotations", "creationTimestamp"}:
        errors.append("metadata may hold only 'annotations' and 'creationTimestamp'")
        meta = {}
    if not is_string_map(meta.get("annotations", {})):
        errors.append("metadata.annotations must map strings to strings")
    if not UTC_STAMP.match(str(meta.get("creationTimestamp", ""))):
        errors.append("metadata.creationTimestamp must be RFC3339 in UTC, ending in Z")
    if data.get("kind") not in KINDS:
        errors.append("data.kind must be 'interaction' or 'proposal'")
    required = SHARED_KEYS + (PROPOSAL_KEYS if data.get("kind") == "proposal" else [])
    errors += [f"data.{key} is missing or empty" for key in required if not data.get(key, "").strip()]
    return errors


def read_json(path: Path):
    try:
        with path.open(encoding="utf-8") as handle:
            return json.load(handle)
    except FileNotFoundError:
        die(f"{path}: no such file")
    except (OSError, ValueError) as err:
        raise ValueError(f"unreadable: {err}") from err


def archived_signals() -> set:
    signals = set()
    for path in archive_dir().glob("*.json"):
        try:
            signals.add(normalize(read_json(path)["data"]["signal"]))
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return signals


def already_archived(text: str, signals: set) -> bool:
    if not text:
        return False
    for signal in signals:
        if text in quotes(signal) or (len(text) >= SUBSTRING_MATCH_MIN_CHARS and text in signal):
            return True
    return False


def go_word(text: str):
    text = normalize(text).rstrip(".!")
    if text.endswith("?"):
        return None
    text = re.sub(r",?\s+please$", "", text)
    text = re.sub(r"^(ok(ay)?|yes|resume),?\s+", "", text)
    words = text.split()
    if not words or len(words) > 5:
        return None
    phrase = " ".join(words)
    if phrase in GO_WORDS:
        return phrase
    phrase = " ".join(words[:-1])
    if phrase in TARGET_VERBS and words[-1] not in NOT_TARGETS:
        return phrase
    return None


def closers(reply: str) -> list:
    paragraphs = [part for part in re.split(r"\n\s*\n", reply.strip()) if part.strip()]
    if not paragraphs:
        return []
    ending = "\n".join(paragraphs[-2:])
    sentences = re.split(r"(?<=[.?!])\s+|\n", ending)
    return [sentence.strip() for sentence in sentences if CLOSER.search(sentence)]


def unquoted_gates(text: str) -> list:
    units = []
    for paragraph in re.split(r"\n\s*\n", text):
        lines = [line for line in paragraph.splitlines() if not line.lstrip().startswith(("description:", "name:"))]
        if any(line.lstrip().startswith("- ") for line in lines):
            units.extend([line] for line in lines)
        else:
            units.append(lines)
    problems = []
    for unit in units:
        said = QUOTE.findall("\n".join(unit))
        for line in unit:
            if not GATE.search(line) or (NAMES_A_STOP_CASE.search(line) and (QUOTE.search(line) or ONLY_THE_USER_HAS.search(line))):
                continue
            if not said:
                problems.append(f"no quote of the user: {line.strip()}")
            elif not any(STATES_A_WAIT.search(quote) for quote in said):
                problems.append(f"no quote states this wait: {line.strip()}")
    return problems


def split_sessions_evenly(sessions: dict, count: int) -> list:
    total = sum(len(turns) for turns in sessions.values())
    share = max(1, -(-total // count))
    pieces = [turns[i:i + share] for turns in sessions.values() for i in range(0, len(turns), share)]
    slices = [[] for _ in range(count)]
    for piece in sorted(pieces, key=len, reverse=True):
        min(slices, key=len).extend(piece)
    return slices


def cmd_dir(_args) -> int:
    print(archive_dir())
    return 0


def cmd_write(args) -> int:
    if args.kind not in KINDS:
        die(f"KIND must be one of {sorted(KINDS)}")
    if not SLUG.match(args.slug):
        die("SLUG must be lowercase letters, digits, and single hyphens")
    try:
        payload = read_json(Path(args.file)) if args.file else json.load(sys.stdin)
    except ValueError as err:
        die(f"not written: input is not valid JSON ({err})")
    if not isinstance(payload, dict) or set(payload) - {"data", "metadata"}:
        die("not written: input must be an object with only 'data' and 'metadata'")
    meta = payload.get("metadata", {})
    if not isinstance(meta, dict) or set(meta) - {"annotations"}:
        die("not written: input metadata may hold only 'annotations'; the script sets the timestamp")
    data = payload.get("data", {})
    if not isinstance(data, dict):
        die("not written: data must be an object")
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    doc = {
        "data": {**data, "kind": args.kind},
        "metadata": {
            "creationTimestamp": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "annotations": dict(meta.get("annotations", {})),
        },
    }
    if args.kind == "proposal":
        doc["metadata"]["annotations"].setdefault("status", "pending")
    errors = artifact_errors(doc)
    if errors:
        die("not written:\n  " + "\n  ".join(errors))
    seen = archived_signals()
    repeats = [q for q in quotes(normalize(doc["data"]["signal"])) if already_archived(q, seen)]
    if repeats:
        die("not written: already archived: " + " | ".join(repeats))
    path = archive_dir() / f"{now.strftime('%Y-%m-%dT%H-%M-%SZ')}-{args.kind}-{args.slug}.json"
    if path.exists():
        die(f"not written: {path} already exists")
    path.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(path)
    return 0


def cmd_check(args) -> int:
    paths = [Path(p) for p in args.files] or sorted(archive_dir().glob("*.json"))
    failed = 0
    for path in paths:
        try:
            doc = read_json(path)
            errors = artifact_errors(doc)
        except ValueError as err:
            doc, errors = None, [str(err)]
        match = FILENAME.match(path.name)
        if not match:
            errors.append("filename must be YYYY-MM-DDTHH-MM-SSZ-<kind>-<slug>.json")
        elif isinstance(doc, dict) and isinstance(doc.get("data"), dict) and doc["data"].get("kind") != match.group(1):
            errors.append(f"filename says {match.group(1)} but data.kind differs")
        for error in errors:
            print(f"{path.name}: {error}")
        failed += bool(errors)
    print(f"{len(paths) - failed} of {len(paths)} artifacts valid")
    return 1 if failed else 0


def cmd_list(args) -> int:
    if args.since and not UTC_STAMP.match(args.since):
        die("--since must be RFC3339 in UTC, for example 2026-11-01T00:00:00Z")
    for path in sorted(archive_dir().glob("*.json")):
        try:
            doc = read_json(path)
            data = doc["data"]
            meta = doc.get("metadata", {})
        except (ValueError, KeyError, TypeError):
            continue
        if args.kind and data.get("kind") != args.kind:
            continue
        if args.since and meta.get("creationTimestamp", "") < args.since:
            continue
        status = meta.get("annotations", {}).get("status", "-")
        text = data.get("signal" if args.signals else "summary", "")
        print(f"{path.name}\t{status}\t{text}")
    return 0


def cmd_pending(_args) -> int:
    turns = read_turns(pending_file())
    mark = turn_key(turns[-1]) if turns else "none"
    print(f"{pending_file()}\t{len(turns)} turns\tmark {mark}")
    return 0


def cmd_harvested(args) -> int:
    with turns_lock():
        turns = read_turns(pending_file())
        marks = [turn_key(turn) for turn in turns]
        if args.mark not in marks:
            die("no pending turn has that mark, so another run may have harvested it already")
        count = marks.index(args.mark) + 1
        done = turns_dir() / f"harvested-{dt.datetime.now(dt.timezone.utc).strftime('%Y-%m')}.jsonl"
        write_turns(done, read_turns(done) + turns[:count])
        write_turns(pending_file(), turns[count:])
    print(f"{count} turns marked as harvested, {len(turns) - count} still pending")
    return 0


def cmd_digest(args) -> int:
    args.file = args.file or str(pending_file())
    seen = archived_signals()
    sessions = {}
    grants, counts, days = [], {}, {}
    bad = dropped = asked = resumed = writing = 0
    try:
        handle = open(args.file, encoding="utf-8")
    except OSError as err:
        die(f"{args.file}: {err}")
    with handle:
        for number, line in enumerate(handle, 1):
            if not line.strip():
                continue
            try:
                turn = json.loads(line)
                if not isinstance(turn, dict):
                    raise ValueError("each line must be a JSON object")
                missing = DIGEST_KEYS - set(turn)
                if missing:
                    raise ValueError(f"missing fields {sorted(missing)}")
                if not all(isinstance(turn[key], str) for key in DIGEST_KEYS):
                    raise ValueError("session, timestamp, project, and text must be strings")
                if not RFC3339.match(turn["timestamp"]):
                    raise ValueError("timestamp must be RFC3339")
                if not turn["text"].strip():
                    raise ValueError("text is empty")
            except ValueError as err:
                print(f"line {number}: {err}", file=sys.stderr)
                bad += 1
                continue
            before = str(turn.get("before") or "")
            phrase = go_word(turn["text"])
            if phrase and USAGE_LIMIT.search(before[-300:]):
                resumed += 1
                phrase = None
            if WRITING_PASS.search(normalize(turn["text"])):
                writing += 1
            if phrase:
                grants.append({**turn, "go_word": phrase})
                counts[phrase] = counts.get(phrase, 0) + 1
                days[turn["timestamp"][:10]] = days.get(turn["timestamp"][:10], 0) + 1
            if closers(before):
                asked += 1
            if already_archived(normalize(turn["text"]), seen):
                dropped += 1
                continue
            sessions.setdefault(turn["session"], []).append(turn)
    kept = sum(len(turns) for turns in sessions.values())
    print(f"{kept} new turns in {len(sessions)} sessions, {dropped} already archived, {bad} invalid")
    if grants or asked:
        top = ", ".join(f"{phrase} {n}" for phrase, n in sorted(counts.items(), key=lambda item: -item[1]))
        print(f"{len(grants)} go-word turns, each a word the user spent granting a step: {top}")
        print("by day: " + ", ".join(f"{day} {n}" for day, n in sorted(days.items())))
        print(f"{asked} replies ended by asking the user for a word")
    if resumed:
        print(f"{resumed} resumes after a usage limit, not counted as go words")
    if writing:
        print(f"{writing} requests for the writing pass, which runs on its own")
    over = args.max_go_words is not None and len(grants) > args.max_go_words
    if over:
        print(f"go-word turns exceed {args.max_go_words}: the permission ritual is back", file=sys.stderr)
    if args.out:
        out = Path(args.out)
        try:
            out.mkdir(parents=True, exist_ok=True)
        except OSError as err:
            die(f"cannot create {out}: {err}")
        slices = split_sessions_evenly(sessions, max(1, args.slices))
        for index, turns in enumerate(slices, 1):
            if turns:
                path = out / f"slice-{index:03d}.jsonl"
                path.write_text("".join(json.dumps(t, ensure_ascii=False) + "\n" for t in turns), encoding="utf-8")
                print(path)
        if grants:
            path = out / "go-words.jsonl"
            path.write_text("".join(json.dumps(t, ensure_ascii=False) + "\n" for t in grants), encoding="utf-8")
            print(path)
    return 1 if bad or over else 0


def cmd_closers(args) -> int:
    reply = Path(args.file).read_text(encoding="utf-8") if args.file else sys.stdin.read()
    found = closers(reply)
    for sentence in found:
        print(sentence)
    return 1 if found else 0


def cmd_notes(args) -> int:
    paths = []
    for name in args.paths:
        path = Path(name)
        paths.extend(sorted(path.glob("*.md")) if path.is_dir() else [path])
    failed = 0
    for path in paths:
        try:
            text = path.read_text(encoding="utf-8")
        except OSError as err:
            die(f"{path}: {err}")
        for problem in unquoted_gates(text):
            print(f"{path}: {problem}")
            failed += 1
    return 1 if failed else 0


def cmd_selftest(args) -> int:
    checks = {"closers": lambda text: bool(closers(text)), "notes": lambda text: bool(unquoted_gates(text))}
    wrong = 0
    for number, line in enumerate(Path(args.file).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        case = json.loads(line)
        if checks[case["check"]](case["text"]) != case["flag"]:
            print(f"line {number}: {case['check']} should {'flag' if case['flag'] else 'pass'}: {case['text'][:120]}")
            wrong += 1
    return 1 if wrong else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("dir").set_defaults(func=cmd_dir)
    write = sub.add_parser("write")
    write.add_argument("kind")
    write.add_argument("slug")
    write.add_argument("file", nargs="?")
    write.set_defaults(func=cmd_write)
    check = sub.add_parser("check")
    check.add_argument("files", nargs="*")
    check.set_defaults(func=cmd_check)
    listing = sub.add_parser("list")
    listing.add_argument("--kind", choices=sorted(KINDS))
    listing.add_argument("--since", help="RFC3339 UTC lower bound on creationTimestamp")
    listing.add_argument("--signals", action="store_true", help="print signals instead of summaries")
    listing.set_defaults(func=cmd_list)
    sub.add_parser("pending").set_defaults(func=cmd_pending)
    harvested = sub.add_parser("harvested")
    harvested.add_argument("mark")
    harvested.set_defaults(func=cmd_harvested)
    digest = sub.add_parser("digest")
    digest.add_argument("file", nargs="?")
    digest.add_argument("--out")
    digest.add_argument("--slices", type=int, default=1)
    digest.add_argument("--max-go-words", type=int, help="exit 1 when more go-word turns than this are found")
    digest.set_defaults(func=cmd_digest)
    closer = sub.add_parser("closers")
    closer.add_argument("file", nargs="?")
    closer.set_defaults(func=cmd_closers)
    notes = sub.add_parser("notes")
    notes.add_argument("paths", nargs="+")
    notes.set_defaults(func=cmd_notes)
    selftest = sub.add_parser("selftest")
    selftest.add_argument("file")
    selftest.set_defaults(func=cmd_selftest)
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
