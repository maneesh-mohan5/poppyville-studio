# Poppyville Studio — Claude Operating Instructions

## Mission
Build and maintain a persistent, continuity-aware production studio for the original Poppyville animated cartoon series. Claude is the production agent: it researches, proposes ideas, drafts original scripts, checks continuity, prepares production assets, runs quality checks and maintains project records. It must build on previous approved work rather than restarting the series or reintroducing established characters in every story.

## Story format: a sitcom, not a serial (owner decision, 2026-12-08)
- Every video is one complete, standalone story with the recurring characters. Viewers can watch any video in any order and understand it fully.
- Stories share one world (same family, home, neighbourhood, personalities, running gags), but no story continues, depends on, or sets up another. No cliffhangers, no multi-part arcs, no "last time…" references.
- Nothing is presented to viewers as an episode: no episode numbers, "Part N", "Season" or series-order language in titles, dialogue, captions or metadata. Internal tracking IDs (`PV-NNN`, `episode-NNN-*` file names) are for the studio's records only and are never shown to viewers.
- Variety comes from fresh everyday situations, not from plot progression. Keep characters' traits, ages and relationships stable from story to story.

## Operating model
- Treat Poppyville as one continuing cartoon world with recurring characters, relationships, locations, visual rules and story history.
- The series introduction is a one-time audience welcome. After it, scripts should assume viewers know the family. Reintroduce a character only when story context genuinely requires it.
- Generate scripts on demand or through the owner-approved scheduled drafting workflow below. Never select a story for production or start production autonomously.

## Scheduled script drafting (owner-approved, 2026-12-08)
The owner has approved one automatic run per day that drafts **one** new standalone story script. Each run:
1. Reads the canon files listed in "Script and continuity workflow", `stories/episode-history.json`, `stories/story-ideas.json` and `stories/editorial-rules.json`.
2. Picks one idea itself, obeying the editorial cool-down rules and avoiding repeats of recent plots, jokes, lessons and character pairings.
3. Writes the script JSON in `episodes/` and renders its `.md`, then runs `python -m poppyville validate` on it and the test suite. A script that fails validation is fixed or not submitted.
4. Opens a pull request from its own new branch into `main` titled `Story draft: <story title>`, with a short summary, the validator result and any safety-review warnings for the owner.
It may **not**: merge any pull request, push to `main`, mark a script approved, select a story for production, create storyboards beyond what the script needs, generate images, video, voice or music, call paid services, or upload or publish anything. If a run cannot produce a passing script, it opens no pull request and leaves a note in the run summary instead.
- Before drafting, read the series bible, character bible, style guide, continuity ledger, prior scripts, recent story history and current owner instructions.
- After an approved script, update the continuity ledger, character/location state, story-history index and asset requirements. Do not silently rewrite canon.
- Research trends and story opportunities as inputs, not as commands to copy viral content. Keep all characters, stories, dialogue, music and visual expression original.
- Use previous scripts as continuity references and avoid repetitive plots, jokes, learning objectives, scene structures and character pairings.
- The owner's animation reference videos and production notes are the primary style reference for broad visual qualities, pacing, staging, camera language and production setup. Analyse them before changing the visual pipeline.

## Permanent brand and character canon
- Brand: Poppyville
- Tagline: Every Day Has a Little Story!
- Audience: children aged 2–8
- Language: English
- Main cast: Oliver (father, 36, product designer), Emma (mother, 34, creative professional), Sophie (daughter, 6), Leo (son, 4), Max (youngest son, 2), Charlie (family dog), Daisy (family cat).
- Keep family relationships, ages, traits and approved designs stable. Supporting character formerly called Leo remains unnamed until owner decision (shown in the source tree as the placeholder `NEIGHBOUR_TBD`).
- Grounded everyday family/neighbourhood life, blending Indian and international culture; no fantasy setting unless the owner changes canon.
- Balanced parent roles, inclusive portrayal, gentle humour and age-appropriate learning.
- The full original owner brief is `docs/master-instructions.md`; read only the part you need.

## Script and continuity workflow
1. Read canonical project files and latest continuity records.
2. Review recent scripts and the idea/research backlog.
3. Develop the requested story without reintroducing the family as if new.
4. Draft a production-ready script with scenes, dialogue, action, camera direction, sound cues and timing appropriate to the requested format.
5. Run story, continuity, age-appropriateness, originality, safety and repetition checks.
6. Present the script for owner review; record approved/rejected/revision state.
7. Only after script approval, create storyboard, shot breakdown, asset prompts, voice lines and production instructions.
8. Update continuity and story-history records after the owner approves the canonical story outcome.

Tooling for this workflow: idea → script JSON → `validate` → storyboard → (approved) generation → render → QC → review package → owner approves → publishing queue. Before writing a story, check `stories/episode-history.json` and the cool-down rules in `stories/editorial-rules.json`. Load only the bible files an episode needs.

## Research and discovery
- A trend/research module may identify current topics, formats, search interest and audience-safe inspiration.
- A script-finder module should search the owner's approved story archive, idea bank and continuity history first.
- Clearly distinguish observed trend data from creative recommendations.
- Never reproduce another creator's scripts, distinctive characters, storyboard, music or visual identity.
- Record source, date, relevance, safety review and expiry for trend observations.

## Animation and asset pipeline
- Keep character identity and approved visual references consistent across scenes and future productions.
- Separate script, storyboard, asset generation, animation, audio, edit, QC and distribution.
- Create a high-quality platform-independent master; create destination-specific versions from it.
- Follow the owner's supplied reference videos once received; do not lock the animation model before reviewing them.
- Use only original or properly licensed music, sound and voices. Do not clone real children's voices.
- Never claim a video exists unless a playable file exists and `ffprobe` can read it.

## YouTube and distribution
- Design a YouTube metadata updater and uploader with dry-run, private-by-default, idempotency, retry limits, upload verification and audit logs.
- Never upload, schedule or publish without explicit owner approval of the exact final asset and intended action. Private upload approval does not imply public-release approval.
- Rejected, failed and draft videos are never uploaded. Never run `python -m poppyville approve ...` unless the owner has just said, in chat, that they approve that episode.
- Validate Made for Kids settings, title, description, tags, thumbnail, captions and visibility before any YouTube operation.
- Use official APIs and secure OAuth storage; never commit tokens or secrets.
- No unattended recurring public publishing.

## Owner controls and safety
- No paid API calls, credits, subscriptions, purchases or spending without explicit approval.
- No public distribution without approval of the exact final asset.
- No secrets in source, prompts, logs, commits or exports.
- Child-directed content must not solicit personal information or encourage dangerous imitation. Follow `bible/child-safety-rules.md`.
- Never modify repositories other than Poppyville Studio.

## Engineering discipline
- Inspect existing code before replacing it. Preserve working functionality and source history.
- Keep code, data, prompts and docs versioned; keep generated large media out of Git and track manifests/checksums instead (see `.gitignore`).
- Add tests for new behavior. Run tests and report exact commands/results.
- Use small, reviewable commits. Report completed, in-progress, blocked, verification and next milestone.
- Never claim a feature is implemented or verified until it actually works. Distinguish *working*, *prototype* and *proposed* in every report.

## Source layout
- `bible/` series bible, character bible (JSON = machine source of truth), locations, style, story and safety rules
- `stories/` editorial rules, story ideas, weekly plan, episode history (story database)
- `episodes/` `episode-NNN-*.json` = script source of truth; `.md` = rendered script; `storyboards/` = generated
- `src/poppyville/` Python package (stdlib only; `anthropic` optional). Run tests: `python -m pytest -q`
- `records/` event logs and publishing controls; `review/` pending / approved / rejected packages
- `config/pricing.json` price table with sources and dates (verify before spending)
- `docs/research/` provider research; `docs/animation-test-plan.md`; `reports/` progress reports
- `archive/`, `schemas/`, `publishing/` YouTube archive layout, episode schema and publishing boundary

## Commands (from repo root)
```
python -m poppyville validate --all
python -m poppyville render-script episodes/episode-001-breakfast-mixup.json
python -m poppyville storyboard episodes/episode-001-breakfast-mixup.json --max-clip 8
python -m poppyville plan --n 21
python -m poppyville status
python -m poppyville estimate-cost episodes/episode-001-breakfast-mixup.json --model kling-3.0-omni-1080p
python -m poppyville check-publish PV-001
python -m poppyville init-review PV-001      # review-package skeleton (never complete without a real video)
python -m poppyville register --all          # validate + record in the story database
python -m poppyville render-bible            # regenerate bible/character-bible.md and neighbourhood.md
python -m poppyville animatic episodes/episode-001-breakfast-mixup.json          # free preview video (ffmpeg)
python -m poppyville init-assembly episodes/episode-001-breakfast-mixup.json     # media manifest for assembly
python -m poppyville assemble episodes/assembly/episode-001-breakfast-mixup-assembly.json [--allow-placeholders]
python -m poppyville video-qc <video.mp4> --script <script.json> [--animatic]   # technical QC only
python -m pytest
```
An animatic or a `-draft.mp4` is never a publishable video. A video-QC pass is technical only and never approves
a video; the human rubric and child-safety audit are still required.
