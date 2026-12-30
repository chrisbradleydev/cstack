# cstack

cstack is a small set of [Agent Skills](https://agentskills.io/specification.md) built to let a coding agent finish work on its own. The agent proves its work, reviews it, lands it, and learns from your corrections. It stops only for the few things that need you.

cstack includes other people's work. Some of these skills are my modified versions of skills by Lauren Tan and Theo Browne, three are unmodified copies from Anomaly, Herdr, and Hugging Face, and the rest I wrote myself. [Credits](#credits) says which is which.

Every skill uses only the frontmatter fields the spec defines. Apart from the three unmodified copies, no skill names a specific agent tool. A skill fires when you say its phrase or when its situation comes up, so you never need a slash command.

## Skills

Workflow skills do a job from start to finish.

| Skill | Say | What it does |
| --- | --- | --- |
| [`land`](skills/land/SKILL.md) | "land it", "full send", "full stop" | Proves, reviews, commits, pushes, and merges. "Full stop" does everything except the merge. Runs at the end of any task that changes a repo. |
| [`status`](skills/status/SKILL.md) | "status check", "status please", "where are we" | Reports what changed, what's running, what the agent decided for you, what's waiting on you, and what it learned. Changes nothing. |
| [`blast-radius`](skills/blast-radius/SKILL.md) | "blast radius", "what could this break" | Finds what a change breaks outside its diff and proves the one fact that makes it safe by running real code. Runs on its own before a change whose damage would reach elsewhere. |
| [`why`](skills/why/SKILL.md) | "why is it this way", "why did we" | Answers from the commits, pull requests, and issues, with citations, and says what the record leaves unanswered. |
| [`sharpen`](skills/sharpen/SKILL.md) | "sharpen this", "sharpen the prompt", "sharpen the task" | Says what a top practitioner would do that the prompt doesn't ask for, then rewrites the prompt to ask for it at the same scope. |
| [`decision-log`](skills/decision-log/SKILL.md) | "decision log", "show me your work" | Keeps an append-only TSV of decisions with evidence pointers for a run you read later, audited against the transcript before hand-back. |
| [`self-optimizing-system`](skills/self-optimizing-system/SKILL.md) | "sos", "self optimizing system", "harvest signals" | Archives your corrections and preferences, mines old sessions, and commits proven fixes to cstack. Runs at the end of every `land` run. |

Game development skills start with `gd-`.

| Skill | Say | What it does |
| --- | --- | --- |
| [`gd-feature`](skills/gd-feature/SKILL.md) | Ask for a new mechanic, mode, character, item, or menu | Turns a loose idea into a feature brief in proper game terms, settles the vision in one round of questions, proves the riskiest part first, and finishes against a checklist. |

Writing skills apply to everything the agent writes for a person.

| Skill | What it does |
| --- | --- |
| [`technical-writing`](skills/technical-writing/SKILL.md) | Structures and words docs, comments, commit messages, and PR text. Runs `unslop` every time. |
| [`unslop`](skills/unslop/SKILL.md) | Cuts patterns that mark text as machine-written. Each rule has a stable number. |

Principle skills each hold one rule. The other skills cite them by name.

| Skill | The rule |
| --- | --- |
| [`principle-prove-it-works`](skills/principle-prove-it-works/SKILL.md) | Check the real thing before you call it done or state it as fact. |
| [`principle-never-block-on-the-human`](skills/principle-never-block-on-the-human/SKILL.md) | Decide, act, and report. It lists the five cases that stop the agent. |
| [`principle-encode-lessons-in-structure`](skills/principle-encode-lessons-in-structure/SKILL.md) | Turn a repeated lesson into a check that fails, not more text. |
| [`principle-protect-secrets`](skills/principle-protect-secrets/SKILL.md) | Never print a secret, and scan before every commit and push. |
| [`principle-report-plainly`](skills/principle-report-plainly/SKILL.md) | Lead with the outcome, give each open decision a stable label, and never re-raise a settled one. |
| [`principle-no-comments`](skills/principle-no-comments/SKILL.md) | Delete comments and make the code say what they said. Four kinds stay. |
| [`principle-attack-the-premise`](skills/principle-attack-the-premise/SKILL.md) | When two fixes on one assumption fail the same gate, test the assumption before the third fix. |
| [`principle-parlance`](skills/principle-parlance/SKILL.md) | Name things the way the field's own practitioners do, and check the term at its source. |
| [`principle-goated-prompts`](skills/principle-goated-prompts/SKILL.md) | Look up the facts, ask only what the user alone can answer, and write a brief with a testable finish line. |

Tool skills teach the agent one tool or language. All are unmodified copies from that tool's own project.

| Skill | What it does |
| --- | --- |
| [`blood`](skills/blood/SKILL.md) | Writes, tests, and ships Blood code, and works on the Blood compiler. |
| [`herdr`](skills/herdr/SKILL.md) | Controls Herdr, a terminal multiplexer for coding agents. |
| [`hf-cli`](skills/hf-cli/SKILL.md) | Downloads, uploads, and manages models, datasets, and jobs on the Hugging Face Hub. |

## When the agent stops

The agent stops for five cases:

1. It needs something only you have, such as hardware, a credential it lacks, or a call no experiment can settle.
2. The next step can't be undone.
3. A secret would be exposed.
4. It finished the last step of a plan doc.
5. It reached a stop you named.

A repo's own instructions win over these defaults. If a repo says to commit only when asked, the agent commits only when asked.

The end of a step is not a stop: a green pull request gets merged, and the next unit of a plan gets started. Repo instructions are files in the repo, such as `AGENTS.md`. The agent's own notes about a repo are not instructions, and a remembered rule counts only when it quotes you.

## Repository layout

| Path | Contents |
| --- | --- |
| `skills/<name>/` | One skill per directory, each with a `SKILL.md` and a `LICENSE`, so each skill can be installed on its own. |
| `collectors/` | Gathers your prompts from every agent tool on the machine for `self-optimizing-system`. See its [README](collectors/README.md). |
| `scripts/validate` | Runs the spec validator and cstack's own checks. `land` runs it before every cstack commit. |
| `AGENTS.md` | Rules for agents that add, copy, or change skills in this repo. |
| `LEARNINGS.md` | Each lesson the agent learned, with what now enforces it. |
| `NOTICE` | The source, author, and license of all text and code that cstack takes from other projects. |

The learning archive stays on your machine, because it quotes your prompts word for word. `LEARNINGS.md` holds the parts worth keeping in the repo.

## Environment variables

| Variable | Default | Used by |
| --- | --- | --- |
| `CSTACK_ARCHIVE` | `${XDG_DATA_HOME:-~/.local/share}/cstack/archive` | `self-optimizing-system`, to read and write the archive. |
| `CSTACK_REPO` | A git checkout named `cstack` that the agent finds | `self-optimizing-system`, to commit its fixes. |

## Validate

```sh
scripts/validate
```

The script needs Python 3.9 or later and [`uv`](https://docs.astral.sh/uv/), which provides `uvx`. It exits nonzero on any failure. It checks the example artifacts in the repo, not your local archive. To check your archive, run `skills/self-optimizing-system/scripts/sos.py check`.

## Credits

I'm Chris Bradley, and I maintain cstack. I've made a good-faith effort to credit every author whose work is in it. If I got one wrong or missed one, open an issue and I'll fix it.

| Skills | Author | My part | License |
| --- | --- | --- | --- |
| `blast-radius`, `decision-log`, `principle-attack-the-premise`, `principle-encode-lessons-in-structure`, `principle-never-block-on-the-human`, `principle-no-comments`, `principle-prove-it-works`, `sharpen`, `status`, `technical-writing`, `unslop`, `why` | [Lauren Tan](https://github.com/cursor/plugins/tree/main/pstack) (pstack) | Modified | MIT |
| `land` | [Theo Browne](https://github.com/t3dotgg/tstack) (tstack) | Modified | MIT |
| `blood` | [Anomaly](https://github.com/anomalyco/blood) | None, unmodified copy | MIT |
| `herdr` | [Ogulcan Celik and the Herdr contributors](https://github.com/herdrdev/herdr) | None, unmodified copy | Apache-2.0 |
| `hf-cli` | [Hugging Face and the huggingface_hub contributors](https://github.com/huggingface/skills) | None, unmodified copy | Apache-2.0 |
| `gd-feature`, `principle-goated-prompts`, `principle-parlance`, `principle-protect-secrets`, `principle-report-plainly`, `self-optimizing-system` | Chris Bradley | Wrote it | MIT |

I decide credit by these rules:

- A skill that I adapted from someone else's, or that contains a significant amount of their text or code, lists the original author first in its `LICENSE` and me second. Its `metadata.based-on` field names the source skills.
- A skill that I copied without changes credits only its author and keeps its original license.
- A skill that I wrote credits only me, even where another skill gave me an idea.

Some ideas came without text. tstack gave me the idea of starting a skill with a spoken phrase. `land` uses ideas from pstack. The question round in `principle-goated-prompts` follows [Matt Pocock's](https://github.com/mattpocock/skills) `grill-me`.

## License

cstack is [MIT licensed](LICENSE), except for `herdr` and `hf-cli`, which are under the Apache License 2.0. The root `LICENSE` covers everything outside `skills/`. The `LICENSE` in each skill's directory is the one that applies to that skill. [`NOTICE`](NOTICE) lists the sources and reproduces the upstream MIT notices.
