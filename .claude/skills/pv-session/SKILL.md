---
name: pv-session
description: Start a Poppyville work session cheaply. Use at the start of any session, or when the owner says "where are we", "status" or "continue".
---

# Poppyville session start

1. Read `CLAUDE.md` only if it is not already in context.
2. Run, and read only the summaries:
   - `python -m poppyville status`
   - `python -m poppyville validate --all --novelty`
   - `python -m poppyville topics --n 5`
   - `git status -sb` and `git log --oneline -5`
3. Reply in five lines or fewer: what exists, what is blocked (art, voices, sound, owner decisions), and the one
   next step. Do not start new work until the owner picks it.
