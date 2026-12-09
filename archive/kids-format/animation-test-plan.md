# Animation Test Plan: the 44-Second Quality Test

_Status: **PROPOSAL. Nothing has been purchased, subscribed to, or run.** This plan needs the owner's approval of (a)
the character designs, (b) the budget cap, and (c) how accounts are opened, before any spend._

## 1. Purpose

The brief says: *"Before scaling production, develop a visual-quality test episode and establish whether the chosen
animation technology can maintain character consistency."* This test answers four questions with evidence:

1. Can an AI video model keep Poppyville's characters, outfits and sets consistent across a 30-45 s story?
2. Which shots does it fail on (group shots? hands? counting?), and how many attempts does each kind take?
3. Can dialogue be made to look properly spoken (lip-sync)?
4. Is a real 3D pipeline (Track B) worth building instead of, or alongside, AI video?

The output is a decision (Track A, Track B, or hybrid), a measured cost per finished episode, and one real test video
for the owner to judge. **The test video is never uploaded anywhere.** It is reviewed privately by the owner.

## 2. The test episode

**PV-003 "Where Did the Five Apples Go?" (44 s, kitchen, 14 shots, up to 4 characters in a shot).**

Why this one: it has few group shots (one exceeds three characters), a hard object-count requirement (exactly five
apples) that exposes drift, a toddler, two animals, a clear emotional payoff, and a single location (one set to keep
consistent). It is representative without being the worst case.

**Plus three "stress shots" from PV-001** (5, 5 and 7 characters at the breakfast table) run as separate experiments, not part
of the cut, because group shots are the main structural risk.

## 3. Steps, owners and cost

| # | Step | Who | Spend |
|---|---|---|---|
| 0 | Owner approves character designs (or edits them), the budget cap, the test plan | Owner | none |
| 1 | Create **character reference sheets** (front, three-quarter, expressions) for the 6 PV-003 characters and the kitchen, using an image model | Studio (Claude) generates; **owner approves each sheet** | image credits (cap $5) |
| 2 | Freeze prompts: already produced by `python -m poppyville storyboard` | Studio | none |
| 3 | **Track A run 1:** Kling 3.0 Omni, multi-shot clips from the 14 shots, reference images attached | Studio, via owner-funded account | cap $35 |
| 4 | **Track A run 2 (comparison):** Veo 3.1 Lite on the 6 most important shots (3 reference images each) | Studio | cap $15 |
| 5 | **Stress shots:** 3 group shots from PV-001 on Kling (element references) | Studio | cap $10 (about 6 attempts each) |
| 6 | **Voices:** record the 16 dialogue lines with a licensed synthetic voice set; try lip-sync on 4 shots | Studio | cap $10 (one month of a paid plan with commercial rights) |
| 7 | **Track B spike:** one character (Sophie) from reference sheet -> image-to-3D -> auto-rig -> a 5 s walk-and-wave rendered in Blender | Studio | cap $5 |
| 8 | Assemble with ffmpeg (free): picture, voices, music placeholder from a licensed source, captions, loudness | Studio | none |
| 9 | QC every shot with the rubric; log attempts, cost and review time | Studio + owner | none |
| 10 | Test report and recommendation | Studio | none |

**Budget request: expected about $45, hard cap $80** (the sum of the caps above). Stop rules: no auto-recharge or
auto-top-up; the studio stops and asks at 80% of any cap; nothing is spent beyond the owner-approved total.

### How spending works without Claude holding money

Claude cannot and will not buy anything. The owner either (a) opens each provider account, loads the prepaid amount
(or sets a monthly spend limit) and supplies an API key through a secrets mechanism that never enters the repository
(`.env`, which is git-ignored), or (b) asks the studio to produce a **prompt pack** that the owner pastes into each
provider's web page. (a) is far less work for the owner. The provider API client in `src/poppyville/animation/` is not
built yet; it is about a day of work **after** the owner approves a provider.

## 4. What gets measured

| Metric | How |
|---|---|
| **Attempts per kept second** (the key unknown in the cost model) | Count generations paid for / seconds that pass QC |
| Shot pass rate by shot type | Rubric in `bible/visual-style-guide.md`, section 8 (0-2 on 9 checks; pass needs no 0s and at least 14/18) |
| Consistency across repeats | Same character generated in 5 separate shots: can a reviewer name the character from the key identifiers alone (Oliver's beard, Sophie's pigtails, Leo's cowlick, Max's curl, Charlie's collar, Daisy's socks)? |
| Object-count accuracy | PV-003: are there exactly 5/4/5 apples where the script says so? |
| Lip-sync | Owner blind review: acceptable / distracting |
| Cost per finished second and per episode | From provider invoices; compare to the estimator |
| Human review time per episode | Stopwatch |
| Wall-clock time from script to video | Log |
| Track B effort | Hours to produce the one rigged, animated character; defects found |

## 5. Pass and fail thresholds (PROPOSED; owner may change)

**Track A passes** for ordinary shots (1-3 characters) if:

- at least **70%** of such shots pass the rubric within **4 attempts**,
- characters are recognisable by key identifiers in **100%** of passed shots,
- projected cost for a finished 40 s episode is **at most $25**,
- human review takes **30 minutes or less** per episode,
- lip-sync is rated acceptable by the owner in the blind review.

**Group shots (4-7 characters):** pass if at least **40%** pass within 6 attempts. Otherwise they are redesigned out of
scripts or composited (see decisions below).

## 6. Decision table

| Result | Decision |
|---|---|
| Track A passes everything | Choose Track A; propose a gradual ramp of volume (not 3/day at once) |
| Track A passes ordinary shots but fails group shots | **Hybrid**: Track A for 1-3 character shots; group shots composited from separate generations, or replaced by cut-away structures in scripts |
| Track A fails consistency broadly | Propose **Track B** with a technical animator for the one-time build, and a revised budget |
| Lip-sync fails only | Restructure shots (reaction shots, back-of-head, off-screen speakers) or add a lip-sync service; re-test |
| Cost per episode above threshold | Reduce shot count and clip lengths, or lower resolution for drafts, then re-estimate; reduce publishing volume |

## 7. What will exist at the end

- One real, playable **test MP4** (only after it truly exists; the system refuses to record a video that is not a real
  file).
- A **test report**: scores, attempts, costs, failures with screenshots, and the recommendation.
- Approved (or rejected) character reference sheets.
- A calibrated cost model (the attempts factor replaced by a measured one).

## 8. Approval needed from the owner

1. Are the proposed character designs acceptable, or what should change?
2. Approve the test budget (expected about $45, hard cap $80), and how the accounts are opened.
3. Choose how voices are made (licensed synthetic voice, or hire voice actors) for the test.
4. Confirm that the test video stays private and is **not** uploaded.

## 9. Timeline (after approvals)

About 3-5 working days elapsed: reference sheets and approvals (1 day), generation and iteration (2 days), assembly and
review (1 day), report (half day). Most of the time is waiting for generation and owner review.

## 10. Risks of the test itself

- A passing result on one kitchen episode does not prove all 18 locations; the report will say so.
- Provider models change quickly; results are a snapshot.
- The test measures quality, not YouTube's policy reaction to AI content.
