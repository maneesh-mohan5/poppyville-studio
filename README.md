# Poppyville Studio

Production system for **Poppyville**, an original children's 3D-cartoon brand for YouTube Shorts
(*"Every Day Has a Little Story!"*: vertical 9:16, 30-60 s, English, ages 2-8).

**Current state (8 Dec 2026):** the story, validation, planning, storyboard, tracking, cost-estimation and publishing-gate
tools work and are tested, and free timing-preview videos (animatics) can be rendered. **No episode video has been generated and nothing has been spent or uploaded.** Animation,
voice, music, assembly and YouTube upload are not built yet and need owner decisions. See
[`reports/progress-report-001.md`](reports/progress-report-001.md).

## Start here

| If you want to... | Read |
|---|---|
| See where we are and what needs your decision | `reports/progress-report-001.md` |
| Read the three pilot scripts | `episodes/episode-001-breakfast-mixup.md`, `-002-muddy-garden.md`, `-003-five-apples.md` |
| Understand the show | `bible/series-bible.md`, `bible/character-bible.md`, `bible/neighbourhood.md` |
| Review look, story and safety rules | `bible/visual-style-guide.md`, `bible/storytelling-rules.md`, `bible/child-safety-rules.md` |
| See animation options and costs | `docs/research/animation-services-2026-12.md` |
| Approve the quality test | `docs/animation-test-plan.md` |
| Set it up in Claude Code (free) | `docs/setup-claude-code.md` |
| See the free production route | `docs/free-production-pipeline.md` |
| What we took from your reference videos | `docs/research/reference-videos-2026-12.md` |
| Read the original brief | `docs/master-instructions.md` |

## Commands

```
python -m poppyville validate --all        # check scripts against the story rules
python -m poppyville plan --n 21 --write   # plan the next 21 slots against the content mix
python -m poppyville storyboard episodes/episode-003-five-apples.json
python -m poppyville estimate-cost episodes/episode-003-five-apples.json
python -m poppyville status                # episode tracker
python -m poppyville check-publish PV-003  # why a video can or cannot be queued
python -m poppyville animatic episodes/episode-003-five-apples.json   # free timing preview
python -m poppyville title-check --episode episodes/episode-003-five-apples.json
python -m pytest                           # 136 tests
```

Developed and tested on Python 3.13 (standard library only; should work on 3.10+ but that is untested) (the `anthropic` package is optional, for LLM script writing).

## Safety rules (always on)

- No spending, subscriptions or paid APIs without the owner's permission.
- No video is uploaded without the owner's explicit approval; rejected, failed and draft videos are never uploaded.
- Master publishing pause is **on** by default. There is no upload code yet.
- Everything is treated as Made for Kids.
- No secrets in the repository (`.env` is git-ignored); no large media in git.

## Layout

```
bible/      series, character (JSON + MD), neighbourhood, visual, story and safety guides
episodes/   script JSON (source of truth), rendered MD/SRT, storyboards/
stories/    story database, editorial rules, idea seeds, weekly plan
src/poppyville/   the Python package (CLI: python -m poppyville)
.claude/    Claude Code project skills (/pv-*) and permission settings
.github/    CI checks, issue and pull-request templates
scripts/    pinned third-party installer
tests/      pytest suite
config/     pricing table (dated, with sources)
records/    episode log, production log, publishing log, publishing controls
review/     owner-review packages (pending, approved, rejected)
docs/       brief, research, test plan
reports/    progress reports
assets/     reference sheets, audio, video (media stays out of git)
```
