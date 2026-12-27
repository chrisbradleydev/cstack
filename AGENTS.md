# Working on cstack

These rules are for adding, copying, and changing skills in this repo. Run `scripts/validate` before every commit and fix every failure. It needs `uvx`, which comes with [`uv`](https://docs.astral.sh/uv/).

## Decide whether to add a skill

- Extend an existing skill when the new behavior has the same trigger. Add a skill when the trigger is different.
- When a script can catch the mistake, add a check to `scripts/validate` instead of a skill.
- Every installed skill's description loads in every session. If a skill would only help someone working on cstack, put its rules in this file.

## Name it

- `principle-<rule>` holds one rule that other skills cite by name.
- `gd-<name>` is for game development.
- Any other skill has a short name for the job it does, such as `land`.
- An adapted skill can keep its source's name.

## Record where it came from

Before you write or copy anything, record the source URL, commit, author, and license of each skill you are reading from. `scripts/validate` can't detect text that was copied without a record. Check authorship in the source repo's license and history, not from the organization's name.

Then pick the kind of credit:

| Kind | When | Credit |
| --- | --- | --- |
| Original | You wrote the text, even if another skill gave you the idea. | Chris Bradley only. No `metadata.based-on`. |
| Adapted | It started from another skill, shares its name, or contains a significant amount of its text or code. | Original author first, then Chris Bradley. |
| Copied | It is unchanged. | Original author only, under the original license. |

An idea alone never adds an author to a `LICENSE` or a source to `metadata.based-on`. To tell an idea from copied text, compare the two files. Don't rely on memory or on an earlier credit.

Check that the source's license allows the use. MIT and Apache-2.0 do. For any other license, or none, stop and ask.

## Add an original or adapted skill

1. Create `skills/<name>/SKILL.md` with `name`, `description`, and `license: MIT. See LICENSE.` in its frontmatter.
2. Add `skills/<name>/LICENSE` with the MIT text and the copyright lines in the order above.
3. Add a row under Skills in `README.md`, and add the skill to its author's row under Credits.
4. For an adapted skill, set `metadata.based-on` to its sources, such as `pstack/why`, and add a row to `NOTICE`.
5. For the first skill from a new MIT source, add the source and its author to `expected_copyright_holders` in `scripts/validate`, and add its section and license notice to `NOTICE`.

An adapted skill from an Apache-2.0 source can't use the MIT license alone. Keep the Apache license for it, state in the file that you changed it, and extend `scripts/validate` to cover the case.

## Copy a skill unchanged

1. Copy the skill's files and the source repo's license into `skills/<name>/`. If the source repo has a `NOTICE`, carry over its text too.
2. Add `skills/<name>/NOTICE` in the format of [`skills/herdr/NOTICE`](skills/herdr/NOTICE). Link the source at a commit, not a branch. Get the blob id with `git hash-object --no-filters skills/<name>/SKILL.md`.
3. Add the name to `vendored` in `scripts/validate`.
4. Add a section to the root `NOTICE`, a row under Skills in `README.md`, and a row under Credits.

## Change a skill

- **Copied.** Don't edit it. To update it, copy the newer upstream version, then change the commit and the blob id in its `NOTICE`. If it needs an edit, it becomes an adapted skill, so change its credit first.
- **Adapted.** Keep the original author's credit, however much of the text you replace.
- **Any skill.** When you rename or remove one, update `README.md`, `NOTICE`, and every skill that cites it.

When you record a lesson in `LEARNINGS.md`, follow the order described above its table.
