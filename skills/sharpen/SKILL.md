---
name: sharpen
description: "Make a task deeper, not bigger: say what a top practitioner in the task's field would do that the prompt doesn't ask for, then rewrite the prompt to ask for it at the same scope. Trigger when the user says 'sharpen this', 'sharpen the prompt', or 'sharpen the task'."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/sharpen
---

# Sharpen

A prompt usually asks for the obvious version of a task. Sharpening finds the version a top practitioner in the task's field would do, at the same scope, and rewrites the prompt to ask for that. Deeper means better evidence, better method, and a better test of the result. It never means more deliverables.

## Answer four questions first

Answer each one about this task, in its real setting, in one or two sentences. Name a file, a command, a dataset, or a person's words. An answer that would fit any task is not an answer.

1. **What would a top practitioner do that the prompt doesn't ask for?** Name the step, not the attitude.
2. **What raw material would they start from?** Name the source upstream of the summary the prompt hands you: the transcript, not the digest; the log line, not the alert; the failing request, not the ticket.
3. **What methods and tools would they use?** Name the command, the query, the test, or the measurement.
4. **What, other than you or the user, would show the result is right?** Name a check that can fail: a test, a rerun of the original failure, a count that should move, an outside source. The **principle-prove-it-works** skill sets the bar.

## Rewrite the prompt

Rewrite the prompt so that it asks for what the four answers found. Keep the user's goal, scope, and constraints. Then check the rewrite against the original:

- **Same scope.** Every deliverable in the rewrite is in the original. If the rewrite adds one, cut it.
- **Experiments settle what they can.** Where the task holds a choice that a prototype, a benchmark, or a dry run can settle, the rewrite asks the agent to run that experiment, pick the option it observed working, and list the pick under what it decided for the user.
- **The user keeps what only they can settle.** A product or preference choice that no experiment can settle stays with the user, listed once, with a recommendation, as the **principle-report-plainly** skill says.

## Hand back

Lead with the rewrite. Then give the four answers, then the original prompt for comparison. When the user asked you to sharpen and then do the task, do the rewritten task without waiting for approval of the rewrite. Otherwise, stop after the rewrite.
