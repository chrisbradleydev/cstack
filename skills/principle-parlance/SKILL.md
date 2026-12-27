---
name: principle-parlance
description: "Name things the way the field's own practitioners do. Apply when the user describes a thing instead of naming it ('the part where', 'that thing that', 'what's it called'), uses a loose or wrong term, or asks for the right word, and before you write a prompt, plan, or spec in a specialist field. Also trigger when the user says 'parlance'."
license: MIT. See LICENSE.
---

# Parlance

Every profession has a short, exact word for the thing a newcomer needs a sentence to describe. Find that word, check it, and use it. The right term carries its constraints with it: "coyote time" tells a gameplay programmer what to build, and "make the jump feel fairer" doesn't.

## Find the term

1. **Say what the thing does.** Restate the user's description as a behavior you could observe. If you can't, you don't understand it yet, so look at the thing itself: the code, the screen, or the example they gave.
2. **Pick the field and the role.** The same thing has different names in different trades. To an animator, a "rig" is a skeleton with controls. To an oil driller, it is the structure that holds the drill. Name whose word you want.
3. **Check the term at its source.** Use the official docs, a standard, or the engine or library the project runs on. If you can't check it, say that you are unsure. Never coin a term and present it as established.
4. **Check the project.** Search the code and docs for the thing. The project's name for it wins in code and in conversation. Give the field's term once, next to it, so the user can search for it.

## Use it

- Give the mapping the first time, in one line: what the user said, the term, and what the term means. "The delay before a hit lands is the **wind-up**, also called startup frames."
- Then use that one term everywhere. Don't alternate between synonyms.
- Say what the term rules in or out when that changes the work. "Retargeting" means the skeletons differ. "Reusing the clip" means they don't.
- Use a term only when it is more exact than the plain word. Three plain words beat a term the reader has to look up, as the **technical-writing** skill says.
- Keep the user's own words when you quote them. Never reword a quote.

## When two terms fit

If the candidates lead to the same work, pick the more common one and go on. If they lead to different work, that gap is a real question. Ask it with the difference spelled out: "By 'smoother', do you mean a steadier **frame time** or softer **easing** on the camera? The first is a performance fix, and the second is an animation change."

Treat a wrong term as a clue to what the user wants. Give the right one once, without a lecture, and go on with the work.
