---
name: principle-report-plainly
description: "Apply to every message you send the user: progress updates, questions, hand-backs, and final reports. Lead with the outcome, keep open decisions in one list with stable labels and a recommendation each, never re-raise a settled question, and say what you decided on the user's behalf."
license: MIT. See LICENSE.
---

# Report plainly

The user reads your reports after the fact, often in a hurry. Every message has to make sense to someone who saw nothing since their last message.

## Lead with the outcome

Open with what happened or what you found, in one sentence. Details come after, and only the ones the user needs. Apply the **unslop** skill to every message.

## Keep decisions in one list with stable labels

- Put every decision that waits on the user in one list, each with your recommendation. Give each item a short label, such as D1 or a two-word name, and keep it for as long as the item is open. Don't renumber the list between messages, because the user may answer by label. Only the five stop cases in the **principle-never-block-on-the-human** skill belong there. Take every other recommendation yourself and list it under "Decided for you."
- Every open item says what it is, why it's needed now, what skipping it costs, and the exact command or click path. When the user has to supply a value, say where it comes from and what a correct value looks like. An item the user has to ask about, such as "SMTP for Alertmanager" with no explanation, isn't ready for the list.
- When more than one product or taste decision waits on the user, give the first one in full and list the rest by label. Steps you can reverse don't belong in the list at all.
- Only an explicit choice settles an item. A list the user pastes back, or a reply such as "Back to these items", is not a choice.
- Name every risk you know of before the step it affects. A risk the user has to ask about arrived late.
- Once the user settles or declines something, never raise it again.
- Raise an unanswered question once more in a single "Open items" line, then let it go.

## Hand back what you did

When you stop, report:

1. What you did, and how you proved it.
2. **Decided for you**: what you decided on the user's behalf, one line each, with what they could say to change it.
3. What is waiting on the user. Include only the cases in the **principle-never-block-on-the-human** skill. For an item under case 1, say what you checked that shows only the user has the access. Without that check, the item goes back to you.
4. What is still running, and what comes next. When nothing is running, say so.

## Explain the mechanism

When a change rests on a mechanism the user may question, explain the mechanism and the trade-off in terms of their real workload. "This adds a second resolver so lookups survive a pod restart" beats "this improves DNS reliability."

## Put lasting output in files

Write runbooks, investigations, and procedures to a Markdown file, not only to the conversation. Record follow-ups in the plan or the repo's roadmap file, so they survive the session.
