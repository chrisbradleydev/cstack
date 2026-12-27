---
name: decision-log
description: "Keep a reviewable trail for long or unattended work: one append-only TSV with one row per decision (what, why, evidence, result), audited against your own transcript before you hand back. Trigger when the user says 'decision log' or 'show me your work', and keep one on your own for any run the user steps away from to review later: a long plan, an overnight run, a loop, or a migration."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/show-me-your-work
---

# Decision log

The user reads a long run after it happened. Your report says what you concluded. The log lets them check how you got there, one row per decision, each with a pointer they can follow.

## The format

One TSV file. One row per decision. Cells stay on one line, and evidence is a pointer, not prose. The columns:

- **ts.** ISO 8601, UTC.
- **phase.** The phase or workstream, or `start` (below).
- **decision.** What you chose or did, in one line.
- **why.** The reason in words. If a rule drove it, say the rule in words, such as "checked the file instead of trusting the summary", not a bare skill name.
- **evidence.** A pointer that resolves: a commit hash, a pull request number, `file:line`, or the path of a script, trace, or screenshot.
- **result.** What came of it: `tests green`, `reverted`, `no diff`, `inconclusive`, `open`.

Write a row the way you would tell a teammate what you did. The **unslop** skill applies to log text.

```
ts	phase	decision	why	evidence	result
2026-11-23T03:40:00Z	review	dropped the finding that the log helper exits early on a leading dash	ran it: the dash gets a quote prefix and the row lands	scratch/awkward-cells.tsv	dropped
2026-11-23T03:52:00Z	validate	replaced a comment in sos.py with the name split_sessions_evenly	validate now fails on a comment after the usage header	commit 90e69be	all checks passed
```

## Write a row

`scripts/log.sh <file> <phase> <decision> <why> <evidence> <result>` stamps `ts`, creates the directory and the header when the file is new, flattens tabs and newlines in a cell, writes the whole row in one append so two runs can't interleave, and prefixes a cell that starts with `=`, `+`, `-`, or `@` with a quote so a spreadsheet won't run it.

Write a row when you pick between options, finish a unit and check it, revert or change course, hit a blocker, or fix a failing check. A loop writes one row per pass. Skip the trivial.

A run is one conversation, with its later turns. A new conversation or a replacement agent that picks the work up is a new run. Before you append, read the last rows. If the log already has rows from another run, or another run wrote since your last row, write a `start` row first: `decision` holds the `ts` range of the rows you didn't write, and `evidence` holds your run's own id. Use `start` for nothing else. The audit uses these rows to find yours.

## Where it lives

Keep the log out of git by default: `decisions.tsv` in the work directory, or `.audit/<task>.tsv` when several efforts share a directory, and add it to the ignore file. Commit it when a reviewer needs the trail to trust the result.

## Rules

- Append only. Fix a wrong row by adding a row that supersedes it, never by editing or deleting one.
- Prefer evidence from a committed script over a hand-made one-off, as the **principle-encode-lessons-in-structure** skill says.

## Audit the log before you hand back

Check the log against this run's own transcript, which your tool stores where the **self-optimizing-system** skill's harvest step finds it. Read only this run's conversation. Walk your rows against what happened:

- Each row maps to a real decision or action.
- Each evidence pointer resolves and shows what the row claims.
- A fork, pivot, or abandoned approach that shaped the work but has no row is a gap. Add the row.

A row that is wrong, or that records nothing real, gets a superseding row with what happened and a pointer that resolves.

## A second reader

If your tool can run a separate agent, start one on a different model from the one that did the work. Give it the log and the transcript, and ask it to flag what the user should look at: rows with weak or missing evidence, checks claimed without proof in the transcript, choices that look risky in hindsight, and gaps a quick skim would miss. It reviews the trail and does not redo the work. Your own review is no substitute.

End every report for a run that kept a log with an **Attention** section. Its first line names the reader's model, or says "no second reader" with the reason when your tool can't run one. Then list each flag with the rows or moments it points at. "No flags" is a valid value.

## Read a log

Top to bottom, follow the pointers, spot-check. A forge renders a committed TSV as a table. `column -s$'\t' -t decisions.tsv` renders it in a terminal. The **status** skill reads the log when one exists.
