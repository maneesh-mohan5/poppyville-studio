---
name: pv-daily-production
description: Run one complete Poppyville daily production job using only local media tools and the existing Claude subscription. Use for the scheduled daily workflow or an explicitly requested production run.
---

# Poppyville daily local production

Follow `docs/daily-production-architecture.md` and `config/daily-production.json` as the operational contract.

## Mandatory preflight
- Read the current canon and recent approved stories.
- Confirm `enabled` is true before a scheduled production run. If false, report that local setup/pilot approval is incomplete and stop.
- Check local HyperFrames, Kokoro, FFmpeg and ffprobe availability. Do not install or download anything in this skill.
- Check that local-only providers are selected. If any paid/cloud provider is configured or would be used as fallback, stop.
- Check that approved character/location assets exist. If they do not, stop; do not replace the intended style with a slideshow or generic placeholder.
- Ensure only one run is producing media at a time.

## Run
1. Generate one original standalone story using the canon, editorial rules and prior history.
2. Validate structure, timing, title, novelty, continuity and child safety.
3. Create storyboard, shot list, voice map, music/SFX plan and rights manifest.
4. Generate dialogue with the approved local Kokoro voice mapping.
5. Generate original procedural music and soft SFX locally.
6. Render character/scene animation with the local HyperFrames pipeline.
7. Assemble final portrait MP4 with FFmpeg and captions.
8. Run technical and content QC; prepare the human review package.

## Fail closed
- Do not call a paid API or cloud media service.
- Do not download models, install dependencies, or alter configuration during the run.
- Do not publish, upload, schedule, or approve.
- If any prerequisite is missing, report BLOCKED and stop.
- Never label an animatic, storyboard, or static slideshow as the finished episode.

## Report
Report READY_FOR_OWNER_REVIEW only when a real MP4 exists, is playable, has passed the configured technical checks and has a complete review package. Otherwise report BLOCKED with the exact missing prerequisites.
