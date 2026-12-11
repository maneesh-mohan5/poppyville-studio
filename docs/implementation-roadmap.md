# Implementation Roadmap

Poppyville is a recurring cartoon series with persistent characters and continuity. Claude should generate original scripts from the established canon and prior approved scripts. The first creative presentation may introduce the world and family once; later stories should not repeatedly reintroduce them.

## Stage 1 — Source recovery and repository
- [x] Inspect original project archive (87 tracked files).
- [x] Run baseline tests (118 passed in extracted working copy).
- [x] Migrate permanent main-cast names in working copy.
- [x] Define the series-introduction brief.
- [ ] Import complete source tree into private GitHub repository.
- [ ] Add CI and verify a fresh checkout.

## Stage 2 — Reference and canon lock
- [ ] Review owner's animation reference videos and production notes.
- [ ] Write a style-reference analysis: character proportions, materials, lighting, movement, camera, staging, pacing, sound and scene transitions.
- [ ] Update visual bible only from reviewed references.
- [ ] Lock main character reference sheets and recurring environment designs.
- [ ] Confirm series bible, character bible and continuity record format.

## Stage 3 — Claude creative agent
- [ ] Implement canon/context loader.
- [ ] Implement script finder over approved scripts and idea archive.
- [ ] Implement continuity ledger and approved-script versioning.
- [ ] Implement script generator with story/continuity/safety/repetition validators.
- [ ] Implement trend research and idea ranking with dated sources.
- [ ] Add human review/approval state before scripts become canon.

## Stage 4 — Production pipeline
- [ ] Build storyboard and shot-list generation.
- [ ] Add asset registry and character-reference conditioning.
- [ ] Implement animation/render workflow after style references are analysed.
- [ ] Integrate original/licensed voice, sound and music.
- [ ] Build platform-independent master assembly and destination-specific exports.
- [ ] Add visual/audio/technical QC and review package.

## Stage 5 — YouTube operations
- [ ] Implement metadata generator/updater using official APIs.
- [ ] Implement dry-run and duplicate-safe private upload.
- [ ] Add Made for Kids validation, processing verification and audit log.
- [ ] Require explicit approval of exact asset/action before upload.
- [ ] Require separate approval for public visibility or scheduling.

## Owner controls
- No autonomous episode selection or production.
- Claude can research and prepare script ideas, but owner chooses what to develop.
- No paid APIs, credits, subscriptions or spending without explicit approval.
- No upload or public release without approval of the exact final asset.
- No credentials or private tokens in Git.
- No copying distinctive expression from reference channels.

## Owner-approved change: daily local full production (8 Dec 2026)

The owner has authorised one automated local production run per day, including script, voice, original music/SFX, animation, finished MP4 and QC. Manual review is required before publishing. This supersedes the older on-demand-only and script-only boundaries above.

### Updated execution order
- [x] Define zero-additional-cost local production architecture.
- [x] Add `config/daily-production.json` with local-only provider policy and master enable switch OFF.
- [x] Add `/pv-daily-production` skill and Claude Desktop local scheduled-task prompt.
- [ ] Verify HyperFrames local renderer, Kokoro local TTS and FFmpeg on the owner's laptop.
- [ ] Create and owner-approve reusable 2D/2.5D character and location assets.
- [ ] Implement local dialogue timing and audio rendering.
- [ ] Implement original procedural music and sound-effect generation.
- [ ] Implement HyperFrames scene composition and animation from storyboard data.
- [ ] Implement final MP4 assembly, loudness/caption checks and visual/audio QC.
- [ ] Render one full supervised pilot and measure resource use.
- [ ] Enable one daily Claude Code Desktop local scheduled task after the pilot passes.

The recorded laptop is an i5-9300H with 8 GB RAM and unknown GPU/VRAM. The initial free target is polished 2D/2.5D puppet animation, not premium generative 3D. No paid services or cloud media fallbacks are permitted. The laptop must be awake and Claude Desktop running for local scheduled production. Missed runs are skipped, not accumulated.

See `docs/daily-production-architecture.md` and `docs/daily-production-task-prompt.md`.

