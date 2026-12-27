# Example: from a request to a brief

The request below is condensed from a real one. The game is a multiplayer world where players are cartoon hands that walk on two fingers.

## The request

> Create as many hand accessories as you can think of: watches, bracelets, rings, brass knuckles, tattoos. Each has a type, a style, and components, in a masculine and a feminine version. They must fit the hand and its animations. Entering the shop starts a new gamemode, where the hand struts down a runway for photographers. The menu must be world-class.

## The pitch

> **Fantasy:** you are the star of a fashion show for hands.
> **Loop:** pick a piece, see it on the runway at once, hear the crowd react, and change it again.
> **Hook:** your own hand struts in heels while the cameras flash.
> **In the trade, this is:** a paper doll with skinned and socketed cosmetics, a modular item schema, and a vendor in the hub area that opens a dedicated scene.

## What the request settled

The request gave the schema (type, style, component, sex), the reset rule when the sex changes, the setting, and the sounds. None of these needs a question.

## The questions worth asking

1. Accessories are free, with no currency. The request describes configuring them, not earning them. Yes?
2. Two items that can't be worn together, such as nails and a glove: the older one comes off, with an undo. Yes?
3. While someone shops, others can't see or challenge them. Yes?

Each has a recommendation, so "all yes" is a full answer.

## What the request left out

These gaps came up during the build. The checklist raises every one of them before the build starts.

| Gap | Checklist section | What happened |
| --- | --- | --- |
| Heels raise the hand, so every action needs a new floor height | Art, rig, and animation | Shoes sank into the runway during poses. The feet now hold the floor until takeoff, and a test measures the soles on every frame of ten actions. |
| 32 dressed hands in one scene | Performance | The low-detail version of the watch still had 26,000 triangles. Simplifying it further cut it to 5,000. |
| Changing an item builds meshes | Performance | A worker now builds them, which keeps the runway smooth. |
| Opening the shop prepares sound | Performance | Entering took 4.3 seconds. The game now prepares the crowd audio after entry, and entering takes about 0.8 seconds. |
| Outfits travel in the player profile | Multiplayer | The message limit grew from 1,024 to 4,096 bytes, and an old test for the profile failed. |
| Shoppers near an arena | Game states | Arenas now keep clear of the shop, and shoppers can't be challenged. |
| Phones in portrait and landscape | Interface | Each needed its own layout. |

## Lines for the brief

- **Done:** in every action, the soles never drop more than 0.15 units below their standing height.
- **Done:** 31 hands with five accessories each hold 60 frames per second, with the 99th percentile below 33 ms.
- **Done:** every type, style, and sex is inspected standing, walking, running, and in three gestures.
- **Out of scope:** currency, unlocks, and trading.
