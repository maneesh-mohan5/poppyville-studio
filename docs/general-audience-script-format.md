# General-audience script format (plain-English guide)

The studio now has two **content modes** (set in `config/content-modes.json`):

| Mode | What it is | Where scripts live | Checked by |
|---|---|---|---|
| `kids_family` | The original Poppyville children's show. Unchanged. | `episodes/` | `python -m poppyville validate` |
| `general_explainer` | Explainers, true stories, science facts, quizzes, everyday explainers for a general audience | `explainers/<video-id>/` | `python -m poppyville validate-explainer` |

A script with no `content_mode` field is treated as the children's show, so old scripts behave exactly as before.

## One video = one folder

```
explainers/GX-0001/
  script.json     the timed script: what is said, what we see, sound effects, camera moves
  research.json   the sources for every fact in the script
```

## The script, beat by beat

A video is cut into **beats** (short moments of a few seconds). Each beat says:

- `role` - its job in the story, e.g. `hook`, `mechanism`, `answer`
- `start` / `end` - seconds; beats follow each other with no gaps
- `narration` - the words the narrator says
- `visual` - what the viewer sees
- `camera` - optional camera move, e.g. `push_in`, `pan_left`
- `on_screen_text` - optional short caption-style text (8 words or fewer)
- `sfx` - optional sound effects
- `claims` - which facts from `research.json` this beat relies on
- `dramatized` + `labelled_illustrative` - a re-enactment must be labelled as illustrative on screen
- `tone` - optional: change the narrator's mood for just this beat (for example an `excited` hook)

## The narrator's voice

The owner chose **Voice A** (Kokoro `af_heart`, warm female, US) as the main narrator. The delivery changes to
suit each video:

- The **mood** sets the pace. Each format has a usual mood (a quiz is `excited`, a true story is `serious`,
  money tips are `calm`). A script can set its own with `"narrator": {"mood": "..."}`.
- A single beat can change tone with `"tone": "..."`.
- If a video really needs a different voice, the script can say `"narrator": {"voice": "bm_george"}`. Only the
  approved voices are allowed: A `af_heart`, B `am_michael`, C `bm_george`.

Moods: `curious`, `excited`, `playful`, `calm`, `serious`, `suspense`. They are listed with their pace in
`config/content-modes.json`. The checker rejects an unknown voice or mood.

## Formats and the beats each one needs (in this order)

| Format | Required beats |
|---|---|
| `how_it_works` | hook -> object -> mechanism -> proof -> takeaway |
| `true_story` | hook -> context -> turning_point -> consequence -> close |
| `science_fact` | hook -> context -> explanation -> evidence -> payoff |
| `quiz` | question -> countdown -> answer -> explanation (plus a `quiz` block with question, answer, thinking time) |
| `practical` | hook -> problem -> explanation -> example -> takeaway |

Extra beats (`recap`, `transition`, `extra`, `rules`, `call_to_think`) may sit in between.

## What the checker enforces

- `audience: general` and `made_for_kids_review: required` (you decide this before any upload).
- Shorts are 9:16 and 25-60 seconds; long videos are 16:9 and 5-10 minutes.
- Narration is not too fast to follow (about 3 words a second at most).
- Every beat shows something; text on screen stays short.
- Every fact used is in `research.json` with a source web address, publisher and the date it was read.
  Uncertain or disputed facts are flagged so the narration says so.
- The children's-show characters are not used unless you decide otherwise.
- A script can never mark itself approved or published.

Passing the checker does not approve anything: you still review the script, the preview and the final video.
