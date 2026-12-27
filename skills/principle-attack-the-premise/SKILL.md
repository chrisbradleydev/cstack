---
name: principle-attack-the-premise
description: "Apply when two or more fixes that share one premise have failed the same gate, test, or check. Write the premise down and test it directly before you write another fix that depends on it."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/principle-attack-the-premise
---

# Attack the premise

When two fixes have failed the same gate, suspect the premise, the one assumption both fixes shared, not the fixes.

**Why:** each failed fix cost a run of the gate. A third fix on the same premise costs another run and teaches nothing new. Testing the premise costs one observation and tells you whether any fix built on it can work.

- Write the premise down in one sentence. "The timeouts come from the database." "The test is flaky, not the code."
- Test it before the next fix. Find an observation that would come out differently if the premise were false, and make it. Look at how the failures are spread, not only at how many there are: which runs, which hosts, which inputs.
- If the evidence contradicts the premise, find what the failing runs share that the premise did not predict. If the same host, input, or component shows up in every failure, fix why it ends up there instead of adding code that repairs the damage afterward.
- If the deciding observation took a deep dig, add the cheap signal that would have shown it at first look, as the **principle-encode-lessons-in-structure** skill says.

Don't start the next fix before the premise is written down and tested. Say in your report which premise you tested and what you saw.
