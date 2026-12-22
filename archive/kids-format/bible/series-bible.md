# Poppyville Series Bible

_Version 0.1.0. Written by the studio (Claude) from the owner's Master Project Instructions. Anything marked
**PROPOSED** is a recommendation awaiting the owner's approval; everything else is owner-defined._

## 1. In one paragraph

**Poppyville** is an original children's 3D-cartoon brand for YouTube Shorts: vertical 9:16, 30-60 seconds, English,
for ages 2-8 (parents are the secondary audience). Each Short is a complete, self-contained mini-story about a warm,
funny, curious family in a friendly neighbourhood. Tagline: **"Every Day Has a Little Story!"**

## 2. Brand identity (owner-defined)

| | |
|---|---|
| Name | Poppyville |
| Tagline | Every Day Has a Little Story! |
| Platform | YouTube (Shorts first); Instagram and others possible later |
| Format | Vertical 9:16, about 30-60 s, English |
| Audience | Children 2-8; parents and families second |
| Personality | Cheerful, warm, colourful, friendly, funny, curious, educational without being preachy, family-oriented, emotionally positive |
| Quality bar | Should feel like a professionally produced animation brand, **not** a collection of random AI clips |
| Visual reference | Magic Mini Kids TV, for polish and presentation only. No characters, stories, scripts, music, designs or branding are copied. |

## 3. Pillars

1. **Entertainment first, learning woven in.** Never force a lesson into every story.
2. **Every Short stands alone.** Familiar faces and places create comfort; nobody needs to have seen anything else.
3. **Grounded in everyday life.** No magic, fantasy, villains or supernatural events. The comedy comes from real family
   moments: breakfast, gardens, apples, muddy dogs.
4. **Kind humour.** Mischief and mix-ups, never meanness. Nobody is humiliated for laughs.
5. **Safe by default.** Every script is built so a child could imitate any behaviour in it without harm.
6. **Quality over volume.** If quality or capacity slips, publish fewer videos.

## 4. The cast at a glance

Full detail lives in `bible/character-bible.md` (generated from `bible/character-bible.json`).

| Character | Role | Comic engine | Signature colour |
|---|---|---|---|
| **Oliver** (36) | Father, product designer | Calm fixer; a beat of patience before chaos, then a warm chuckle | Teal |
| **Emma** (34) | Mother, creative professional | Quick, organised, spots mischief with a playful head tilt | Poppy-coral |
| **Sophie** (6) | Daughter | Confident explainer, little "teacher", sometimes competitive | Lavender |
| **Leo** (4) | Son | Bouncy, impatient, accidental troublemaker | Sky-blue |
| **Max** (2) | Youngest son | Imitates his siblings, one to three words, steals scenes with a giggle | Sunshine-yellow |
| **Charlie** | Dog | Food-loving, sniff-first-think-later, loyal | Golden-tan, red collar |
| **Daisy** | Cat | Quiet observer who is secretly behind the mischief | Black, white socks |

Animals never speak. Max never says more than three words at a time.

## 5. Story engine

A Poppyville story is a small, relatable **problem** that the family solves in a funny, warm way:

> Hook (0-3.5 s) -> Situation -> Main incident -> Resolution -> Emotional payoff

Recurring comedy "shapes" the writers may use, always varied so no two feel alike:

- **The mix-up** (wrong item, wrong idea, one small child joins in: PV-001)
- **The mess and the fix** (something goes wrong, the family tidies it up together: PV-002)
- **The mystery** (something is missing; a quiet animal knows: PV-003)
- **The discovery** (a trip somewhere, a new thing learned)
- **The feeling** (frustration, patience, saying sorry, a small fear)
- **The celebration** (a birthday or festival that goes slightly off-plan)

## 6. Content mix (owner-defined, applied by the planner)

| Category | Share |
|---|---|
| Family comedy and everyday stories | 25% |
| Learning and educational stories | 15% |
| Pets and animals | 15% |
| Nursery rhymes and original songs | 10% |
| Friends and neighbours | 10% |
| Emotions and relationships | 10% |
| Outings and discoveries | 10% |
| Festivals and special occasions | 5% |

`python -m poppyville plan` balances new episodes against this table and the cool-down rules in
`stories/editorial-rules.json`.

## 7. Pilot episodes (kept as the owner specified)

| ID | Title | Category | Length | Idea |
|---|---|---|---|---|
| PV-001 | The Breakfast Mix-Up | Family comedy | ~40 s | Sophie wants pancakes, Leo wants bananas, Max secretly mixes bananas into Dad's cereal, and Dad loves it |
| PV-002 | Charlie and the Muddy Garden | Educational (plants need soil, water, sunlight) | ~42 s | Leo over-waters the tomato seedlings, Charlie gets muddy, the family rescues the plants and gives Charlie a bubbly bath |
| PV-003 | Where Did the Five Apples Go? | Educational (counting to 5) | ~44 s | Leo counts four apples; Max finds the fifth; Daisy knows where it went and keeps her secret |

Scripts: `episodes/episode-00X-*.md` (readable) and `.json` (source of truth).

## 8. Audio identity (PROPOSED)

- **Music:** original, bright, acoustic-and-mallet family sound; each story has a short theme cue plus mood cues.
  Only original or properly licensed music is used (see `bible/child-safety-rules.md`).
- **Voices:** warm, clear, neutral Indian-English accents that children can follow. Voice source is an **owner decision**
  (see the progress report). No cloning of real voices without written consent; no real children's voices.
- **Animals:** foley sounds only.

## 9. Brand devices (PROPOSED, owner to approve)

- **No logo intro.** The story starts on frame one.
- **End beat:** the last 1-1.5 s holds on the payoff, then a small poppy-flower mark with the tagline
  "Every Day Has a Little Story!" fades in as a quiet sign-off. Never a "subscribe" demand.
- **Titles:** short, concrete, curiosity-led, e.g. "Where Did the Five Apples Go?"

## 10. What the system will never do

- Use magic, fantasy, villains or scary moments.
- Copy another channel's characters, stories, scripts, music or branding.
- Upload any video without explicit owner approval (strict for the first 7 days of publishing, and automation only after
  the owner's explicit authorisation).
- Publish rejected, failed or draft videos.
- Spend money or activate paid services without the owner's permission.
- Claim a video exists unless a real, playable file exists.

## 11. Ownership of decisions

| Owner-defined (locked) | Studio-proposed (needs approval) |
|---|---|
| Brand, tagline, format, audience | Visual design of every character and location |
| Seven permanent characters, names, ages, roles, personalities | Voices and music direction |
| Content categories and shares | Supporting cast names and roles |
| Three pilot concepts | End-beat and tagline treatment |
| Safety and approval rules | Dad/Mum forms of address |
