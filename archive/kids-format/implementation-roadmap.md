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
