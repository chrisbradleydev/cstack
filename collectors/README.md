# Collectors

`collect.py` copies your prompts from the session files of Pi, Claude Code, Codex, and Cursor into one pending digest on this machine. The digest calls each prompt a turn. The `self-optimizing-system` skill harvests the digest, which means that it archives your corrections and preferences. The skills stay free of tool names, so everything that knows a tool's file format is here.

One run reads all four tools, so starting a session in any of them also collects from the others. It reads only what was added since the last run, and stops reading after 8 seconds. The next session continues a large backlog. When 25 or more turns are waiting, the collector asks the agent to harvest them after your task. It asks at most once every 20 hours.

## Install

```sh
collectors/install.py
```

The script adds a session-start hook to each tool that has a config directory, and keeps your other settings.

| Tool | Where the hook goes | Note |
| --- | --- | --- |
| Claude Code | `~/.claude/settings.json` | |
| Codex | `~/.codex/hooks.json` | Run `/hooks` in Codex once to trust it. Codex skips the hook until then. |
| Cursor | `~/.cursor/hooks.json` | |
| Pi | The `cstack-collector` extension in the dotfiles repo | It finds this directory through the `~/.agents/skills` symlink. |

The hooks hold the path of this checkout. If you move it, run the script again.

## Privacy

- The digest stays in `~/.local/share/cstack/turns`, or next to `$CSTACK_ARCHIVE` if you set it. Only your user can read it.
- The collector drops a turn that looks like it holds a credential. It matches patterns, so it can miss one.
- The collector sends nothing over the network. An agent that harvests the digest reads it, so that agent's model provider sees those turns.

## Test

```sh
collectors/selftest.py
```

`scripts/validate` runs it too.
