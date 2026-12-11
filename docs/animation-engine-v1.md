# Poppyville Animation Engine — v1 foundation

## Goal

Move from static storyboard cards to a repeatable, renderer-neutral 2D/2.5D animation workflow. The animation brief must describe visible action, not merely dialogue. This first slice defines the vocabulary and validates it; it does **not** claim to render finished character animation yet.

## Shot contract

Every episode shot may contain an `animation` object:

- `actions[]`: timed character or prop actions. Each event can include `character`, `prop`, `action`, `expression`, `start` and `end`.
- `beats[]`: reserved for synchronized micro-beats and emphasis events.
- `camera.move`: one supported camera move.
- `mood`: scene mood.
- `transition`: cut, match cut, dissolve or wipe.

Times are seconds relative to the start of the shot. Action names, expressions, props and camera moves must exist in `catalog.json`. Character actions must refer to a character in that shot's cast. Events cannot extend beyond the shot duration.

Legacy scripts without an `animation` object remain valid so the rollout does not break existing content.

## Initial animation vocabulary

Character motion: idle breathing, blink, look-at, head tilt, nod, shake-head, wave, point, walk-in/out, run-in-place, jump, hop, sit/stand, laugh, gasp, sneeze, sniff and dance-bounce.

Prop motion: roll, bounce, pop-in/out, slide-in and fall-over.

Expressions: neutral, happy, excited, curious, confused, surprised, worried, sad, sleepy, laughing, guilty, proud and disappointed.

Camera: static, push/pull, pan, tilt, follow-action and reaction-cut.

## Script-writing rules

For every shot, the writer should specify:
1. What the audience sees before the action.
2. One primary physical action.
3. A readable facial expression or reaction.
4. What changes in the scene (a prop moves, a character discovers something, or a visual reveal occurs).
5. A camera choice that supports the action.
6. A sound cue only when it adds meaning or comedy.

Prefer a clear action/reaction rhythm: setup → action → reaction → payoff. Avoid having every character move at once. Keep one focal action per shot, especially for preschool viewers.

## PV-003 apple-story animation direction

- Sophie points to each apple as she counts; each apple gets a small bounce and a clear count label.
- One apple rolls out of frame; use a short follow-action camera move.
- Leo crouches to look under the table; Charlie sniffs the floor and tilts his head.
- Charlie sneezes; the hidden apple rolls into view.
- Sophie gathers the five apples in a neat row; count labels appear one at a time.
- Charlie reaches toward an apple and freezes when Emma looks over; finish on a funny guilty expression.

Keep the object count exact: show five apples in the counting reveal. Do not create extra duplicate apples in background decoration.

## Implementation boundaries

- Local-only, zero paid APIs and no hosted rendering.
- Reusable layered SVG/HTML character assets with named parts are the intended first renderer target.
- GSAP/CSS timeline support may be added in the renderer layer; this specification stays independent of a specific animation runtime.
- No generated character assets are included in this commit.
- No MP4, WAV, model, cache or generated media files belong in Git.
- Publishing remains disabled and manual owner approval remains mandatory.

## Acceptance criteria for this milestone

- Existing episode records without animation instructions continue to validate.
- Known actions and expressions pass validation.
- Unknown actions, characters outside the shot cast, invalid event timing and unsupported camera moves fail closed.
- A sample PV-003 shot can express character, prop and camera movement in structured data.
- Tests must be run in the local project environment before this milestone is called verified.


## Renderer implementation update — 9 Dec 2026

The local HyperFrames composition layer now consumes each shot's normalized `animation` object:

- Character movement: look-at, head tilt, nod, head shake, wave, point, walk-in/out, jump, hop, sit/stand, laugh, gasp, sneeze, sniff and dance-bounce.
- Expressions: supported expression labels trigger a simple eye/face emphasis animation on the procedural placeholder puppet.
- Props: supported prop IDs receive a visible emoji prop node and can roll, bounce, pop in/out, slide in or fall over.
- Camera: push-in, pull-out, pan, tilt and follow-action apply a shot-level camera transform.
- Existing entrance, idle breathing and dialogue mouth movement remain as baseline behaviour.
- Legacy scripts without animation instructions retain their previous basic entrance/idle behaviour.

This is the first executable movement layer, not final character art. The procedural placeholder characters remain visibly labelled and are not eligible for owner review as a finished episode. Custom approved SVG puppets are loaded as artwork; detailed facial/limb rig compatibility still needs a defined SVG layer contract and tests.

New renderer tests cover character action timelines, prop rolling, expression emphasis and legacy fallback. They have been committed but not run in a live project environment yet.
