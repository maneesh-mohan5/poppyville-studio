---
name: pv-episode
description: Write one new standalone Poppyville story script end to end (plan slot or seed idea -> JSON script -> validate -> storyboard -> animatic) without spending anything. Use for "write episode N", "script the next one", "turn IDEA-0xx into an episode".
---

# pv-episode

Nothing here generates paid video or uploads anything.

## Steps

1. Pick the brief: a slot from `stories/weekly-content-plan.json` or a seed from `stories/story-ideas.json`.
   Next number = highest in `stories/episode-history.json` + 1.
2. Read only what this episode needs: the cast entries it uses in `bible/character-bible.json`, its location in
   `bible/locations.json`, and `bible/storytelling-rules.md`. Read one pilot JSON as the format example
   (`episodes/episode-003-five-apples.json`).
3. Pick the matching format from `formats.md` in this folder.
4. Write `episodes/episode-NNN-<slug>.json` in exactly the pilot's structure.
5. `python -m poppyville validate episodes/episode-NNN-<slug>.json --novelty` and fix every ERROR. For each
   W_SAFETY_REVIEW, read the named shot and make sure an adult handles the hazard; say what you checked.
6. `python -m poppyville render-script <file> --srt`, then `storyboard <file>`, then `animatic <file>`.
7. `python -m poppyville title-check --episode <file> --thumb "<2-3 words>"` and fix errors.
8. Show the owner: title, 3-line summary, the rendered `.md` path, the animatic path. Ask for approval or changes.
9. Only after the owner approves the script: `python -m poppyville register <file>`, then commit.

## Hard rules

- The seven characters, their names, ages and personalities never change. No magic or fantasy.
- Max: three words at most. Charlie and Daisy never speak.
- Educational facts go in `educational_claims` and must be true.
- Never write "subscribe", "comment" or any call to action into a kids episode.
- Sitcom format: one complete standalone story; no "last time", cliffhangers, parts or episode numbers shown to viewers.
