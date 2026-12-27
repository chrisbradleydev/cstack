---
name: land
description: "Finish a task end to end without waiting on the user: prove it, review it with fresh context, run the writing pass and a secret scan, commit, push, and merge. Trigger when the user says 'land it', 'full send', or 'full stop', and run it at the end of any task that changes a repository unless the user or the repo says otherwise. 'Full stop' does everything except the merge."
license: MIT. See LICENSE.
metadata:
  based-on: tstack/full-send, tstack/full-stop
---

# Land

Landing is how every task that changes a repository ends. Assume the user isn't watching. They read your report later, so you own the work from its current state to merged.

## Pick the mode

- **Full send** is the default. "Land it", "full send", or no phrase at all means the work ends merged, or pushed to the default branch in a repo that works that way. Don't wait for "land it", "commit", or "merge" at any step. When a gate passes, take the step.
- **Full stop** means do every step except the merge. Leave the work ready for the user to merge. Never merge, enable auto-merge, enter a merge queue, or push to the default branch. Turn off any auto-merge that is already set, and say so in the report.

## Read the repo first

- Read the repo's instructions: `AGENTS.md`, `CONTRIBUTING.md`, the README, and any agent instruction files. Where they are stricter than this skill, such as "commit only when asked" or "a person runs applies", follow them. Say in the report which step they held back. Your own notes about the repo are not its instructions. A remembered rule such as "the owner merges" counts only when it quotes the user, as the **principle-never-block-on-the-human** skill says.
- If your tool keeps notes or memory about this repo, run the **self-optimizing-system** skill's `scripts/sos.py notes` on them, and fix each note it lists before you start.
- Learn how work reaches the default branch from recent history. If merged pull requests make up the history, use pull requests. If commits go straight to the default branch, push there. A repo with no commits yet takes its first commit on the default branch. Follow the repo's commit message style and trailers.

## Steps

1. **Finish the change.** Before you change anything, state the goal in your own words in one sentence: what the user wants and the problem behind it, read from their message, the plan, and the commits. Don't wait for a reply. A wrong reading is cheapest to fix before the work starts, and the sentence opens the pull request in step 8. Meet the goal with the smallest change that works. Fix the case that happened, not every case that could. Write it without comments, as the **principle-no-comments** skill says, so the proof in step 2 covers the final code. In a pull-request repo, branch off the default branch first.
2. **Prove it.** Get proof for every change, as the **principle-prove-it-works** skill describes. Reproduce the failure, apply the fix, and watch the same reproduction pass. For a bug with a cheap test target, the reproduction is a test that fails before the fix. In a sweep or a migration, check each unit before you start the next. When the damage from a wrong change would fall outside the diff, in a shared library, a schema, a wire format, a config other systems read, or infrastructure, run the **blast-radius** skill and prove the one fact that makes the change safe. Run the checks the repo's CI runs.
3. **Review with fresh context.** If your tool can start a separate agent, give it only the diff, the goal, and the command that reruns your proof. Ask it to rerun the proof and to try to break the change: bugs, wrong claims, and missed references. Each finding comes with the command that shows it, such as a failing test, a reproduction, a search, or output that contradicts the goal. The reviewer drops what it didn't check. Size the reviewer to the change: the most capable model your tool offers, at its highest reasoning setting, for plans and large changes, and one tier down for routine diffs. When a usage limit stops a group of agents twice, move the rest of the group down a tier and list that under "Decided for you". Without a separate agent, reread the whole diff from the top as a reviewer would. Fix each real finding and prove the fix.
4. **Run the writing pass.** Apply the **technical-writing** skill to every changed doc and comment, and to the commit message and PR text you are about to write. It ends with **unslop**.
5. **Scan for secrets.** Scan the staged diff as the **principle-protect-secrets** skill describes. If the scan finds a secret, remove it and scan again.
6. **Validate.** Run the repo's own pre-commit checks. In cstack, run `scripts/validate`. Fix every failure.
7. **Commit.** Make one commit per logical change. For a bug fix in a pull-request repo, commit the failing test first and the fix after it, so a reviewer can watch the test go from failing to passing. In a repo that pushes to the default branch, commit the test and the fix together.
8. **Push.** Rebase onto the latest default branch first. Force-push only your own task branch, and only with `--force-with-lease`. In a pull-request repo, open the pull request with the forge's command-line client. Open the description with the goal and add one line on how you proved the change, with the command that reruns the proof. In a repo without pull requests, put that command in the commit message.
9. **Watch the checks.** Find each run the push started by its id, and read its conclusion, not its queue status. Watch every workflow the head commit triggers, path-filtered ones included. Fix each real finding and failed check, and prove each fix before you push it. Don't end your turn while checks are pending if your tool lets you wait. If it doesn't, report the state you left.
   - Keep one watcher per run. Before you start one, stop any earlier watcher on the same run, and stop every watcher when its run ends.
   - When a run finishes or a watcher reports, say so in your next message with the result. Never answer a background notification with nothing.
   - While you wait, start the next unit of work in the plan, or say what happens when the wait ends.
   - A check due at a later time is yours to schedule, not the user's to remember.
   - In a run longer than an hour, send a short report at each change of state, such as a unit merged, a run finished, or a wait started. Use whatever reaches the user away from the session, if your tool has it.
10. **Merge** (full send only) once the merge gate below passes. Use the merge method the repo uses. Don't end your turn to ask for the word "merge". Delete the merged branch, local and remote, unless the forge deletes the remote one.
11. **Learn.** Run the **self-optimizing-system** skill on this task: archive its signals and apply any fix that has passed its gates. Skip this step when that skill started this run to land one of its own fixes.
12. **Report** as the **principle-report-plainly** skill describes. Include the link or commit, your proof, the review's outcome, and each decision you made for the user. Before you send it, run `scripts/sos.py closers` from the **self-optimizing-system** skill on it. If it flags a sentence, take that step instead of asking for it.

Keep bulk out of your own context. Hand logs, long files, and wide searches to a separate agent when your tool has one, and keep the summary in your thread. For a run the user will read after it happened, such as a plan with many units, an overnight run, or a loop, keep the **decision-log** skill's log and end the report with its Attention section.

When the task follows a plan doc, land each unit of work the plan names, start the next unit without waiting for a go word, and stop after the plan's last step. Don't write stops into a plan, such as "you say merge".

## Merge gate

Merge only when all of these are true for the latest commit:

- Your proof covers every change in the diff, and the pull request says how to rerun it.
- Required checks pass.
- Automated reviewers have finished, and each finding is fixed or dismissed with a written reason.
- No human review still requests changes.
- The branch is up to date with the default branch, and the forge reports it as mergeable.

Never bypass branch protection or use an admin override. If the only thing left is a required approval you can't give, stop with the link. That is a case only the user can settle.

## When to stop

Stop only for the cases in the **principle-never-block-on-the-human** skill. Opening a pull request, answering review comments on it, and merging it are part of landing. They don't count as messages to other people.

If you can't prove a change, build the proof first: a reproduction, a test, or a run in the real environment. Stop only when that proof needs an environment or access that only the user has.

When you stop, leave the work unmerged. Put the question at the top of your final message, with the link, what blocks you, and your recommendation.
