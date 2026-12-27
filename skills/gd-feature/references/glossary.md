# Glossary

Look up what someone said, and use the term. Engines name some of these differently, and the last table maps those. If the project already has its own name for a thing, that name wins.

## Feel and mechanics

| People say | The term | What it means |
| --- | --- | --- |
| "make it feel punchy" | game feel, or juice | The feedback around an action: animation, sound, particles, shake, and hit stop. |
| "freeze for a split second when it hits" | hit stop | A pause of a few frames on impact. |
| "you can still jump just after the ledge" | coyote time | A short grace period after leaving the ground. |
| "it remembers I pressed it early" | input buffering | An early input is held and runs when it becomes legal. |
| "the bit before the punch lands" | startup, or wind-up | Frames before an attack becomes active. Active frames and recovery follow. |
| "they warn you before attacking" | telegraph | A cue that gives the player time to react. |
| "what you do over and over" | core loop | The repeated cycle of action, reward, and new goal. |
| "it's only for looks" | cosmetic | It has no effect on gameplay. |

## Characters and animation

| People say | The term | What it means |
| --- | --- | --- |
| "the bones" | skeleton, or armature | The joint hierarchy that deforms the mesh. |
| "attach it to the hand" | socket, or bone attachment | A fixed point on a bone that a rigid item follows. |
| "make it bend with the skin" | skinning, with skin weights | How much each bone moves each vertex. |
| "keep the feet on the ground" | foot planting with inverse kinematics (IK) | Joint angles are solved from where the foot must be. |
| "it slides when it walks" | foot sliding | The stride doesn't match the movement speed. |
| "blend from walking to running" | blend tree, or blend space | Clips mixed by a parameter such as speed. |
| "stretchy and bouncy" | squash and stretch | The shape changes and the volume stays constant. |
| "a little movement before the big one" | anticipation | A preparatory motion that makes the action readable. |
| "hair and straps that keep swinging" | secondary motion | Movement that follows from the main action. |
| "it goes through the arm" | clipping, or interpenetration | Two meshes overlap. |
| "the T-shaped pose" | T-pose, a common bind pose | The bind pose is the pose the mesh was skinned in. |

## Customization and content

| People say | The term | What it means |
| --- | --- | --- |
| "dress up your character" | character customization, or paper doll | Equipment slots shown on a live preview. |
| "watch, then style, then band" | item schema with slots and variants | The data model that defines the legal combinations. |
| "these can't be worn together" | mutual exclusion, or slot conflict | A rule that stops two items from sharing a slot. |
| "a random outfit" | randomizer, with a seed | A choice you can reproduce from one number. |

## Camera and presentation

| People say | The term | What it means |
| --- | --- | --- |
| "zoom in when it starts" | cinematic camera, or camera cut | An authored shot takes over from the gameplay camera. |
| "the camera follows behind" | third-person follow camera, with damping | The camera trails its target smoothly. |
| "it moves without me controlling it" | cutscene, or in-engine cinematic | A sequence with limited or no input. |
| "the info on the screen" | HUD | An overlay with health, score, and prompts. |
| "the map changes to a new scene" | scene transition, or level streaming | One environment is swapped or loaded for another. |

## Rendering and performance

| People say | The term | What it means |
| --- | --- | --- |
| "it stutters" | hitch, or frame-time spike | One frame takes far longer than its neighbors. |
| "it's laggy" | low frame rate, input latency, or network latency | Three faults with three fixes. Find out which. |
| "simpler models far away" | level of detail (LOD) | Cheaper meshes at a distance. |
| "don't draw what's off screen" | frustum culling | Objects outside the view are skipped. |
| "draw them all in one go" | instancing, or batching | Many objects share a draw call. |
| "things pop in" | pop-in | An asset or a level of detail appears visibly. |

## Multiplayer

| People say | The term | What it means |
| --- | --- | --- |
| "other players jump around" | jitter, or rubber-banding | Late updates, or a correction from the server. |
| "smooth out the others" | entity interpolation | Remote players are drawn slightly in the past. |
| "respond before the server answers" | client-side prediction | The local result shows at once and is corrected later. |
| "the server decides" | server authority | Clients send inputs, and the server owns the result. |
| "finding each other" | matchmaking, or discovery on a local network | How players end up in the same session. |

## The same thing in each engine

| Concept | Unity | Unreal Engine | Godot | three.js |
| --- | --- | --- | --- | --- |
| Object in the world | GameObject | Actor | Node | Object3D |
| Reusable template | Prefab | Blueprint class | PackedScene | none built in, use a factory function |
| Attachment point | child of a bone Transform | Socket | BoneAttachment3D | child of a Bone |
| Animation logic | Animator Controller | Animation Blueprint | AnimationTree | AnimationMixer, with your own state machine |
| Data asset | ScriptableObject | Data Asset | Resource | plain data |
| Frame step | Update | Tick | _process | the render loop |
| Fixed step | FixedUpdate | physics substepping | _physics_process | none built in, write an accumulator |
