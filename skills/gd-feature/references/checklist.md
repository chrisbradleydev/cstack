# Feature checklist

Go through this twice: once to find gaps before you build, and once to prove the feature before you report. Each line is a question with an observable answer.

## Design

- Who starts it, from where, and how does a new player discover it?
- What does the player do from one second to the next, and what makes them do it again?
- How does it end, and where does it put them back?
- What does it change in balance, economy, or progression? If nothing, does the player know it is cosmetic?

## Controls and camera

- Does every action work on each supported input: keyboard, mouse, touch, and gamepad?
- Is there input buffering or forgiveness where timing is tight?
- What does the camera do on entry, during, and on exit? Can it clip into walls or lose the subject?
- Do the old controls do anything unexpected while this is open?

## Game states

- Is each state drawn, with the way in and the way out?
- What happens on pause, on focus loss, on a disconnect, and when the app goes to the background?
- What happens when the player triggers it twice, or triggers another mode at the same time?

## Art, rig, and animation

- Does it match the game's scale, palette, outline, and shading?
- Is each attached item weighted or socketed to the right bone, and correct at the extremes of every animation?
- Does each action have anticipation, contact, and recovery? Do blends in and out keep the contacts?
- Do secondary motions, such as cloth and hair, use elapsed time?
- Do variants that can be worn together fit together? What happens to those that can't?

## Audio

- Does every action and state change have a sound? Do repeated sounds vary?
- How does it mix with the music and with other sources? Does it duck, loop without a click, and stop on exit?
- Does it start on platforms that block audio until the first input?

## Interface

- Can a player use it without reading instructions? Is the current choice always visible?
- Is every change reversible, and does it show its effect at once?
- Are touch targets at least 44 points, and is text readable at arm's length?
- Does the layout hold on the smallest screen, in portrait, in landscape, and around notches?
- Do the empty, loading, and error states look designed?

## Performance

- Are the budgets met at the 99th percentile on the weakest target, not only on the development machine?
- What does it cost while the player isn't using it?
- What does the first use cost, before anything is cached?
- Is everything released on exit? Enter and leave it ten times and compare memory and object counts.

## Multiplayer

- Who has authority over each piece of state?
- What do the other players see, and when? What does someone who joins halfway see?
- What does it add to each message, and does the server validate it?
- Does it hold at realistic latency, jitter, and packet loss?
- Can an old client meet a new one?

## Saving

- What is saved, when, and where? Does an old save still load?
- Does a saved choice that no longer exists fall back safely?

## Accessibility

- Is there an alternative to flashes, shake, and fast camera motion?
- Is anything conveyed only by color or only by sound?
- Can timing demands be relaxed?
