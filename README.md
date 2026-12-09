# Poppyville

An original animated channel of **true stories, science, facts, quizzes and picture puzzles** for a general
audience. Flat 2D cut-out characters act inside simple lit 3D sets; one narrator voice tells every story.

> Changed on 9 Dec 2026 by owner decision. The earlier children's family sitcom (ages 2–8) is archived in
> `archive/kids-format/` and is no longer produced.

## What a video is
- 45–90 s vertical Short (long 16:9 versions are planned), one complete story, no "part 2".
- Hook in the first 3 seconds → setup → stakes → escalation → payoff → optional button.
- Structures: underdog vindicated, problem and clever fix, myth busted, unlikely origin, how it works, race
  against time, quiz, find-it picture puzzle.
- Every number and claim comes from at least two named sources; titles are curious but honest.

## Repository map
- `bible/` roles (narrator, lead, rival, expert, sidekick, crowd), design language, set kits
- `stories/` editorial rules, topic bank, story history
- `episodes/` scripts (`.json` is the source of truth; `.md` is the readable version)
- `src/poppyville/` validator, originality check, local production engine, publishing gate (no uploads)
- `docs/` [format and strategy](docs/new-format.md), [production engine](docs/production-engine.md),
  [free pipeline](docs/free-production-pipeline.md), [setup](docs/setup-claude-code.md), [tools](docs/third-party-tools.md)

## Quick start
```
python -m pip install -e ".[test]"
python -m poppyville topics --n 10
python -m poppyville validate --all --novelty
python -m pytest -q
```
Windows one-command setup: `powershell -ExecutionPolicy Bypass -File scripts\setup-windows.ps1`

Nothing in this repository spends money, uploads or publishes. See `CLAUDE.md` for the rules.
