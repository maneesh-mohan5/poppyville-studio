# Poppyville Progress Report 001

_Date: 8 December 2026. Covers the owner's first assignment (Tasks 1-8)._

## 1. Summary

The **story side of Poppyville is built and tested**: series, character, neighbourhood, visual, storytelling and
child-safety guides; three production-ready pilot scripts; a validator, anti-repetition planner, storyboard and caption
generators, episode database and a publishing approval gate, all driven from one command line (118 passing tests).

**The animation side does not exist yet.** No video has been generated, nothing has been spent, nothing has been
uploaded, and no external service has been activated. The next real step needs your decisions (section 8), above all
approval of the character designs and of a small paid quality test (expected about $45, capped at $80).

**Two findings you should know now:**

1. **Character consistency is the project's biggest risk**, and it is worst in family group shots. PV-001 has shots with 5,
   5 and 7 characters, but today's video models accept only about 3 reference images per clip (Veo) or a handful of
   element references (Kling). The test is designed around this.
2. **Three videos a day is risky on both cost and YouTube policy.** At realistic retry rates, AI video alone is about
   $1,230-1,970 per month at 3/day, and YouTube's July 2026 clarification of its "generic or repetitive content" rules
   targets exactly the template-like, high-volume pattern. I recommend measuring quality and cost first and ramping up
   gradually.

## 2. Status key

- **WORKING**: implemented, run, and covered by automated tests.
- **PROTOTYPE**: written and run, but only against fakes or small samples; not proven in real use.
- **PROPOSED**: described in a document only; no code exists.

## 3. What exists, honestly classified

| Component | Status | Evidence / limits |
|---|---|---|
| Series, character, neighbourhood, visual, storytelling, child-safety guides | WORKING (documents) | Character visual designs are **proposals awaiting your approval** |
| 3 pilot scripts (PV-001, 002, 003) as JSON, Markdown, SRT captions | WORKING | All pass the validator with 0 errors, 1 safety-review warning each (reviewed by me, see section 6) |
| Story validator | WORKING | Checks timing, structure, hook, dialogue limits and speed, banned and fantasy words, hazards, claims; 27 tests incl. failure cases |
| Anti-repetition checker (location, ending, lead, combination, topic, joke, conflict) | WORKING | Tested incl. error and warning paths |
| Weekly planner (content mix, cool-downs, idea seeds) | WORKING | 21-slot plan generated; allocation within 1 of target; cool-downs enforced |
| Storyboard builder (shot prompts, clip grouping, reference-limit analysis) | WORKING | Prompts are **untested against any video model** |
| Caption (SRT) and script renderers | WORKING | Captions never overlap and stay inside their shots |
| Episode tracker / database (14 statuses, approval record, video-file proof) | WORKING | Refuses video records without a real non-empty .mp4; cannot set "approved" except through the approval function |
| Publishing approval gate | WORKING | Master pause ON by default; drafts, rejected and failed videos blocked; all 10 review items required; 7-day automation lock. **There is no upload code.** |
| Cost estimator and dated price table | WORKING | Arithmetic tested; **prices are from provider pages and trackers read today and must be re-verified before spending**; the retry factor is an assumption |
| Command-line interface | WORKING | 12 commands, tested end to end in a throwaway copy of the repo |
| LLM script writer with repair loop; idea generator | **PROTOTYPE** | Logic tested with a fake LLM only; the live Anthropic client has never been called (needs a paid API key) |
| Review-package skeleton | PROTOTYPE | Creates script, captions and manifest; cannot be complete without a real video, thumbnail, QC and copyright files |
| Character reference sheets | PROPOSED | Do not exist; required before any generation |
| Video generation clients (Kling, Veo, others) | PROPOSED | `animation/` is a stub |
| Voices, music, sound effects | PROPOSED | `audio/` is a stub |
| Assembly, loudness, thumbnails, automated technical QC | PROPOSED | ffmpeg is available in the workspace; not yet scripted |
| 3D (Blender) pipeline, Track B | PROPOSED | Only researched |
| YouTube upload, scheduler, alerts, dashboard | PROPOSED | Intentionally not built; owner approval gate comes first |
| GitHub remote | NOT DONE | See section 5 |

## 4. Task-by-task

| Task | Result |
|---|---|
| 1. Understand the project | Done. Key constraints are encoded in `CLAUDE.md`, the validator and the gate |
| 2. Bibles and guides | Done: `bible/` (series, character JSON+MD, neighbourhood, visual style, storytelling, child safety) |
| 3. Three pilot scripts | Done: `episodes/` (timings, dialogue, actions, expressions, camera, scenes, animation prompts, audio) |
| 4. GitHub project | **Partly done.** Repository structure and 9 meaningful local commits exist; **no GitHub repository is connected**, so nothing was pushed (section 5) |
| 5. Research and recommendation | Done: `docs/research/animation-services-2026-12.md` (two tracks, costs, limits, voices, music, risks) |
| 6. Story-generation system | Done, with the LLM parts at prototype level (table above) |
| 7. Animation test plan | Done: `docs/animation-test-plan.md` (proposal, no spend) |
| 8. This report | Done |

## 5. GitHub

Both checks of your connected repositories came back empty, so I could not inspect or push to a repository, and I did
not touch any unrelated repo. The project is a complete local git repository with the commits intact, and a zip is
delivered with this report. **To finish Task 4:** create a **private** GitHub repository (for example `poppyville-studio`)
and connect it, or tell me its name; I will then push the history. Large media is already excluded by `.gitignore`, and no
secrets are in the repository (scanned).

## 6. Pilot scripts and my human safety review

| ID | Title | Length | Shots | Largest cast in one shot |
|---|---|---|---|---|
| PV-001 | The Breakfast Mix-Up | 40 s | 15 | 7 |
| PV-002 | Charlie and the Muddy Garden | 42 s | 13 | 6 |
| PV-003 | Where Did the Five Apples Go? | 44 s | 14 | 4 |

The validator flags every shot containing a hazard word so a human looks at it. I reviewed all five flags:

- 001-01 "sharp": a camera term ("sharp focus"); no issue.
- 001-02 stove: only Emma at the stove, children seated; safe.
- 002-12 bath/tub: **changed**: the toddler no longer "toddles up" to the water; Max now sits on a blanket within Emma's
  arm's reach.
- 003-13 slicing: **changed**: children now stay at the sink and table, away from the cutting board; only Emma uses the
  knife.

These are creative and safety edits I made as head writer; you can reverse them. A human (you) should still read the
scripts before production.

## 7. Working code: how to run it

```
python -m pytest                                  # 118 tests
python -m poppyville validate --all --novelty
python -m poppyville plan --n 21 --write          # stories/weekly-content-plan.json
python -m poppyville storyboard episodes/episode-003-five-apples.json
python -m poppyville estimate-cost episodes/episode-003-five-apples.json
python -m poppyville check-publish PV-003         # blocked: master pause ON, no video, QC not passed, no package
```

The tests prove the rules behave as written. They do **not** prove the stories are funny or that any animation provider
will draw the characters correctly; those need humans and the quality test.

## 8. Decisions needed from you

| # | Decision | My recommendation |
|---|---|---|
| 1 | Approve or change the **proposed character visual designs** (outfits, hair, colours; names, ages, roles and personalities stay as you set them) | Review `bible/character-bible.md`; ask for any changes |
| 2 | Confirm children say **"Dad" and "Mum"** | Yes |
| 3 | Approve **supporting cast names** (Ms. Meera, Zoya, Leo's friend (unnamed), Auntie Rosa, Mr. Tan, Mr. Dev, Mrs. Okafor) or give your own | Approve or edit; they are not used in the pilots |
| 4 | **Create/connect a private GitHub repository** | Yes (section 5) |
| 5 | Approve the **animation test** and budget (expected about $45, cap $80) and how provider accounts are opened (prepaid, spending limit, no auto-recharge) | Approve; owner funds the accounts, keys stay out of git |
| 6 | **Voices**: licensed synthetic, or human voice actors? (no cloned voices, no real children) | Test licensed synthetic first; consider actors if the test voices sound artificial |
| 7 | **Music**: original composer, or a licensed library (licence must cover YouTube kids content)? | Choose one; not yet researched in price detail |
| 8 | Voluntary **AI disclosure** on videos? (probably not required for clearly animated content) | Decide; legal advice is optional but sensible |
| 9 | **Posting rate** | Start at no more than about 1 per day, scale only after the test and a clean first month; treat 3/day as a long-term goal, not a start |
| 10 | Allow a **paid LLM API key** for unattended batch script writing? | Not needed yet: I can write scripts in chat and the validator checks them; revisit when volume rises |
| 11 | Brand end-beat: tiny poppy mark with the tagline, no "subscribe" demand | Approve or change |
| 12 | Channel details: does the YouTube channel exist, which country/legal entity runs it, and who confirms the Made for Kids setup? | Tell me; this affects monetisation and compliance |

## 9. External services

**None are active.** Candidates, each needing your approval before use:

| Need | Candidates | Status |
|---|---|---|
| AI video | Kling 3.0 Omni (primary), Veo 3.1 Lite (comparison); Runway, Seedance as alternates | Researched, untested |
| Character reference images | An image model (provider to be chosen) | Not researched in detail |
| Voices | Licensed synthetic voice service (for example ElevenLabs), or voice actors | Researched at price level only |
| Music and SFX | Composer or licensed library | Not researched in price detail |
| 3D assets (Track B) | Meshy or Tripo for image-to-3D and rigging; Blender (free) | Researched at price level only |
| Assembly | ffmpeg (free; installed here) | Ready to script |
| YouTube | Free; official API for upload later | Not built |
| Code hosting | GitHub (private repo) | Needs your action |

## 10. Expected costs (estimates, not quotes)

| Item | Amount |
|---|---|
| Spent so far | **$0** |
| Quality test (proposed) | About **$45 expected, $80 hard cap** |
| AI video per finished 40 s episode (3 attempts per kept second) | About $14-22; $9-37 across the 2-5 attempts range |
| Per month at 1 video/day (video only) | About $410-440 |
| Per month at 3 videos/day (video only) | About $1,230-1,970 (Veo Standard would be about $6,100) |
| Voice | Cents per episode plus a paid plan of about $5-6 per month |
| Music, image generation, tools, human review time | Not yet estimated; review time may be the real bottleneck |
| Track B one-time technical-animator build | Not researched |

The "attempts per kept second" factor is unmeasured; the test replaces the assumption with data.

## 11. What is left

1. Owner decisions (section 8).
2. Approved **character reference sheets** (the first thing the test needs).
3. Provider API client for the chosen video model, voice client, ffmpeg assembly script, automated technical QC.
4. The 44 s quality test and its report; then the track decision.
5. Music source and licence records.
6. A first small batch of new scripts (seeds and a 21-slot plan are ready).
7. YouTube upload integration, only after approval and the 7-day manual phase; scheduler, alerts, dashboard last.

## 12. Next actions

1. **You:** review this report, `bible/character-bible.md` and the three scripts; send answers to section 8.
2. **You:** create and connect the private GitHub repo.
3. **Me, after approval:** produce the character reference sheets for your review, then run the quality test and report.
4. **Me, in the meantime (no spend):** write more scripts from the 35 seeds if you want to build a library; build the
   ffmpeg assembly and automated technical QC scripts.

## 13. Compliance with your rules

- No credits purchased, no subscriptions, no paid APIs activated: **true**.
- No claim that a video exists: **true** (none exists; the tracker would refuse to record one without a real .mp4).
- No upload and no upload code; master pause on: **true**.
- Rejected, failed and draft videos can never enter the queue: **enforced and tested**.
- No keys or passwords committed; no large media in git: **true** (scanned; `.env.example` only).
- Made for Kids on every record: **true**.
- No copying of Magic Mini Kids TV or other characters, stories, scripts or music: **true** (all content is original).
- No financial commitments: **true**.
