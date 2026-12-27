---
name: self-optimizing-system
description: "Learn from how the user works. Archive their corrections, preferences, and detailed prompts as JSON artifacts, harvest past sessions for signals, and commit proven fixes to cstack's skills when a mistake recurs. Trigger when the user says 'sos', 'self optimizing system', or 'harvest signals', at the end of every run of the land skill, and whenever the user corrects you or states a lasting preference."
license: MIT. See LICENSE.
compatibility: "Needs Python 3.9 or later for scripts/sos.py, read access to the agent's own session history for harvesting, and write access to the cstack source repository for fixes."
---

# Self-optimizing system

Turn the user's corrections into fixes that stop the same mistake from happening again. The skill has three jobs. It archives signals as they happen, harvests old sessions for signals the archive lacks, and applies a fix once a mistake has happened twice.

Prefer silence over weak artifacts. A detailed prompt or a correction is a strong signal. Chitchat, one-off typos, and task noise are not signals.

## Archive signals as they happen

`scripts/sos.py` owns the archive. It finds the directory, names each artifact, sets its timestamp, and refuses an artifact that fails the schema or repeats an archived quote. The archive lives at `${XDG_DATA_HOME:-~/.local/share}/cstack/archive/`, or at `$CSTACK_ARCHIVE` if that is set. Never write artifacts anywhere else, and never inside a repository. The archive quotes the user word for word, so it stays on their machine.

Archive without being asked:

- When the user corrects you, rejects an approach, or states how they want something done.
- When the user writes a detailed prompt that sets constraints or a process.
- At the end of every **land** run, for the signals in that task.

To archive one signal:

1. Quote the user's words in `signal`. Don't paraphrase them into something weaker.
2. Look for near-duplicates with `scripts/sos.py list --signals`. If the signal is already archived, skip it.
3. Pipe the artifact's JSON to `scripts/sos.py write interaction <slug>`.
4. Check the fix gates below.

The JSON you pipe has the archive's own shape: `data`, plus `metadata.annotations` if you have any. The script adds `data.kind` and `metadata.creationTimestamp`. The schema is [schema/artifact.schema.json](schema/artifact.schema.json), and [examples/](examples/) holds one interaction, one proposal, and the fixture digest that `scripts/validate` runs against them.

| `data` key | Holds |
| --- | --- |
| `summary` | One specific sentence on what the user wants. |
| `signal` | The user's words, verbatim. Join several quotes with ` \| `. |
| `context` | What was happening: `plan`, `implement`, `review`, `debug`, or `ops`. |
| `outcome` | What changed or was decided as a result. |
| `theme` | A short tag that groups related signals, such as `writing-quality`. |

Useful annotations are `source` (the session and project), `priority` (`high` for detailed feedback), `sessions` (how many sessions showed the pattern), and `relatedProposal`. Never archive a secret. Follow the **principle-protect-secrets** skill. When a signal names a model, store the model's family or its role, such as "the most capable model", never a version number, so a new release needs no edit.

## Harvest

A collector outside this skill may run at the start of each agent session. It copies the user's own words from every agent tool's history into a pending digest. `scripts/sos.py pending` shows how many turns wait there and the mark of the last one.

Harvest when any of these happens:

- A session-start reminder says a harvest is due. Finish the user's task first.
- The user says "harvest signals".
- The archive lacks whole stretches of work.

If turns are pending, note the mark and start at step 3, without naming a file. After you write the artifacts, run `scripts/sos.py harvested <mark>`. If nothing is pending because no collector runs on this machine, build the digest yourself with steps 1 and 2:

1. **Find your own session history.** You know which tool you run in. Find where it stores past sessions on this machine, and confirm by reading a few lines.
2. **Convert it to the digest format** in [references/digest-format.md](references/digest-format.md), and write the digest to a scratch directory. Keep only the user's own words, plus a short piece of your reply before each one for context. Leave out tool output, injected system text, and secrets.
3. **Run `scripts/sos.py digest [file] --out <dir> --slices <n> --max-go-words 5`.** It validates the digest, drops turns already archived, and splits the rest into slices of similar size, keeping each session's turns in order. A long session is cut across slices, so a slice may start in the middle of one. It still writes the slices when some lines are invalid, but exits 1 and names each bad line. Fix the converter and run it again. It also counts go-word turns, such as "merge", "proceed", and "ship it", and writes them to `go-words.jsonl` in the same directory. Each one is a turn the user spent granting a step. Read the `before` field of each, when the digest has one, to see what you asked. It also counts your replies that ended by asking for a word, as `scripts/sos.py closers` defines one. It leaves out a go word sent to resume after a usage limit, and counts requests for the writing pass on their own line, since that pass should run without one. More than five go-word turns fails the run: the permission ritual is back, so find its `LEARNINGS.md` row and move the fix up a level.

At every harvest, run `scripts/sos.py notes` on the notes or memory directories your tool keeps, and fix or delete each note it lists. A note that makes you wait on the user without the user's words saying so caused more go-word turns than any other source in one harvest.

Then read the slices. If your tool can run agents in parallel, give each agent one slice, and ask for candidate signals with verbatim quotes. Merge the candidates and cluster them into one artifact per pattern. Spot-check each quote against the digest before you write it. A harvest writes many artifacts at once, so report a count per theme, not every artifact.

## Apply fixes

Apply a fix yourself, without asking, when all of these gates pass:

1. **Evidence.** The fix cites archived artifacts by filename.
2. **Recurrence.** The mistake happened at least twice.
3. **Novelty.** No skill, `LEARNINGS.md` row, or open proposal already covers it. If a row covers it and the mistake came back anyway, the fix wasn't strong enough, so move it up a level.
4. **Specificity.** The fix names the file it changes and the behavior it prevents.
5. **Proof.** Show the fix working against a real past instance. A new check must fail on the past mistake and pass on the fixed version. For a text fix, quote the past instance and the line that now covers it.

Pick the level with the **principle-encode-lessons-in-structure** skill. A check in `scripts/validate` beats an edit to a skill, and an edit to a skill beats a new principle.

Where the fix goes:

- **In cstack.** Find the source repository at `$CSTACK_REPO`. If that is unset, look for a git checkout named `cstack` that contains `skills/self-optimizing-system/SKILL.md`. Make one commit per fix, and add a `LEARNINGS.md` row in the same commit. Finish it with the **land** skill, but skip that run's learning step, so the two skills don't call each other in a loop. Never edit an installed copy of a skill. The user installs skills from the repository.
- **In another repository's instructions.** That repository's instructions win over cstack, so don't edit them. Archive a proposal and include it in your report.

If you can't find the cstack repository, archive the fix as a proposal and say so in your report.

## Write proposals for fixes you can't apply

A proposal is a fix that failed a gate or that belongs to another repository. Write it with `scripts/sos.py write proposal <slug>`, and add these `data` keys:

| `data` key | Holds |
| --- | --- |
| `proposalType` | `check`, `skill-edit`, `new-skill`, or `repo-instructions`. |
| `title` | A short name. |
| `rationale` | Why, tied to the evidence. |
| `draft` | The change, ready to apply. |
| `evidence` | Artifact filenames or quotes. |
| `noveltyCheck` | What you compared it against, and why it is new. |

The script sets `annotations.status` to `pending`. Keep the status current:

| `status` | Means | Also set |
| --- | --- | --- |
| `pending` | Not applied yet. Check its gates again when new evidence arrives. | |
| `applied` | The fix landed. The novelty gate treats it as covered. | `appliedIn`, the commit subject |
| `rejected` | The user rejected it. Never propose it again. | `reason` |

## Report each fix

The **land** report and the next **status** report list each fix in one line: the mistake, and what now prevents it.

## Don't

- Propose or apply a fix based on one ambiguous remark.
- Duplicate an existing skill, row, or proposal.
- Write a broad skill that restates generic agent behavior.
- Archive secrets, credentials, or large dumps.
- Turn the user's feedback into a vague summary that loses its force.
