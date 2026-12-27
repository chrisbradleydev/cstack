# Digest format

A digest is a JSON Lines file. Each line is one user turn from a past session, reduced to what harvesting needs. `scripts/sos.py digest` reads this format, and nothing else, so it works no matter which agent tool wrote the history.

## Fields

| Field | Required | Type | Holds |
| --- | --- | --- | --- |
| `session` | Yes | string | An id that stays the same for every turn in one session. |
| `timestamp` | Yes | string | When the user sent the turn, in RFC 3339, for example `2026-10-31T22:35:31Z`. |
| `project` | Yes | string | The working directory or project name the session ran in. |
| `text` | Yes | string | The user's own words in that turn. |
| `before` | No | string | Up to the last 600 characters of the agent's reply before this turn, for context. |
| `id` | No | string | A unique id for the turn, for a tool whose timestamps are missing or too coarse to tell two turns apart. |
| `tool` | No | string | The agent tool that recorded the session. |

## Example

```json
{"session": "5f1c", "timestamp": "2026-10-12T14:03:09Z", "project": "homelab", "text": "run the writing pass on the staged changes", "before": "The changes are staged. The writing pass can run now."}
```

## What to leave out

- Tool calls and tool output. They are not the user's words.
- Text the tool injected into the user's turn, such as system reminders, command wrappers, and file attachments.
- Turns that only paste logs or command output. Keep the user's question about the output and drop the output.
- Secrets. Drop any turn that contains a credential, and never copy one into `before`.

Truncate `text` to 12,000 characters. A detailed prompt can run to 5,000 characters, and detailed prompts are the strongest signals. A longer turn is almost always pasted output.

## Sessions with no transcript

Some tools delete old transcripts but keep a history of the user's prompts. Convert that history too. Give each session from it a stable `session` id and leave out `before`.
