# Poppyville Progress Report 002

_Date: 8 December 2026. Covers the owner's 13 reference videos, the $0 budget decision and the GitHub setup._

## Summary

The owner set the budget to **$0 beyond Claude Pro** and shared 13 reference reels. Their useful ideas are now in
the project as working tools; the risky ones (engagement bait, mass posting, routing work to other AI models) were
rejected. Details: `docs/research/reference-videos-2026-12.md`.

## New and working (136 tests pass)

| Item | What it does |
|---|---|
| `python -m poppyville animatic` | Free, timed storyboard video of any script via ffmpeg. All three pilots render (40 s, 42 s, 44 s). Stamped "ANIMATIC - NOT FINAL"; the tracker refuses it as an episode video. |
| `python -m poppyville title-check` | Kid-safe title and thumbnail-text rules (no clickbait, shouting, emoji spam or calls to action). |
| `python -m poppyville style-prompts` | Prompt sheet of one character in ten styles, rated for free animation. |
| `.claude/skills/` | Six Poppyville slash commands for Claude Code (`/pv-session`, `/pv-plan-week`, `/pv-episode`, `/pv-animatic`, `/pv-review-package`, `/pv-style-test`). |
| `.claude/settings.json` | Safe commands run freely; approve, register, commit and push always ask; `.env` and publishing controls are protected. |
| `.github/` | CI workflow (tests, script validation, secret and media scan), PR template, issue forms for episode ideas and owner review decisions. |
| `scripts/install-third-party.*` | Clones the reviewed YouTube agent skill (MIT) and Kokoro (Apache-2.0) at pinned commits into `third_party/`. |

## Proposed (not built)

Character art, voices, real animation and final assembly for the free route (`docs/free-production-pipeline.md`).
YouTube upload remains unbuilt by design.

## Decisions needed from you

1. **Art style.** Keep the polished 3D look (hard for free) or move to a 2.5D style such as flat vector, paper
   cut-out or storybook (realistic for free)? Use `/pv-style-test` to see options.
2. **GitHub.** Create an empty private repo and push (`docs/setup-claude-code.md`, step 6).
3. **Voices.** Listen to a few Kokoro voices before we commit to them (no child voices exist).

## Next actions

You: unzip, follow `docs/setup-claude-code.md`, run `/pv-session` in Claude Code, and pick a style.
Then: the free quality test on PV-003 in the chosen style.

Spent: $0. Uploaded: nothing.
