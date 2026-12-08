# Implementation Roadmap

This roadmap is derived from Progress Report 001 and the current repository state. It separates implemented legacy work from new work that still needs importing, inspection and testing.

## Stage 1 — Source import and baseline audit
- Import the original project archive without overwriting repository governance files.
- Inventory all files, dependencies, scripts, tests, data and large assets.
- Inspect for secrets and generated binaries before committing.
- Reconcile legacy character names to Oliver, Emma, Sophie, Leo, Max, Charlie and Daisy.
- Run the actual test suite and capture exact output.

## Stage 2 — Script and asset review
- Review the three pilot scripts and their safety edits.
- Confirm visual character bible and obtain owner approval for character designs.
- Produce consistent character reference sheets only after design direction is approved.
- Build asset manifests and rights tracking.

## Stage 3 — Local rendering and QC
- Implement deterministic assembly around FFmpeg.
- Add vertical 9:16 render presets and audio mixing.
- Add technical QC for resolution, frame rate, duration, black frames, audio clipping, captions and missing assets.
- Keep provider-generated media out of Git; track checksums and metadata.

## Stage 4 — One controlled quality test
- Select one video provider only after owner approval.
- Confirm provider, cost, cap, account funding and no auto-recharge before any paid call.
- Run only the exact approved test; compare character consistency, motion, render quality, retry rate and cost.
- Do not proceed if the test exceeds the approved cap.

## Stage 5 — YouTube integration (later)
- Implement official YouTube Data API OAuth and resumable upload only after requirements review.
- Dry-run first; private upload only after exact-asset approval.
- Verify processing, audience designation and privacy status.
- Public release/scheduling requires a separate explicit approval.

## Stage 6 — Operational dashboard (last)
- Add episode status, costs, QC, approvals, upload status and audit history.
- No autonomous episode generation or publishing. Any automation must be opt-in and narrowly scoped.

## Current gate
The original archive is located in the user's Library, but its contents have not yet been imported or re-tested in this repository. Do not claim legacy tests pass until the archive is inspected and tests are run again.
