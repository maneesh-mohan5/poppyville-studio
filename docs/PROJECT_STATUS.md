# Project Status

**Updated:** 2026-12-08 (repository continuation)  
**Repository:** `maneesh-mohan5/poppyville-studio` (private)

## Source import and canon reconciliation (completed 8 Dec 2026)

- The full source tree (code, tests, bible, stories, pilot drafts, records, docs) was merged into this repository
  with `--allow-unrelated-histories`, so both the original archive history and this repository's governance history
  are preserved. Conflicts in `CLAUDE.md`, `README.md` and `.gitignore` were resolved with the governance text first.
- The cast was renamed to the locked canon everywhere except the owner's verbatim original brief
  (`docs/master-instructions.md`): Kiran→Oliver, Anika→Emma, Riya→Sophie, Kabir→Leo, Avi→Max, Momo→Charlie,
  Pepper→Daisy. The supporting friend formerly called Leo is now unnamed pending the owner (`leos_friend`).
- The owner's 13 reference videos were analysed (`docs/research/reference-videos-2026-12.md`); new working tools
  were added: free animatic renderer, kid-safe title check, style-prompt sheets, `/pv-*` production skills.
- The three pilot scripts remain unselected drafts. The series introduction is still the first deliverable.
- Owner decisions from pull request #1 (branch `import-source-tree`) were carried onto `main`: the sitcom format
  (standalone stories, no episode labels shown to viewers; `title-check` now rejects them) and the daily scheduled
  script-drafting run that may only open pull requests. Pull request #1 is now superseded by this merge and can be closed.
- The supporting friend is `leos_friend` on `main` (the PR used `NEIGHBOUR_TBD`); the owner still needs to name him.

## Verified

- `python -m pytest -q`: **140 passed**; `python -m poppyville validate --all`: 3 of 3 pass.
- One CI workflow (`.github/workflows/tests.yml`) now runs the real test suite, validates scripts and scans for
  secrets and media on every push.
- No video render of an episode, paid generation call, or upload was performed. Animatics are timing drafts only.

## Next engineering work

1. Develop/approve visual reference sheets for the seven main characters, using the new claymation direction as a style reference rather than copying the example.
2. Write and approve the series-introduction script and narration.
3. Build a controlled end-to-end animation, audio, assembly and QC workflow.

## Controls

- Platform-independent master production; destination-specific exports.
- Episodes are produced only on demand.
- No paid API, credits, subscription or spend without explicit approval.
- No public distribution without approval of the exact final asset.
- No credentials or private tokens in Git.

## Owner-approved daily local production initiative (8 Dec 2026)

The owner has now authorised one complete automated production run per day, with manual review before any publishing. This supersedes the earlier on-demand-only production boundary.

A dedicated branch, `feature/daily-local-production`, contains:
- `docs/daily-production-architecture.md`: end-to-end local architecture, scheduling constraints, safety/spend gates and acceptance criteria.
- `docs/daily-production-task-prompt.md`: copy-ready instructions for a Claude Code Desktop **local** scheduled task.
- `config/daily-production.json`: local-only production settings; deliberately disabled pending setup and a supervised pilot.
- `.claude/skills/pv-daily-production/SKILL.md`: orchestration skill with fail-closed behavior.
- Updated `CLAUDE.md` and `docs/free-production-pipeline.md` to reflect the owner's new decision.

### Important limitations
- This is a phase-gated implementation plan and Claude Code configuration, not a working end-to-end video generator yet.
- The existing script validator, storyboard builder and animatic renderer are working; full animation, local dialogue generation, procedural music/SFX, final assembly and full-media QC remain to be implemented and tested.
- Initial target is local 2D/2.5D puppet animation using HyperFrames, Kokoro local TTS and FFmpeg. It is not premium generative 3D.
- The recorded laptop has an i5-9300H and 8 GB RAM; GPU/VRAM is unknown. Avoid large local video/audio models and run media jobs sequentially.
- Claude Desktop local scheduled tasks require Claude Desktop running and the laptop awake. The owner's existing Claude subscription allowance is subject to usage limits.
- No additional paid API, credits, subscriptions, hosted rendering or spend. No upload, scheduling or publication; exact final asset must be reviewed by the owner.
- Do not enable `config/daily-production.json` until a complete supervised pilot passes.

### Next engineering gates
1. Install and verify local HyperFrames, Kokoro and FFmpeg on the owner's Windows machine.
2. Create and approve consistent character/location puppet assets.
3. Implement procedural audio, scene rendering, final assembly and QC.
4. Render one full pilot and measure RAM, time, visual quality and voice suitability.
5. Only then enable the local daily schedule.

