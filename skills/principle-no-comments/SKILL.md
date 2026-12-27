---
name: principle-no-comments
description: "Apply whenever you write or change code, a script, a test, or config, and before you hand a diff to review. Code carries no comments by default. A comment goes stale and misleads the next reader, so delete it and make the code say what the comment said. Lists the four kinds of comment that stay."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/no-comments, pstack/comment-sicko
---

# No comments

Write code without comments, and delete the comments in code you change. Make the code say what the comment said.

**Why:** a comment is a claim about the code that nothing checks. The code changes and the comment stays, so the next reader acts on a claim that is no longer true. An agent takes a comment as fact and carries its error into new work. A comment also costs every later read of the file, agent or person. The code is checked every time it runs, so put the claim in the code.

## Make the code say it

A comment that explains code is a sign that the code needs a change, not a comment.

- A comment that says what the code does: delete it. The code says so.
- A comment that names a step or a phase, such as "Phase 1: load the cards" or "Check the address first": delete it. Give the block a function with that name, or let the assertion or log line carry the words, as in `assert ok, "survives a restart"`.
- A comment that explains a surprise in your own code: change the code until the surprise is gone. Rename the variable, extract the function, add the type, or restructure. Then delete the comment.
- A comment that argues for the code, such as "important", "do not remove", "fine for now", or "too risky to change": read the code it names and its history, and find out whether the claim holds. If it holds, encode it as a type, a test, or a check that fails, as the **principle-encode-lessons-in-structure** skill says. If it doesn't, delete the code with the comment. A long justification usually means the claim doesn't hold.
- Commented-out code: delete it. Version control keeps it.
- A banner, a divider, or a section heading in a comment: delete it.
- A line that turns off a lint or type rule: look up the rule. If it catches real bugs, fix the code and delete the line. Keep the line only when the rule is wrong, pedantic, or about style.

## The comments that stay

These are the only ones:

- A license or legal header the project requires.
- A link to the issue, RFC, or vendor doc for a constraint the code can't express, with one sentence on what it forces. The constraint comes from outside: a dependency, a platform, a protocol, or a vendor you can't change. A surprise in your own code gets a change, not a link.
- A doc comment on a public interface that the language's tooling turns into docs or help, such as a module docstring that is a command's help text, or the usage header of a script. A helper's docstring is narration, not a contract.
- A marker that a tool reads, such as a formatter's ignore directive.

When you are unsure whether a comment fits one of these, it doesn't. Delete it.

A comment that stays is a claim, so the **principle-prove-it-works** skill applies to it: check it against what the code does, and change it in the same commit as the code it describes.

## Strip the diff before review

Before you hand a diff to a reviewer, delete every comment in it that is not one of the four kinds above, including in a diff that another agent produced for you. A reviewer who reads a comment takes its claim on trust. Without it, they read what the code does. Do this before you prove the change, because making the code say what a comment said changes the code. The **land** skill applies this while it finishes the change, before its proof and its review.

The scope is your diff. A sweep of a whole repository is its own task, so do it when the user asks for it. In cstack, `scripts/validate` fails on a full-line comment after a script's leading comment block, unless the line holds a link or a directive a tool reads, so cstack's own scripts follow this rule.
