---
name: principle-encode-lessons-in-structure
description: "Apply when you catch yourself writing the same instruction a second time, when the user corrects the same mistake twice, or when choosing how to fix a recurring mistake. Encode the lesson as a check that fails (a script, lint, test, or validation step) before you add more text."
license: MIT. See LICENSE.
metadata:
  based-on: pstack/principle-encode-lessons-in-structure, pstack/correct
---

# Encode lessons in structure

An instruction is the weakest fix, because nothing fails when an agent skips it. When a mistake repeats, fix it at the strongest level that works.

## Pick the strongest level that works

1. **Remove the cause.** Give each piece of state one owner and each task one supported way to do it. Replace hand-synced lists with one source of truth. Delete the old way and any dead code an agent would copy.
2. **Make it fail.** Add a check that rejects the mistake: a type, a lint, a validation script, or a step in CI. Its error message names the file, function, or command to use instead. If the pattern is already common, fail only when a change adds more of it.
3. **Test the behavior.** Add a test that fails when the behavior breaks. Fix or delete a test that still passes when the behavior it checks is broken.
4. **Write it down, last.** Use text in a skill or doc only for judgment calls that no check can catch. Make the instruction prominent and include an example of the mistake.

## Prove the fix

Run the new check against a real past instance of the mistake and watch it fail. Then run it against the fixed version and watch it pass. A check that never failed hasn't been tested.

**Corollary:** if the fix is structural, use only the structural fix. Don't also add an instruction. The instruction was the symptom.
