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

The proposed supporting character formerly called Leo is unnamed pending owner approval.

## Repository map

- `bible/` — series, character, neighbourhood, visual and safety canon
- `episodes/` — existing story drafts and storyboards; none is selected for production
- `stories/` — idea seeds, editorial rules and history
- `src/poppyville/` — Python package and CLI
- `tests/` — automated tests
- `.claude/` — Claude Code skills (`/pv-*` production, `/poppy-*` engineering), subagents and permissions
- `scripts/` — pinned third-party installer
- `archive/`, `schemas/`, `publishing/` — archive templates, episode schema, distribution rules
- `assets/` — character and media references
- `docs/` — production brief, research and test plans
- `records/` and `review/` — tracking, approvals and review states

## Current state (8 Dec 2026)

- Full source tree imported and merged with the governance history; cast renamed to the locked canon everywhere.
- Test suite: **140 passed** (`python -m pytest -q`); CI runs it on every push.
- Working: story validator, planner, storyboard and caption builders, episode tracker, publishing approval gate,
  cost estimator, free animatic (timing-preview) renderer, kid-safe title check, style-prompt sheets.
- Not built yet: character art, voices, real animation, final assembly, any upload code.
- No finished animation has been rendered; no paid services used and no videos uploaded.

## Start here

Install once, inside the folder: `python -m pip install -e ".[test]"`, then check your computer with
`python scripts/doctor.py`.


| If you want to... | Read or run |
|---|---|
| Set it up in Claude Code (free) | `docs/setup-claude-code.md` |
| Know where things stand | `docs/PROJECT_STATUS.md`, `reports/progress-report-002.md` |
| See the free production route | `docs/free-production-pipeline.md` |
| What we took from your reference videos | `docs/research/reference-videos-2026-12.md` |
| Read the draft pilot scripts | `episodes/episode-00*.md` |
| Preview a script's timing | `python -m poppyville animatic episodes/episode-003-five-apples.json` |

In Claude Code, type `/pv-session` to begin.


## Additional content mode (under development)

Poppyville Studio now has a proposed additive **general-audience animated stories and explainers** mode alongside the original kids/family concept. The repository name remains unchanged.

New formats under consideration:
- verified true stories and history;
- science, engineering, technology and how-things-work explainers;
- curiosity-led facts;
- puzzles, quiz questions and answer reveals;
- practical explainers.

The former kids/family files and canon are preserved. Do not mix audience modes in the same publishing workflow; every final video needs an explicit audience classification and owner review. Factual videos require source-backed claims.

See:
- [General-audience mode specification](docs/general-audience-mode-spec.md)
- [Open-source tooling review](docs/research/open-source-video-tooling-review.md)

This is a staged migration proposal, not a claim that the new video engine is already built or tested. The repository name and YouTube channel identity have not been changed.

## Owner controls

- No autonomous production. The one exception is a daily scheduled run that drafts one standalone story script and submits it as a pull request for owner review (see `CLAUDE.md`); it never merges, produces media, spends money or publishes.
- No paid APIs, credits, subscriptions or spending without explicit approval.
- No upload or distribution without approval of the exact final asset.
- Keep credentials out of Git.
- Treat child-directed content as Made for Kids where applicable and verify platform settings.

See [Project Status](docs/PROJECT_STATUS.md) and [Implementation Roadmap](docs/implementation-roadmap.md).
