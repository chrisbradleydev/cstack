---
name: principle-prove-it-works
description: "Apply before declaring any task done, before stating anything as fact, and while debugging. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, a self-report, or 'it compiles'. Back claims with primary sources and find the root cause before offering a workaround."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/principle-prove-it-works, pstack/principle-test-behavior-not-implementation, pstack/tdd
---

# Prove it works

Verify every task output by checking the real thing directly. Don't infer from proxies, self-reports, or "it compiles."

**Why:** unverified work has unknown correctness. Indirect checks such as file times, output freshness, another agent's report, or an old screenshot feel cheaper than looking at the source. Acting on a wrong inference costs far more than the check. Agents produce more changes than a person can read, so reading can't be the gate. A proof that a reviewer reruns is the gate.

Check the real thing, not a proxy:

- Check that a process is alive by asking the process, not by reading state derived from it.
- Read the actual value, not a cached or derived copy.
- When a check fails, suspect the check before you suspect the system.
- Verify in the real environment. Green tests against mocks don't prove that the deployed system works.

## Prove it from the user's side

- When the user states a goal in their own terms, such as "it works from my phone", write that down as the check when they state it: the same hostname, the same client, the same step they will take. Rerun it after every restart or redeploy. A check that passes only from your side, such as `localhost`, proves nothing about theirs.
- A number, a device, or a fact that a doc or a reply credits to the user needs their words behind it. Anything else needs a live reading you name, such as the command you ran. Without either, mark it unverified or leave it out.

## Your notes age

A fact from your memory, a plan doc, or an old checkout was true when it was written. Before you state it as current, check it against the live system: the path, the host, the setting, the repo. When the check disproves the note, fix or delete the note in the same turn. Drop any hand-off step the fix made unnecessary, such as a branch deletion the forge now does. The user's correction of a fact counts as the check for that note: "the NIC is already in pve3" means the note was stale, so fix it before you reply. The **technical-writing** skill says how to sweep the docs for the same claim. For why something is the way it is, the record beats both your notes and the code: the **why** skill reads the commits and the pull request discussion.

## Script the check when you can

The strongest proof is a script that repeats the same comparison, not a one-time look. Write the script, run it, and keep its output where a reviewer can rerun it instead of trusting your word. Commit the script when the rerun command in the pull request needs it. Commit its output only for large work, such as a migration, where the trail has to be auditable later.

When a repo has no scripted way to drive the thing it ships, build one in its own commit and keep it in the repo: start the app or service, use one feature the way a user does, capture what happened, and tear it down. Every later task then proves its work the same way, and the script is what a reviewer reruns.

In a sweep, a migration, or a run of similar edits, run the check after each change before you start the next. A break found at its own unit is cheap to find. A break found after the batch is buried under the changes built on it.

## A test is proof only when it can fail

Judge a test by two edits you imagine:

- **Break the behavior.** Make the code return a wrong value, skip an effect, or do the effect twice. If the test still passes, it proves nothing. The usual causes are an assertion looser than the contract, an expected value computed by the code under test, and an assertion on data the test built itself.
- **Change the internals.** Keep every result a user can observe and restructure the code underneath. If the test now fails, it is pinned to the implementation. It needs a rewrite on every refactor and catches no bug.

Keep a test that fails on the first edit and passes on the second. Drive the code through the interface its users use, with a concrete input, and take the expected value from the requirement, not from a run of the code.

For a bug with a cheap test target, write the test first. Run it and watch it fail for the bug's reason, not another one. Then fix the bug and watch the test pass. When no cheap target exists, use the closest check that runs: a script, a reproduction command, or a log assertion. Prefer no new test over a bad one, which is a test that mostly checks mocks, pins internals, depends on timing, or would be deleted once the fix lands.

## Back every claim

- Before acting on hardware, firmware, tooling, or a design question, read the official docs, spec, manifest, or release notes. Cite them with their dates. Prefer the official upstream spec over a local variant.
- Don't state what you haven't verified. Say how sure you are and what would confirm it. Give measurements, not impressions.
- If you suspect a problem, prove it with a scratch test before you act on it.
- Check authorship and attribution at the source. Never infer an author from an organization or repo name.

## Find the root cause

Before you offer a workaround, find the cause and why it appeared now. Something that worked for a long time and then broke had a change behind it. Find that change. When the cause is upstream, link the upstream issue next to the code that works around it.
