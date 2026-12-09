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
- **Owner decision, 2026-12-08:** one fully automated local production run per day is authorised, including story, dialogue, local voices, original music/SFX, animation, final MP4 and QC. This supersedes earlier on-demand-only and script-only boundaries.
- Daily production is local-only and uses the existing Claude subscription allowance plus free local tools. No additional paid API, credit, subscription, hosted rendering or purchase is allowed.
- A daily run may create one review-ready candidate, but may never approve, upload, schedule or publish it. The owner must review the exact final MP4 before any distribution.
- Daily production is phase-gated: until local dependencies, approved character assets, a complete renderer and a supervised pilot are verified, scheduled runs must report BLOCKED rather than create an animatic or placeholder and call it a finished episode.

## Daily local production (owner-approved, 2026-12-08)
One local scheduled production run per day is authorised. The target is one original standalone 30–45 second English 9:16 Short.

- The run reads canon, approved story history, recent drafts, editorial rules and child-safety requirements before selecting a fresh story.
- It creates and validates the script, storyboard, dialogue plan, voice map, music/SFX plan and rights manifest.
- Once local setup is complete, it generates dialogue with local Kokoro voices, original procedural music/SFX, character animation with local HyperFrames, then assembles and QC-checks a real MP4 with FFmpeg.
- Each run writes a complete review package and reports `READY_FOR_OWNER_REVIEW` only when a real playable MP4 and required QC evidence exist. Otherwise it reports `BLOCKED` with exact reasons.
- Use a **Claude Code Desktop local scheduled task** because media rendering needs the owner's local tools and assets. The app must be running and the computer awake. The owner chooses the daily time. A missed run is not made up with multiple videos.
- Claude's existing subscription allowance is used for story generation. Usage limits apply; do not claim unlimited daily model usage.
- The initial media path is 2D/2.5D SVG/HTML/GSAP puppet animation, local Kokoro TTS, procedural music/SFX and FFmpeg. It is not premium generative 3D. Do not silently substitute a paid/cloud service.
- Until local tools, approved character assets, the renderer and a supervised full pilot are verified, the daily task must stop at the last safe stage and report BLOCKED.
- The daily run may not approve the episode, modify publishing controls, upload, schedule, publish, change visibility, install packages, download models, or spend money.
- Keep MP4/WAV/model binaries out of Git. Commit only source, scripts and small metadata/manifests.
- The authoritative design and task prompt are `docs/daily-production-architecture.md` and `docs/daily-production-task-prompt.md`; the master enable switch is `config/daily-production.json` and remains false until the supervised pilot passes.
- **Production engine (implemented 9 Dec 2026):** stages after the script are run by
  `python -m poppyville produce <script.json>` (`docs/production-engine.md`). It reports `READY_FOR_OWNER_REVIEW`,
  `TECH_TEST_COMPLETE` (placeholder art or no voices; never an episode) or `BLOCKED`, and never approves, uploads or
  publishes. A scheduled run must treat `TECH_TEST_COMPLETE` as BLOCKED.

### Story notes for every run
- Install first: `python -m pip install -e ".[test]"`; after that `python -m poppyville ...` works without PYTHONPATH.
- The unnamed supporting friend has id `leos_friend` (an older note called him `NEIGHBOUR_TBD`). Do not use him or any
  other supporting character until the owner names and approves them.
- The series introduction (`episodes/episode-000-series-introduction.json`, category `series_introduction`) is a
  one-time welcome, not a story: never write another and never use it as a format example. Use the formats in
  `.claude/skills/pv-episode/formats.md`.
- Run `python -m poppyville title-check --episode <file>`; titles must pass (no episode, part or season labels).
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
- Keep family relationships, ages, traits and approved designs stable. Supporting character formerly called Leo remains unnamed until owner decision.
- Grounded everyday family/neighbourhood life, blending Indian and international culture; no fantasy setting unless the owner changes canon.
- Balanced parent roles, inclusive portrayal, gentle humour and age-appropriate learning.

## Script and continuity workflow
1. Read canonical project files and latest continuity records.
2. Review recent scripts and the idea/research backlog.
3. Develop the requested story without reintroducing the family as if new.
4. Draft a production-ready script with scenes, dialogue, action, camera direction, sound cues and timing appropriate to the requested format.
5. Run story, continuity, age-appropriateness, originality, safety and repetition checks.
6. Present the script for owner review; record approved/rejected/revision state.
7. Only after script approval, create storyboard, shot breakdown, asset prompts, voice lines and production instructions.
8. Update continuity and story-history records after the owner approves the canonical story outcome.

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
- Character style (owner decision, 2026-12-09): **soft 3D-style cartoon**. Characters are rigged SVG puppets generated by
  `src/poppyville/animation/puppets.py` (`python -m poppyville puppets`), with separate head, eyes, eyelids, brows, mouth,
  arms, legs, ears and tail moved by `animation/rig_motion.py`. `puppet-candidate.svg` is review art and only appears in
  tech tests; `puppet.svg` (approved) is created only by `python -m poppyville approve-puppet <id>`, which Claude never
  runs unless the owner has just approved that character in this chat. Review page: `assets/characters/puppet-lab.html`.

## YouTube and distribution
- Design a YouTube metadata updater and uploader with dry-run, private-by-default, idempotency, retry limits, upload verification and audit logs.
- Never upload, schedule or publish without explicit owner approval of the exact final asset and intended action. Private upload approval does not imply public-release approval.
- Validate Made for Kids settings, title, description, tags, thumbnail, captions and visibility before any YouTube operation.
- Use official APIs and secure OAuth storage; never commit tokens or secrets.
- No unattended recurring public publishing.

## Owner controls and safety
- No paid API calls, credits, subscriptions, purchases or spending without explicit approval.
- No public distribution without approval of the exact final asset.
- No secrets in source, prompts, logs, commits or exports.
- Child-directed content must not solicit personal information or encourage dangerous imitation.
- Never modify repositories other than Poppyville Studio.

## Engineering discipline
- Inspect existing code before replacing it. Preserve working functionality and source history.
- Keep code, data, prompts and docs versioned; keep generated large media out of Git and track manifests/checksums instead.
- Add tests for new behavior. Run tests and report exact commands/results.
- Use small, reviewable commits. Report completed, in-progress, blocked, verification and next milestone.
- Never claim a feature is implemented or verified until it actually works.

## Working toolkit in this repository (merged 8 Dec 2026)
The rules above govern. This section describes the code and data that implement them.

### Canon note
Main cast is locked as Oliver, Emma, Sophie, Leo, Max, Charlie, Daisy (renamed throughout code, bible and scripts).
The supporting friend formerly called Leo is unnamed until the owner names him. `docs/master-instructions.md` is the
owner's original brief, kept verbatim, so it still uses the earlier names (Kiran, Anika, Riya, Kabir, Avi, Momo, Pepper).
The three pilot scripts (PV-001 to PV-003) are drafts, not selected for production; the series introduction comes first.

### Extra hard rules enforced by code
- Never run `python -m poppyville approve ...` unless the owner has just approved that exact episode in this chat.
- The same applies to `approve-puppet`: only after the owner approves that exact character design in this chat.
- Never claim a video exists unless a playable file exists and `ffprobe` reads it. An animatic is never the episode.
- Budget is $0 beyond Claude Pro: free, local tools only (`docs/free-production-pipeline.md`). Third-party code must be
  reviewed and pinned (`docs/third-party-tools.md`, `scripts/third-party.lock`).
- No calls to action ("comment", "subscribe") in kids' content; Made for Kids videos have comments off.
- Distinguish working, prototype and proposed in every report.

### Layout
- `bible/` series bible, character bible (JSON = machine source of truth), locations, style, story and safety rules
- `stories/` editorial rules, idea seeds, plan, episode history (story database / continuity index)
- `episodes/` `episode-NNN-*.json` = script source of truth; `.md` rendered; `storyboards/` generated
- `src/poppyville/` Python package (stdlib only; `anthropic` optional); `tests/` pytest suite
- `records/` logs and publishing controls (master pause ON); `review/` pending / approved / rejected packages
- `archive/`, `schemas/`, `publishing/`, `assets/` archive templates, episode schema, distribution and asset docs
- `docs/` brief, research, pipeline, setup guide, roadmap, status; `reports/` progress reports

### Commands (from repo root; install once with `python -m pip install -e ".[test]"`)
```
python -m poppyville validate --all [--novelty]
python -m poppyville render-script <script.json> --srt
python -m poppyville storyboard <script.json> --max-clip 8
python -m poppyville animatic <script.json>       # free timing-preview video, never the episode
python -m poppyville produce <script.json> [--tech-test]   # local production run (docs/production-engine.md)
python -m poppyville title-check --episode <script.json> --thumb "2-3 words"
python -m poppyville style-prompts --character sophie
python -m poppyville plan --n 7 --write
python -m poppyville status | check-publish <ID> | init-review <ID> | controls
python -m poppyville render-bible                 # regenerate bible/*.md from the JSON
python -m pytest -q
python scripts/doctor.py                          # check this computer's setup
```

### Skills and subagents (`.claude/`)
- Production: `/pv-session`, `/pv-plan-week`, `/pv-episode`, `/pv-animatic`, `/pv-review-package`, `/pv-style-test`.
- Engineering: `/poppy-plan`, `/poppy-review`, `/poppy-test`, with the `architecture-advisor`, `code-reviewer` and
  `test-engineer` subagents.

### Saving usage (Claude Pro limits)
- Start with `/pv-session`. Open single files, never whole folders; read only the bible entries a task uses.
- Generated files (`episodes/*.md`, storyboards) are outputs: regenerate them rather than reading them in full.
- If the owner asks for the same multi-step thing twice, propose a new skill in `.claude/skills/`.
