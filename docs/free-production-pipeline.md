# Free ($0 additional) daily production pipeline

**Owner-approved target:** one complete Poppyville Short per day, created locally and saved for owner review. No automatic upload or publishing.

**Current implementation status:** script generation, validation, storyboards and a basic animatic are working. Full character animation, local voice production, original music/SFX generation, final assembly and automated QC are not yet implemented or verified. See `docs/daily-production-architecture.md`.

## Why this design

The owner wants no additional paid APIs, credits, subscriptions or hosted rendering. The laptop previously recorded for this project is a Lenovo Legion Y540 with an Intel Core i5-9300H and 8 GB RAM; its GPU/VRAM is unknown. Large local generative video models and MusicGen are not suitable assumptions for this machine.

The practical first target is a **polished 2D/2.5D puppet-animation pipeline**, not full 3D:
- HyperFrames renders HTML/CSS/SVG/GSAP compositions locally.
- Reusable layered character and location assets preserve identity between scenes.
- Kokoro local TTS provides repeatable adult synthetic voices.
- Project code creates original procedural background music and sound effects.
- FFmpeg assembles dialogue, music, effects, captions and video into a 9:16 MP4.

This is a cost-constrained style treatment, not equivalent to premium 3D cartoon video generation. The owner must review the first visual test against the supplied reference videos before the style is locked.

## Pipeline stages

| Stage | Tool | Status |
|---|---|---|
| 1. Choose story and plan | Existing Poppyville idea planner + Claude subscription | Script-only automation exists; full daily production is gated |
| 2. Write and validate script | Existing JSON writer, story validator, novelty checker | Working |
| 3. Storyboard | Existing storyboard builder | Working |
| 4. Animatic | Existing FFmpeg renderer | Working; timing draft only, not final cartoon |
| 5. Character and location assets | Reusable SVG/PNG puppet assets | Not built/approved |
| 6. Character voices | HyperFrames local Kokoro TTS | Proposed; needs local install and voice test |
| 7. Music and sound effects | Original procedural project-generated audio | Not built |
| 8. Animation | HyperFrames local HTML/CSS/SVG/GSAP render | Proposed; needs compositions and asset library |
| 9. Final assembly and QC | FFmpeg/ffprobe + Poppyville checks | Partial; full episode QC not built |
| 10. Owner review | Local review package | Skeleton exists; final-media evidence not yet integrated |
| 11. Publishing | YouTube | Not built; always requires exact-asset owner approval |

## Offline media rules

- Use HyperFrames local rendering only. Do not sign in to HeyGen or use its cloud rendering.
- Use the local Kokoro voice command only after the runtime and model are installed and verified. HyperFrames documents `npx hyperframes tts` as local Kokoro TTS; first use may download model files.
- Do not enable MusicGen on the 8 GB low-memory profile. Generate original procedural music and SFX with local code.
- Do not use ElevenLabs, Gemini, Lyria, HeyGen hosted voices, cloud music libraries, hosted video generation or other paid/external fallbacks.
- Never use real children's voices or clone a real person's voice. Use distinct adult synthetic voices and review their suitability.
- Verify the exact model, voice-pack and dependency licences at installation time. Keep a rights manifest for every generated or sourced asset.
- No external model downloads, package installs or updates during a scheduled daily run.

## Daily scheduling

Use a **Claude Code Desktop local scheduled task**, not a cloud task:
- It can access local assets, HyperFrames, Kokoro and FFmpeg.
- Claude Desktop must be running and the computer awake at the scheduled time.
- The existing Claude subscription allowance is used for the script and creative decisions; usage limits still apply.
- The owner chooses the daily time in Asia/Kolkata.
- A missed run is skipped; do not produce multiple catch-up episodes.
- GitHub stores code and small manifests, not large MP4/WAV/model files.
- GitHub Actions is used for tests, not heavy media rendering. Private-repository hosted runners have plan-dependent free quotas and can incur charges if exceeded.

The copy-ready task instructions are in `docs/daily-production-task-prompt.md`. The task skill is `/pv-daily-production`.

## First quality gate

Before enabling daily automation:
1. Install/check Node.js, HyperFrames and FFmpeg.
2. Verify a local Kokoro voice works with no API key.
3. Create and approve consistent character/location puppet assets.
4. Render one complete pilot with dialogue, music, effects, captions and animation.
5. Measure peak RAM and render duration on the actual laptop.
6. Run automated QC and owner visual/audio review.
7. Enable `config/daily-production.json` only after the supervised pilot passes.

The master config is deliberately `enabled: false` until all seven steps pass. The scheduled task must report BLOCKED if any required tool or approved asset is missing.

## Official references

- HyperFrames CLI and local render commands: https://github.com/heygen-com/hyperframes
- HyperFrames authentication and offline media fallback documentation: https://github.com/heygen-com/hyperframes/blob/main/docs/guides/authentication.mdx
- HyperFrames local TTS CLI: https://github.com/heygen-com/hyperframes/blob/main/docs/packages/cli.mdx
- Blender command-line rendering (future full-3D alternative): https://docs.blender.org/manual/en/4.5/advanced/command_line/arguments.html
- GitHub Actions billing and quotas: https://docs.github.com/en/actions/concepts/billing-and-usage
