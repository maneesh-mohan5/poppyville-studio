# Poppyville Storytelling Rules

_Version 0.1.0. The structure and requirements come from the owner's brief. The validator enforces what can be checked by
a machine (`python -m poppyville validate`); a human still reviews humour, warmth and taste._

## 1. Every Short is a complete mini-story

Nothing requires watching a previous video. Familiar characters create comfort; each story must stand alone.

## 2. Structure

| Beat | Typical time (40 s story) | Purpose |
|---|---|---|
| **Hook** | 0-3.5 s | Something funny, surprising or visually engaging on frame one. **No logo intro, no slow introduction.** |
| **Situation** | to ~10 s | Who is here and what is the problem, activity or goal |
| **Incident** | ~10-30 s | The story builds through interaction, humour, discovery or learning |
| **Resolution** | ~30-45 s (not before 55% of runtime) | Solve the problem or reveal the outcome |
| **Payoff** | final seconds | Laughter, satisfaction, a simple takeaway or a memorable moment |

The structure can flex with the story and length (30-60 s). The five beats must all exist and appear in this order.

## 3. Required script content (18 items from the brief)

Episode number; title; content category; target age group; duration; story objective; characters appearing; location;
opening hook; scene-by-scene breakdown; dialogue; character actions; facial expressions; camera directions; sound effects;
background music instructions; ending; educational or emotional takeaway where appropriate.

The structured JSON adds: shot timings, `animation_prompt` per shot, jokes, main conflict, safety notes, educational
claims and an ending type, so a script is directly usable for production.

## 4. Dialogue rules

- Age-appropriate English; short, natural lines; **at most 9 words per line** for any character.
- **Per-character limits:** Oliver 9, Emma 9, Sophie 8, Leo 6, **Max 3** (his words are simple: "Me too!", "Apple!",
  "Yay!", "Bubbles!"), **Charlie and Daisy 0** (animals use sounds only).
- **Speed:** a line must fit its shot at a comfortable speed. Warning above 2.6 words/second, error above 3.2.
- **Speech style:** Oliver warm and calm, Emma encouraging, Sophie confident and a bit "teacher-like", Leo short and
  excited, with repeated words ("Bananas! Bananas!").
- Children say "Dad" and "Mum" (proposed; owner to confirm). Parents use first names with each other.
- No insults, name-calling, swearing, "shut up", or mean teasing. The validator rejects a banned-word list.

## 5. Humour

- Gentle, physical, situational: mix-ups, accidents, over-enthusiasm, a cat who knows more than she lets on.
- Nobody is the butt of the joke in a hurtful way; mistakes lead to laughter and fixing, not shame.
- No "bad boy/bad girl" labels. Naughty is **silly**, not wicked.

## 6. Learning, when it fits

- Entertainment first; learning is naturally part of the action (counting apples, watering seedlings).
- Never force a lesson into every story. Many stories have only an emotional takeaway or none.
- **No misleading educational claims.** Every educational script lists its claims in `educational_claims`, and a human
  fact-checks them before production.
- Keep concepts age-appropriate (ages 2-8): counting 1-10, colours, shapes, hand washing, what plants need, kindness.

## 7. Safe behaviour on screen

Stories never show children doing anything unsafe that a child could copy. Anything touching hazards (stove, knives, roads,
water, tools, medicine, electricity, bath) must be done by an adult or shown safely, and the script must carry a
`safety_notes` entry. The validator forces this; a human reviews it. Full rules: `bible/child-safety-rules.md`.

## 8. Variety: the anti-repetition system

Before a story is accepted, the system compares it with the episode history and applies **cool-downs**:

A new episode is flagged when a value **already appears at least N times in the previous W episodes**:

| Element | Flagged when already used | Result |
|---|---|---|
| Location | 2 or more times in the previous 5 episodes | Warning |
| Ending type | 1 or more times in the previous 3 episodes | Warning |
| Lead character | 2 or more times in the previous 4 episodes | Warning |
| Character combination | 1 or more times in the previous 8 episodes | Warning |
| Educational topic | 1 or more times in the previous 20 episodes | **Error** |
| Joke / main conflict | Wording too similar to any earlier episode (Jaccard similarity 0.6 for jokes, 0.5 for conflicts) | **Error** |

The thresholds live in `stories/editorial-rules.json` and can be tuned by the owner.

Why it matters beyond taste: YouTube treats repetitive, template-like content as a monetisation risk. Real variety in
stories is also the best protection (see the research report).

## 9. Endings

Use a mix of ending types: shared laughter at the table, a quiet echo, a funny reveal, a cat keeping a secret, a warm hug,
a small celebration. The tracker records each episode's `ending_type` so endings rotate.

## 10. Workflow for one story

1. The planner proposes a slot (category, location, lead, topic, seed idea).
2. An idea is checked against history (novelty).
3. The script is written (by Claude, via `script_writer`, or by hand) as structured JSON.
4. `validate` checks timing, structure, dialogue, words, safety notes, claims.
5. A repair loop fixes validator errors (up to two attempts) if the script came from an LLM.
6. Human check of humour, warmth and safety; owner reviews the readable script.
7. `register` stores it in the story database; `storyboard` produces shot prompts and clip plans.
