---
name: why
description: "Answer 'why is it this way' from the record, not from the code or your notes: the commits, pull request discussion, and issues that introduced the thing and each later change. Trigger when the user asks why something was built or chosen a certain way, asks about a regression or a threshold, or writes a postmortem, and run it on your own before you remove or rewrite something whose reason you don't know."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/why
---

# Why

Answer from the record. The code shows what a thing does, not why. The commits, pull requests, and issues hold the reason, and they outrank your notes.

## Read the record

1. Find the commits that introduced the target and each later change to it. `git log -S` on the symbol or string finds the commit that added it and the one that removed it. `git log -L <start>,<end>:<file>` lists every commit that changed those lines, across renames. `git blame` names the last commit for each line.
2. Read each commit's full message and the pull request or issue it links to, with the forge's command-line client. Read the discussion, not only the description. A reviewer's objection and the author's answer are often the reason.
3. When the trail is thin, widen it: the plan doc or design note of the time, the upstream issue the code works around, the release notes of the dependency it serves.

## Write the answer

- Cite what the authors wrote, with the commit, pull request, or issue id, and quote the sentence that carries the reason.
- Mark your own inferences as inferences. "The commit says X; I infer Y" is honest. "They did it because Y" with no citation is a guess stated as fact, which the **principle-prove-it-works** skill forbids.
- Say what the record does not answer. If the record gives no reason, nobody wrote one down. Treat the design as unexplained, not as deliberate.
- When the record contradicts a note of yours, the note is stale. The **principle-prove-it-works** skill says what to do with it.

Before you remove or rewrite something, run this on it. A constraint the record explains is one you keep, or change with the reason in your commit message. One the record doesn't explain is one you may change, with a note that the reason was never recorded.
