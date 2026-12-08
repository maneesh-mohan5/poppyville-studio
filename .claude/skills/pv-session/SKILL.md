---
name: pv-session
description: Start a Poppyville work session cheaply. Use at the start of any Poppyville session, or when the owner says "where are we", "status" or "continue".
---

# pv-session

Claude Pro has usage limits, so start lean ("send the page, not the book").

1. Read `CLAUDE.md` (already loaded) and only the **newest** file in `reports/`.
2. Run `python -m poppyville status` and `python -m pytest -q` (one line of output is enough).
3. Reply in at most 6 lines: what exists, what is waiting for the owner, the one next step.

Do **not** open the bible, research or brief unless the task needs them. Open single files, not folders.
If the owner has asked for the same multi-step thing twice, propose turning it into a skill in `.claude/skills/`.
