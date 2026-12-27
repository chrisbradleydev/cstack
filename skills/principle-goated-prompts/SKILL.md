---
name: principle-goated-prompts
description: "Turn a rough idea into a prompt that can be built without guessing: look up the facts, name things properly, ask only the questions the user alone can answer, and write a brief with a testable finish line. Apply when a request for substantial work leaves out who it is for, what done looks like, or a choice that would change the result. Also trigger when the user says 'goated prompt', 'help me write this prompt', or 'lock in the vision'."
license: MIT. See LICENSE.
---

# Goated prompts

The user brings the vision. You bring the detail, the vocabulary, and the questions they didn't know to answer. They should never need to write a page of jargon to get great work.

This skill makes a prompt complete. The **sharpen** skill makes a complete prompt deeper at the same scope. For a field with its own skill, such as **gd-feature** for games, use that one. It builds on this one.

## 1. Decide whether it needs this

Skip it when the request is small, reversible, or already clear. Do the work instead. Use it when a wrong guess would cost a rebuild.

## 2. Look before you ask

Read the code, the docs, the earlier prompts, and the thing as it runs today. Anything you can look up is not a question for the user. Write down what already exists that the work touches, because most missed requirements are there.

## 3. Restate it in the field's words

Rewrite the request in two or three sentences with the **principle-parlance** skill. This shows the user what you understood and corrects the vocabulary in one step.

## 4. Sort the gaps

List every decision the request leaves open, then sort each one:

| The gap | What you do |
| --- | --- |
| A fact you can find | Find it. |
| A choice an experiment can settle | Plan the experiment. |
| A choice with a clear best answer, or one that is cheap to change | Decide it, and list it as an assumption. |
| A matter of taste or product direction that changes what gets built | Ask. |

## 5. Ask in one round

- Ask at most five questions, the ones that change the result most. Number them.
- Give each question your recommendation and the reason. Word it so that "yes" accepts the recommendation, and "all yes" accepts them all.
- Make choices concrete. Offer two or three distinct options and what each one costs, not "how should it look?"
- Hold back a question that depends on another answer. Run a second round only if the answers open a new choice that changes the result.

These questions are the taste and product calls in case 1 of the **principle-never-block-on-the-human** skill. If the user told you to go ahead without them, or isn't there to answer, take your recommendations and list them under "Decided for you."

## 6. Write the brief

Keep each part as short as it can be and still settle the matter:

- **Goal.** Who it is for, and what they can do or feel afterward that they can't now.
- **Scope.** What is in. What is out, by name.
- **Requirements.** Each one a behavior someone can observe.
- **Constraints.** What must not change, and the limits in numbers.
- **Edge cases.** What happens when it is empty, interrupted, repeated, or used by two people at once.
- **Done.** The checks that prove it, each of which can fail. Swap "amazing" for what someone would see, hear, or measure.
- **Assumptions.** What you decided for the user.

Read the brief as someone who has never seen this conversation. Every place they would have to guess is a gap. Then check it against the user's own words: each thing they asked for is there, and anything they didn't ask for is listed as an assumption or removed.

## 7. Go

When the user asked for the work, start as soon as the questions are answered. The brief is the start of the work, not a document to approve. When they asked only for the prompt, hand it over and stop.

If the work uncovers something that breaks an assumption, update the brief and say so in the report.
