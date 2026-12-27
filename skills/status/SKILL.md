---
name: status
description: "Catch the user up without changing anything: what changed since their last message, what is still running, where the work stands in the plan, what you decided for them, what is waiting on them, and what you learned. Trigger when the user says 'status check', 'status please', or 'where are we', or asks what is running, whether a task is stuck, or what comes next."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/ketchup
---

# Status

Catch the user up on what changed since the last message they wrote, so they can act on your reply alone. Assume they remember their last message and nothing after it. Notifications and reports from other agents are not their messages.

## Gather

Keep this read-only. Don't change code, start or restart anything, or post anything.

- **What changed.** Your own work since that message, and results from any other agents working on the task.
- **What is running.** Check each background job, agent, and long-running command directly. Ask the process, not your memory of it, and say whether it is progressing, finished, failed, or stuck.
- **Where the work stands.** If a plan doc drives the work, name the step you are on and how many remain. Check the repo directly: the branch, uncommitted changes, unpushed commits, and the state of any pull request and its checks.
- **What you decided.** If the task keeps a **decision-log** skill log, read its rows since the user's message. They are the record of what you decided for the user.
- **What you learned.** New archive artifacts and new `LEARNINGS.md` rows since your last report, from the **self-optimizing-system** skill.
- **Constraints in force.** If the user set a limit for this work, such as "don't restart any services", confirm that it still holds.

## Write the reply

Follow the **principle-report-plainly** skill. Use plain words, and call each branch, pull request, or agent by a name the user knows.

1. Open with one sentence that names what waits on the user, or says nothing does.
2. **What happened**, in one short line per thing the user asked for: what came of it, and whether it is done, running, failed, or not checked. Keep this under 100 words when little happened.
3. **Running**, one line per job or agent, with its state.
4. **Decided for you**, one line per decision, with what the user could say to change it.
5. **Waiting on you**, as one list with stable labels and your recommendation for each. Include only the cases in the **principle-never-block-on-the-human** skill. Never invent an item to fill the list, and never repeat one the user settled.
6. **Learned**, one line per new lesson, or leave the section out.
7. **Next**, the single next step you will take.

If nothing happened and nothing waits on the user, say so in one line and stop.
