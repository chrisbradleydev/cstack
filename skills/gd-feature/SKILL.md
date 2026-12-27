---
name: gd-feature
description: "Plan and build a game feature so it ships whole: turn a loose idea into a feature brief in proper game development terms, settle the vision in one short round of questions, prove the riskiest part first, and finish against a checklist for feel, animation, audio, UI, performance, and multiplayer. Apply when the user wants to add or rework a mechanic, mode, character, item, level, menu, or effect in a game, or to write a prompt for one."
license: MIT. See LICENSE.
---

# Game feature

A half-baked feature works in the demo and falls apart when a player touches it: the shoes clip through the floor, the menu opens in the middle of a fight, the sound is missing on a phone. This skill finds those gaps while they are still cheap to fix.

It follows the **principle-goated-prompts** skill, with the parts that games need. Use the **principle-parlance** skill for every term. [references/glossary.md](references/glossary.md) maps what people say to what developers call it.

## 1. Play the game first

Before you plan, run the game and read the code. Write down:

- **The core loop** and where this feature sits in it.
- **The existing systems it touches.** For each one, note its contract: the skeleton and bone names, the units and scale, the animation states, the input map, the save format, the network messages, and the camera modes.
- **The baseline.** Run every existing test and benchmark now, and record frame time (median, 99th percentile, worst), draw calls, triangles, and memory in a typical scene and in the heaviest one. A failure you record now is not a regression later.
- **The target devices**, and the weakest of them.

## 2. Pitch it back

Restate the idea in this form, using proper terms:

> **Fantasy:** what the player gets to be or feel.
> **Loop:** what they do, what the game answers, and why they do it again.
> **Hook:** the one moment a player would describe to a friend.
> **In the trade, this is:** the established names for the parts, such as "a paper doll with socketed cosmetics and a hub-area vendor".

If you can't name the hook, that is the first question to ask.

## 3. Find the gaps

Go through [references/checklist.md](references/checklist.md). It lists what a feature needs in each discipline. For each line, note one of three things: the request covers it, you decided it, or the user must decide it. Skip a section that can't apply, such as netcode in a single-player game, and say which ones you skipped.

Ask one round of at most five questions, each with a recommendation. In games, these are the ones that most often change what gets built:

1. **Tone and references.** Which existing game or film has the feel, and which part of it?
2. **The hook.** If only one part can be exceptional, which?
3. **Depth or breadth.** A few polished options, or many simple ones?
4. **Stakes.** Is it cosmetic, or does it change balance or progression?
5. **Interruptions.** What wins when this and another mode want the player at once?

Settle feel by prototype, not by question. Nobody can answer "how long should the wind-up be?" on paper.

## 4. Write the feature brief

Save it where the repo keeps its plans. If it keeps none, put the brief in your working notes. [references/example.md](references/example.md) shows a real request turned into one.

- **Pitch.** From step 2.
- **Player stories.** What the player does and sees, from entering the feature to leaving it.
- **States.** A state machine: each state, what enters it, what leaves it, and what an interruption does.
- **Content schema.** For anything with variants, the data model, the rule that keeps combinations compatible, and how many there are.
- **Integration contract.** How it attaches to the systems from step 1, and which of their behaviors must stay the same.
- **Budgets.** Frame time, triangles, draw calls, memory, load time, and message size, as numbers taken from the baseline.
- **Feel targets.** Response time in milliseconds, anticipation and recovery, camera behavior, and which sound and effect answers each action.
- **Done.** The checks from step 6.
- **Out of scope.** By name.

## 5. Build in this order

1. **Prove the riskiest part.** One ugly instance of the thing most likely to fail, in the real game: one accessory on the animated hand, not a finished model on a turntable.
2. **Build a vertical slice.** One path from entry to exit at final quality, with its animation, sound, interface, and saved state. Fix the pipeline here, because every later item inherits its faults.
3. **Produce the rest from data.** Add variants through the schema. Inspect each one before you start the next.
4. **Polish.** Add the anticipation, follow-through, sound, and effects that make it feel good.
5. **Harden.** Do the interruptions, the weakest device, the worst network, and the fullest scene.

Commit at each step that works.

## 6. Prove it

Follow the **principle-prove-it-works** skill, with these checks for games:

- **Look at it moving.** Capture stills and frame strips of every animation it can appear in, at the start, the peak, and the end of each move, from the player's camera and from close up. Most faults show only in transitions.
- **Measure contact.** Feet on the floor, a hand on a grip, and an item on a socket are distances. Assert them across every frame of every action. A screenshot misses a foot that sinks for four frames.
- **Measure frames, not averages.** Report the median, the 99th percentile, and the worst frame, while the feature loads, while it runs, and in the heaviest scene. Players feel the hitch, not the average.
- **Rerun everything from step 1 before you commit.** Compare with the baseline. When a check fails, run it on the version before your change. That tells you whether you broke it.
- **Play it on each target.** Use its real input, screen shape, and speakers. A simulator proves the logic, not the frame rate or the feel.
- **Name what nobody has judged.** You can prove that a sound plays, not that it sounds good. List what needs the user's eyes, ears, or hands.

The feature is done when every line of the checklist that applies is proven, or listed in the report as open.

## Faults to expect

| What you see | The usual cause |
| --- | --- |
| Feet sink or float during an action | Inverse kinematics blends out before takeoff, or it ignores the squash and stretch on a parent bone. |
| An item clips or floats in one pose | It was fitted to the bind pose. Fit it to the extremes of the range of motion. |
| Cloth or jewelry swings differently on another device | The simulation steps once per frame, not by elapsed time. |
| The game hitches when a menu opens or an item changes | Meshes, shaders, textures, or sounds are built on the main thread at first use. Move that work to a worker, or warm it up earlier. |
| It is smooth alone and slow in a crowd | There is no level of detail, and each instance adds its own draw calls. |
| A player is attacked or invited while in a menu | The new mode is missing from the state other systems check, or the other players are never told. |
| Old tests fail after a camera or spawn change | They relied on the old default. Decide whether the default or the test is wrong, and say which. |
