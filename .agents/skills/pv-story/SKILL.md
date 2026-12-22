---
name: pv-story
description: Write one new standalone Poppyville video script (true story, science, myth, quiz or find-it puzzle) with sources, then validate it and render the timing preview, spending nothing. Use for "write the next video", "script T-0xx", "make a quiz about ...".
---

# One sourced script, end to end

1. **Pick the topic.** Use the owner's topic, or the first suitable line of `python -m poppyville topics`.
2. **Research before writing.** Find at least two sources from two publishers (museum, official body, journal,
   reputable reference). Write `sources` and `fact_claims` first. Drop anything the sources do not support or
   that they disagree on.
3. **Write the script JSON** in `episodes/episode-NNN-<slug>.json`, copying the field layout of the newest script
   in `episodes/` (never anything in `archive/`). Rules:
   - hook by 3 s, then setup, stakes, escalation, payoff, optional button; 45–90 s; shots 1.5–8 s;
   - narration 2.4–3.0 words per second; every number said or shown is in a fact claim;
   - `story_cast` for every on-screen role; living people are never the doubter;
   - quizzes: question in the hook, choices in setup, countdown in stakes, wrong answers ruled out in
     escalation, answer and the reason in payoff; find-it puzzles: same, with the picture as the setup;
   - a fresh structure, set and hook (check cool-downs with `--novelty`).
4. **Check:** `python -m poppyville validate <file> --novelty`, then
   `python -m poppyville title-check --episode <file> --thumb "<2-4 words>"`. Fix every error.
5. **Render:** `python -m poppyville render-script <file> --srt` and `python -m poppyville animatic <file>`.
6. **Hand over:** a short summary, the fact claims with their sources, validator and title results, and the
   animatic path. The owner approves; never run `approve`, never start production, never upload.
