---
name: blast-radius
description: "Find what a change breaks outside its diff, then prove the one fact that makes the change safe by running real code, not by writing it up. Trigger when the user says 'blast radius' or 'what could this break', and run it on your own before you land a change whose damage would reach somewhere else: a shared library, a schema, a wire format, a config that other systems read, or an infrastructure change."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/blast-radius
---

# Blast radius

A symbol search already lists the callers. This skill looks for what that search misses: a data format another system reads, timing, a feature flag, code in another language or repository that handles the same bytes, and what the library you call does at its pinned version.

## The write-up is not the proof

A write-up reads the same whether its conclusion is right or wrong, so it can't be the proof. Find the one or two facts the change's safety rests on, and prove them by running code. For each fact, say which level of evidence you reached:

1. A claim. Worth nothing on its own.
2. A cited line: a real `file:line`, or the library's own source.
3. A traced argument: you walked the failing case step by step and it doesn't reach.
4. A script or test that calls the real code and exits nonzero if you are wrong.
5. A reproduction in the running system.

Level 4 is usually one short script that imports the library the system ships and calls the exact function in question. For an infrastructure change, a plan or dry run from the tool that applies it reaches level 3, and a read against the live system reaches level 4.

## Steps

1. **Read the change.** The diff, the symbols it adds, changes, and deletes, and what runs differently now, including what the diff doesn't spell out. Read the pull request and its commits.
2. **Find the one fact that makes the change safe.** Most changes that look risky are safe because of one fact, such as "this call drops only cache entries that are already dead". If it holds, most of the risky cases clear at once. Spend your time on that fact, not on a long list of maybes.
3. **Look where the search stops.** Read the source of the library you call, at its pinned version and with any local patch. Work out when things run: teardown, async callbacks, retries. Follow what a symbol search can't: the JSON an API returns, a database column, a wire format, a feature flag, code three hops downstream.
4. **Rate each risk honestly.** Give it a real chance of happening and a real cost if it does. Keep the risks you confirmed, and list the ones you cleared separately, each with a real `file:line`. A search that finds nothing is an answer. Never invent a caller or an API.
5. **Prove the fact.** Write the script or test, run it, and paste the output. This is the proof the **principle-prove-it-works** skill asks for.
6. **For a wide change,** if your tool can run separate agents, give more than one the same question and merge their answers. Different reviewers find different real bugs.

## Hand back

Report as the **principle-report-plainly** skill says. The report carries the fact that makes the change safe, the level you reached, and its proof, or the word "unproven". It carries each confirmed risk with how it breaks, its `file:line`, how likely and how bad, and how to check. It carries what you cleared and why. It ends with the cheapest test or reproduction to run before the merge, including the script you wrote. Strip anything private before the report leaves the machine.
