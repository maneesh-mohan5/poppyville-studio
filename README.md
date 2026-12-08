# Poppyville

**Every Day Has a Little Story!**

An original, platform-independent 3D-cartoon series for children aged 2–8, set in a warm everyday neighbourhood blending Indian and international family life.

## First production deliverable

The first animation is the **Poppyville series introduction**: a welcoming introduction to the neighbourhood, Oliver, Emma, Sophie, Leo, Max, Charlie and Daisy. We are not selecting a standalone episode yet.

See [Series Introduction](docs/series-introduction.md).

## Creative canon

- Grounded family life, comedy, early learning, pets, school, chores, cooking, gardening and community.
- Polished, colourful 3D animation with expressive movement and consistent character designs.
- Balanced family roles; no fantasy setting, unsafe imitation or copied characters, stories or music.
- Create a high-quality master and adapt exports for different platforms.
- **Sitcom format:** every video is a complete standalone story with the recurring characters, watchable in any order. No episode numbers, multi-part arcs or cliffhangers are shown to viewers.
- Production happens only when the owner requests it.

## Main characters

| Name | Role | Age |
|---|---|---:|
| Oliver | Father, product designer | 36 |
| Emma | Mother, creative professional | 34 |
| Sophie | Daughter | 6 |
| Leo | Son | 4 |
| Max | Youngest son | 2 |
| Charlie | Family dog | — |
| Daisy | Family cat | — |

The proposed supporting character formerly called Leo is unnamed pending owner approval (placeholder `NEIGHBOUR_TBD` in the source files).

## Start here

| If you want to... | Read |
|---|---|
| See where we are | [Project Status](docs/PROJECT_STATUS.md), `reports/progress-report-001.md` |
| Read the existing story drafts | `episodes/episode-001-breakfast-mixup.md`, `-002-muddy-garden.md`, `-003-five-apples.md` |
| Understand the show | `bible/series-bible.md`, `bible/character-bible.md`, `bible/neighbourhood.md` |
| Review look, story and safety rules | `bible/visual-style-guide.md`, `bible/storytelling-rules.md`, `bible/child-safety-rules.md` |
| See animation options and costs | `docs/research/animation-services-2026-12.md` |
| Review the quality test plan | `docs/animation-test-plan.md` |
| Read the original brief | `docs/master-instructions.md` |

## Repository map

- `bible/` — series, character, neighbourhood, visual and safety canon
- `episodes/` — existing story drafts (script JSON is the source of truth) and storyboards; none is selected for production
- `stories/` — idea seeds, editorial rules and history
- `src/poppyville/` — Python package and CLI (`python -m poppyville`)
- `tests/` — automated tests
- `config/` — dated pricing table with sources
- `assets/` — character and media references (large media stays out of Git)
- `docs/` — production brief, research, test plans, roadmap
- `records/` and `review/` — tracking, approvals and review states
- `archive/`, `schemas/`, `publishing/` — YouTube archive layout, episode schema, publishing boundary

## Commands

Developed and tested on Python 3.13 (standard library only; the `anthropic` package is optional, for LLM script writing).

```
python -m poppyville validate --all        # check scripts against the story rules
python -m poppyville plan --n 21 --write   # plan the next 21 slots against the content mix
python -m poppyville storyboard episodes/episode-003-five-apples.json
python -m poppyville estimate-cost episodes/episode-003-five-apples.json
python -m poppyville status                # episode tracker
python -m poppyville check-publish PV-003  # why a video can or cannot be queued
python -m pytest                           # test suite
```

### Free video tools (need [ffmpeg](https://ffmpeg.org), which is free)

```
python -m poppyville animatic episodes/episode-003-five-apples.json      # preview video: one timed card per shot, with captions
python -m poppyville init-assembly episodes/episode-003-five-apples.json # list the clips/voice files a script needs (media/<ID>/...)
python -m poppyville assemble episodes/assembly/episode-003-five-apples-assembly.json   # finished 9:16 video
python -m poppyville assemble <manifest> --allow-placeholders           # DRAFT: missing clips become animatic cards
python -m poppyville video-qc renders/PV-003/episode-003-five-apples-final.mp4 --script episodes/episode-003-five-apples.json
```

Assembly fits each clip to 1080x1920 at 24 fps (no stretching), trims or holds it to its storyboard slot, places voice
lines and sound effects, lowers music under dialogue, normalises loudness to -14 LUFS (true peak -1.5 dBTP), attaches
captions and saves a thumbnail. Video QC checks size, frame rate, duration, audio, loudness, clipping, black frames,
captions and drafts; it does **not** replace the human visual rubric or child-safety audit, and approves nothing.
Rendered files go to `renders/` and source media to `media/`; both stay out of Git. Generating the clips, voices and
music still needs a paid service and the owner's approval (see `docs/animation-test-plan.md`).

## Current state

- Story, validation, planning, storyboard, tracking, cost-estimation and publishing-gate tools work and are tested.
- No finished animation has been rendered; no paid services used and no videos uploaded.
- Animation, voice, music, assembly and YouTube upload are not built yet and need owner decisions.

## Owner controls

- No autonomous production. The one exception is a daily scheduled run that drafts one standalone story script and submits it as a pull request for owner review (see `CLAUDE.md`); it never merges, produces media, spends money or publishes.
- No paid APIs, credits, subscriptions or spending without explicit approval.
- No upload or distribution without approval of the exact final asset. Rejected, failed and draft videos are never uploaded.
- Master publishing pause is **on** by default. There is no upload code yet.
- Keep credentials out of Git; no large media in Git.
- Treat child-directed content as Made for Kids where applicable and verify platform settings.

See [Project Status](docs/PROJECT_STATUS.md) and [Implementation Roadmap](docs/implementation-roadmap.md).
