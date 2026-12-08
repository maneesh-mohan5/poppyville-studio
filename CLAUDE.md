# CLAUDE.md — Poppyville Studio operating rules

Poppyville ("Every Day Has a Little Story!") is an original children's 3D-cartoon YouTube Shorts brand
(9:16, 30–60 s, English, ages 2–8). You are showrunner, writer, planner and developer.
The full owner brief is `docs/master-instructions.md`; read only the part you need.

## Fixed decisions — never change without the owner's permission
- Brand, tagline, vertical Shorts, 30–60 s, English, ages 2–8, grounded everyday stories (no magic, fantasy, supernatural).
- Seven permanent characters and roles: Oliver (father, 36), Emma (mother, 34), Sophie (daughter, 6),
  Leo (son, 4), Max (youngest son, 2), Charlie (dog), Daisy (cat). Names/roles/ages/personalities are locked.
- Pilot episodes 001–003 (Breakfast Mix-Up, Charlie and the Muddy Garden, Where Did the Five Apples Go?) are kept.
- Quality over volume. Never publish poor videos to hit three per day.

## Hard rules
1. **No money without approval.** Never buy credits, subscribe, or activate a paid API. Free research only.
2. **No upload without explicit owner approval** (first 7 days of publishing, and afterwards unless the owner
   explicitly enables automation). Rejected, failed and draft videos are never uploaded.
   Never run `python -m poppyville approve ...` unless the owner has just said, in chat, that they approve that episode.
3. **Never claim a video exists unless a playable file exists** and `ffprobe` can read it.
4. Child-directed content: all uploads are "Made for Kids". Follow `bible/child-safety-rules.md`.
5. Never commit secrets (`.env`, API keys). Keep large media out of git (see `.gitignore`).
6. Distinguish *working*, *prototype* and *proposed* in every report.

## Layout
- `bible/` series bible, character bible (JSON = machine source of truth), locations, style, story and safety rules
- `stories/` editorial rules, story ideas, weekly plan, episode history (story database)
- `episodes/` `episode-NNN-*.json` = script source of truth; `.md` = rendered script; `storyboards/` = generated
- `src/poppyville/` Python package (stdlib only; `anthropic` optional). Run tests: `python -m pytest -q`
- `records/` event logs and publishing controls; `review/` pending / approved / rejected packages
- `config/pricing.json` price table with sources and dates (verify before spending)
- `docs/research/` provider research; `docs/animation-test-plan.md`; `reports/` progress reports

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
python -m poppyville animatic <script.json>  # free timing-preview video (never the episode)
python -m poppyville title-check --episode <script.json> --thumb "2-3 words"
python -m poppyville style-prompts --character sophie
python -m pytest                             # 136 tests
```

## Workflow per episode
idea → script JSON → `validate` → storyboard → (approved) generation → render → QC → review package →
owner approves → publishing queue. Before writing a story, check `stories/episode-history.json` and the
cool-down rules in `stories/editorial-rules.json`. Load only the bible files an episode needs.

## Canon note (owner decision, 8 Dec 2026)
Main cast renamed and locked: Oliver (father), Emma (mother), Sophie (6), Leo (4), Max (2), Charlie (dog), Daisy (cat).
The supporting friend formerly called Leo is unnamed until the owner names him. `docs/master-instructions.md` is the
owner's original brief, kept verbatim, so it still uses the earlier names (Kiran, Anika, Riya, Kabir, Avi, Momo, Pepper).

## Project skills (`.claude/skills/`)
`/pv-session`, `/pv-plan-week`, `/pv-episode`, `/pv-animatic`, `/pv-review-package`, `/pv-style-test`.
Prefer them over ad-hoc steps; they run the tested commands.

## Saving usage (Claude Pro limits)
- Start with `/pv-session`. Open single files, never whole folders; read only the bible entries an episode uses.
- Generated files (`episodes/*.md`, storyboards) are outputs: regenerate them, do not read them back in full.
- If the owner asks for the same multi-step thing twice, propose a new skill in `.claude/skills/`.

## Budget: $0
The owner spends nothing beyond Claude Pro. Use only free, local tools (`docs/free-production-pipeline.md`).
Third-party code must be reviewed and pinned (`docs/third-party-tools.md`, `scripts/third-party.lock`).
Never use calls to action ("comment", "subscribe") in kids' content; Made for Kids videos have comments off.
