# Poppyville visual target and renderer upgrade plan

**Owner visual reference:** the uploaded `sophie-3d-test.mp4` (4.03 s, 540x960, 9:16).  
**Creative reference:** the owner's YouTube reference channel is a broad quality/pacing reference only. Do not copy its characters, stories, scripts, music, assets, or distinctive visual identity.

## Visual direction

The Sophie test establishes the target character treatment:
- soft, polished 3D-cartoon proportions with a large expressive head and eyes;
- smooth, rounded forms, clean hair silhouettes and readable clothing shapes;
- warm, soft studio-style lighting, gentle shadows and a pastel family-home palette;
- a clear, uncluttered vertical composition with the character fully visible.

Treat this as a **minimum character-look reference**, not a finished episode style. The final show must add more visual variety and cinematic storytelling while keeping the character model consistent.

## Required upgrades before calling a pilot production-ready

### 1. Character identity and rig
- Build one approved, reusable model/asset pack per permanent character (Oliver, Emma, Sophie, Leo, Max, Charlie and Daisy).
- Lock reference views, proportions, hair, outfit palette, facial landmarks and scale relationships.
- Provide named rig controls for head, torso, upper/lower arms, hands, upper/lower legs, feet, eyes, eyelids, brows and mouth shapes.
- Support blink, gaze direction, phoneme/viseme mouth shapes, smile, frown, surprise, worry and laughter.
- Keep a character identity check in every generated scene; reject visible model drift rather than silently accepting it.

### 2. Environment and scene design
- Replace flat gradient-only backgrounds with reusable, layered sets: family living room, kitchen, garden, bedroom, school, neighbourhood street, shop and park.
- Use foreground/midground/background depth, props with contact shadows, consistent light direction and readable colour separation.
- Reuse set assets to reduce render time, but vary camera framing and prop placement to avoid repetitive scenes.

### 3. Cinematic staging and movement
- Every shot needs a clear focal character or prop and one primary action.
- Use a purposeful mix of wide, medium, close-up and reaction shots; do not keep the camera fixed on a full-body character for an entire short.
- Animate anticipation, action, follow-through and reaction. Use natural weight shifts, foot contact, hand-to-object interaction and eye-lines.
- Use camera push/pull, pans and follow moves only when they help the story; avoid constant zooming.
- Build visual comedy through timing, reaction holds, prop reveals and character interaction.

### 4. Audio and edit
- Dialogue must be timed to the acting, with mouth movement aligned to the spoken line.
- Use distinct, consistent adult synthetic voices for the family; do not clone real people or children's voices.
- Add original music and sound effects only where they improve the beat. Keep dialogue clear and music underneath it.
- Create a polished opening beat, clear story progression and a satisfying visual payoff within 30–45 seconds.

## Faster production workflow

Use a staged, cached pipeline rather than re-rendering everything on every change:

1. **Preflight:** validate script, cast, locations, required assets and rights manifest before rendering.
2. **Shot plan:** create all shot descriptions, camera plans, actions, dialogue timings and asset requirements in one pass.
3. **Asset reuse:** cache approved character, environment, prop and voice assets by content hash; regenerate only changed assets.
4. **Fast preview:** render low-resolution, draft-quality shot previews first and assemble a contact sheet/animatic for review.
5. **Targeted fixes:** rerender only failed or changed shots; do not rerender approved shots.
6. **Final render:** render approved shots at 1080x1920 and assemble once with FFmpeg.
7. **QC:** verify duration, resolution, frame rate, audio presence, clipping, black frames, missing assets, subtitle safe areas and file playability.
8. **Owner review:** deliver the exact MP4 and QC report. Never auto-approve, upload, schedule or publish.

Cache keys must include the shot spec, character/scene asset versions, renderer version and relevant audio inputs. A change to one shot must not invalidate unrelated shots.

## Cloud connector boundary

The project may support cloud providers through replaceable provider adapters, but connectors are not themselves video renderers. A provider is usable only if it exposes the exact required operation (for example, image/video generation, voice generation, storage or render-job status).

- Keep local rendering as the zero-additional-cost fallback while it remains viable.
- Keep cloud providers disabled by default.
- Require explicit owner approval before connecting a paid provider, uploading project assets, or incurring credits/usage charges.
- Store credentials in the user's secure secret store, never in Git or project files.
- Record provider, model, licence/usage terms, input assets, output IDs and cost estimate in a per-job manifest.
- Do not upload private repository contents or personal data to a provider unless the owner explicitly authorizes it.
- Publishing remains a separate manual approval step.

## Performance targets for the first supervised pilot

These are engineering targets to measure, not claims that the current renderer already meets them:
- draft preview: 540x960 at 12 fps;
- final master: 1080x1920 at 24 fps;
- one media render job at a time on the owner's current laptop;
- reuse cached assets and unchanged shot renders;
- report wall-clock render time, peak memory and per-stage duration;
- fail clearly when a required asset or tool is missing; never label a placeholder animatic as a finished cartoon.

## Current limitations

The current HyperFrames composition layer provides deterministic 2D/2.5D motion and uses placeholder characters when approved puppets are absent. The uploaded Sophie test is a separate 3D-style visual sample; the repository renderer does not yet reproduce that 3D character quality. Do not claim otherwise. The next meaningful milestone is a rigged, approved Sophie model and one fully staged 30–45 second pilot, not simply adding more motion names to the current placeholder renderer.
