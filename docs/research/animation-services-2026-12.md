# Animation, Voice and Music Options for Poppyville

_Research date: 8 December 2026. Prices change often; every figure below must be re-confirmed on the provider's own
page before any purchase. **Nothing has been bought, subscribed to, or tested.** Quality statements are therefore
expectations, not results; the only way to learn whether a provider can hold Poppyville's characters steady is the test in
`docs/animation-test-plan.md`._

## 1. Bottom line

1. **No provider has been proven for Poppyville.** The central risk is **character consistency** across 3-60 s clips,
   especially shots with 4-7 characters, and **lip-sync** for dialogue.
2. **Recommended path: a small, owner-approved test (expected about $45, hard cap $80; see the test plan)** comparing two production tracks:
   - **Track A, AI video from reference images** (Kling 3.0 Omni as primary candidate, Veo 3.1 Lite as the cheap
     comparison). Fast and automatable, but consistency is probabilistic.
   - **Track B, real 3D pipeline** (AI-generated character models, auto-rigging, scripted animation in Blender). Slower to
     set up, but characters are *identical* every time because they are the same 3D models. It is the only route to the
     "consistent character models across every video" the brief demands, if Track A fails the test.
3. **Do not plan on 3 videos/day yet.** At realistic retry rates AI video costs roughly **$1,200-2,000 per month at 3/day
   (video only)** before voice, music, tools and human review, and YouTube's July 2026 clarification of its
   "generic or repetitive content" monetisation policy makes high-volume AI output a genuine channel risk. Start low
   (about 1/day or fewer) and scale only after quality and cost are measured.
4. **Voices:** cheap in money (cents per episode) but sensitive in rights. Prefer licensed synthetic voices with clear
   commercial terms, or human voice actors under written agreements. Never clone a real voice without consent; never use
   real children's voices.
5. **Music:** original or properly licensed only. Not researched in price detail yet (see section 7).

## 2. What Poppyville's production actually needs

| Requirement (from the owner's brief) | Why it is hard for AI video |
|---|---|
| Same 7 characters in every video | Models re-imagine faces and outfits unless fed reference images; limits on how many references fit |
| Family scenes with 3-7 characters | Providers accept few references per clip (Veo 3), so group shots break consistency |
| Natural lip-sync and dialogue | Native audio is hard to control; separate TTS needs frame-accurate sync |
| 30-60 s story told in many shots | Models generate 4-15 s clips; stories need 12-15 shots |
| Smooth, alive movement; no distorted hands/faces | Needs a quality gate; failures are common and cost money |
| 9:16 vertical, 1080p | Mostly supported by current models |
| Owner approval; auditable | Handled by our own gate and tracker (working) |

Our storyboard generator already measures the biggest constraint on the real pilots: **PV-001 has shots with up to 7
characters; 3 shots exceed a 3-reference limit** (PV-002: 2 shots, PV-003: 1 shot).

## 3. Track A: AI video generation

| Model | Price / s (1080p unless noted) | Clip length | Multi-shot in one clip | Reference input | Notes | Confidence |
|---|---|---|---|---|---|---|
| **Kling 3.0 / Omni** | **$0.112** (no audio); $0.168 with native audio | 3-15 s, 1 s steps | **Yes, up to ~6 shots** | Element references (multiple images per element) | Per-second billing, tiny rounding waste (~3%). Best structural fit for 12-15 shot stories. | Official price page |
| Kling 3.0 Turbo | $0.14 (with native audio) | 3-15 s | Believed yes | Not verified | Newer tier; capabilities not checked | Official price page |
| **Veo 3.1 Lite** | **$0.08** | **4, 6 or 8 s only** | No | **3 reference images** | Cheapest; short shots are billed up to 4 s, so about **35% of billed seconds are wasted** on our pilots | Google blog / press |
| Veo 3.1 Fast | $0.12 | 4/6/8 s | No | 3 images | Better quality tier than Lite | Press |
| Veo 3.1 Standard | $0.40 | 4/6/8 s | No | 3 images | Premium; about 4-5x the cost of Lite/Fast | Press |
| Runway Gen-4.5 | about $0.12 (12 credits at $0.01) | up to ~10 s | No | Image reference | Runway's API also resells Kling 3.0 and Seedance 2 at published credit rates | Official docs and trackers |
| Seedance 2.0 | about $0.15 (720p, resellers) | about 4-15 s (unverified) | Unverified | **Up to 9 reference images** | Official API reportedly enterprise-only; reseller rates vary a lot ($0.04-0.30/s); strong multi-reference could suit group shots | **Low** |

Notes:

- Sora is excluded: OpenAI's video API is no longer available (checked earlier in this research).
- Kling's native audio produces its own voices; for Poppyville we want **our own controlled voices**, so the
  no-audio tier is the planning default.
- "Elements" in Kling (and multi-reference in Seedance) are the likeliest way to put several family members in one
  shot consistently. Whether they truly hold Riya's braids and Kabir's cowlick across shots is exactly what the test
  must show.

### What Track A will probably do well and badly (hypotheses to test)

- **Well:** close-ups and 1-3 character action shots with a clear reference image; richly lit kitchens and gardens.
- **Badly (risks):** 4-7 character shots; hands holding fruit or small objects; consistent outfits over many shots;
  matching mouth shapes to separately recorded dialogue; counting scenes where the number of objects must stay correct
  (PV-003 depends on exactly five apples).
- **Mitigation by design:** keep most shots to 1-3 characters; cut instead of wide group shots; add numerals and
  captions in editing; generate the character **reference sheets first** and have the owner approve them.

## 4. Track B: real 3D with AI-built assets (hybrid)

1. Create approved 2D reference sheets for each character (image model).
2. Convert to textured 3D models with an image-to-3D service (Meshy and Tripo are the main options; Meshy documents
   image-to-3D at about 20-30 credits per call and auto-rigging at about 5 credits; Tripo prices image-to-3D at about
   $0.30 and rigging at about 25 credits, i.e. cents to a few dollars per character).
3. Rig and skin (auto-rigging), then **clean up in Blender** by hand or script (faces, hands and quadruped rigs are the
   weak points).
4. Build the 7 sets once (the house, kitchen, garden, and so on) as reusable 3D environments.
5. **Animate with scripted Blender**: our storyboard JSON drives poses, walks and camera moves; render with Eevee or
   Cycles.
6. Lip-sync from the recorded dialogue (phoneme-driven mouth shapes).

| | Track A (AI video) | Track B (3D pipeline) |
|---|---|---|
| Character consistency | Probabilistic | **Exact** (same models every time) |
| Per-episode marginal cost | Dollars of generation, with retries | Mostly compute time; far cheaper at volume |
| Set-up effort | Low: reference images and prompts | **High**: modelling, rigging, sets, animation library |
| Motion quality ceiling | High when it works (natural motion) | Limited by our animation library; can feel stiff |
| Human skill needed | Low | Needs a 3D artist or technical animator (build once) |
| Automation | Simple API calls | Needs a Blender render pipeline (build once) |

**Honest view:** Track B is how professional "consistent-character" series are made, and it fits a 7-character cast with
fixed sets better than AI video does. But it is a multi-week build and needs 3D skills the owner does not want to
supply, so it would likely mean hiring a technical animator for the one-time setup. A **hybrid** is plausible: Track B
for hero shots and group shots, Track A for simple reaction and insert shots.

## 5. Cost model (estimates, not quotes)

Computed by `python -m poppyville estimate-cost` from our real pilot storyboards. "Attempts" is how many generations
are paid for per second of footage kept (the unknown that matters most; assumed 2, 3 or 5 until measured).
Video only; averages over PV-001/002/003 (about 42 s each), USD per episode:

| Model | Clips | Billing waste | 2 attempts | 3 attempts | 5 attempts |
|---|---|---|---|---|---|
| Kling 3.0 Omni (no audio) | 5.7 | 3% | $9.75 | **$14.62** | $24.37 |
| Kling 3.0 (native audio) | 5.7 | 3% | $14.60 | $21.91 | $36.51 |
| Kling 3.0 Turbo | 5.7 | 3% | $12.18 | $18.27 | $30.44 |
| Veo 3.1 Lite | 14.0 | 35% | $9.11 | **$13.67** | $22.77 |
| Veo 3.1 Fast | 14.0 | 35% | $13.64 | $20.47 | $34.11 |
| Veo 3.1 Standard | 14.0 | 35% | $45.38 | $68.07 | $113.44 |
| Runway Gen-4.5 | 14.0 | 7% | $10.84 | $16.27 | $27.11 |
| Seedance 2.0 (low confidence) | 14.0 | 35% | $17.39 | $26.09 | $43.48 |

**Projection at 3 attempts:** one video a day is about $410-440 a month; three a day is about $1,230-1,320 a month (Veo Lite or
Kling Omni) and about $1,970 a month with Kling native audio. Veo Standard would be about $6,100 a month at 3/day. These
exclude: voice (about $0.03-0.10 per episode), music and sound-effect subscriptions, image generation for reference
sheets, storage, editing (ffmpeg is free) and **human review time**, which is likely the real bottleneck.

**Failure is expensive.** Rejected takes cost the same as accepted ones. If group shots need 6-8 attempts, a monthly
bill several times the table above is plausible. That is why the plan insists on measuring the attempts factor before
committing any volume.

## 6. Voices

| Option | Cost | Pros | Cons / checks |
|---|---|---|---|
| Licensed synthetic voices (for example ElevenLabs) | About $0.04-0.10 per 1,000 characters; our episodes have about 230-320 characters (cents each). Commercial use needs a **paid plan** (the free tier is non-commercial; the entry paid plan is about $5-6/month per trackers, while the official page lists the tiers) | Cheap, fast, scriptable, consistent | Child voices can sound artificial; confirm commercial and kids-content terms; pick voices from the provider's library, never a cloned real voice without consent |
| Human voice actors (adults performing children are common in animation) | Per-project or per-episode fees, not researched | Best performance and clearest consent and rights; one actor can voice several children | Slower; needs contracts and recording workflow |
| Provider-native audio (Kling, Veo) | Included or small premium | Single-step output | Hard to control, inconsistent between clips, character voices may drift; not recommended as the primary |

Lip-sync: generated clips do not know our recorded lines. Options to test are provider lip-sync features, or shots built so
sync matters less (reaction shots, over-the-shoulder). **Unresolved; part of the test.**

## 7. Music and sound effects (not researched in price detail)

- Acceptable sources: **original music from a composer**, or **a licensed library** whose licence explicitly allows
  commercial use on YouTube including children's content and Content ID. AI-music tools are possible, but their licence
  terms for commercial and children's use must be read first.
- Sound effects: licensed libraries or provider-neutral foley; keep volume spikes low for toddlers.
- Whatever is chosen, store the licence text and write each asset into the episode's `copyright_check` file.

**Open item:** the monthly subscription estimate in `config/pricing.json` is a placeholder until the owner chooses a
source.

## 8. Assembly, captions and QC (free, buildable now)

- **ffmpeg** for assembly, scaling to 1080x1920, loudness normalisation to about -14 LUFS, burning captions or attaching
  SRT, and thumbnail extraction (cost: $0).
- Captions come straight from the script (`render-script --srt`), so they always match what the characters say.
- Automated checks that can be built: duration, resolution, frame rate, loudness, black frames, audio clipping,
  caption/line match. Visual consistency (faces, hands, outfits) still needs **human review** against the rubric in
  `bible/visual-style-guide.md`.

## 9. Recommended workflow

```
 plan slot -> idea -> script (JSON) -> validate -> storyboard
   -> [owner-approved reference sheets, once]
   -> generate shots/clips (Track A, B or hybrid)  -- NOT BUILT, needs owner approval to spend
   -> voices + music + SFX
   -> assemble (ffmpeg) -> auto QC -> human QC (rubric + child-safety audit)
   -> review package (10 items) -> OWNER APPROVAL -> publish queue (gate)
   -> YouTube upload (not built; manual until the owner enables automation after 7 days)
```

## 10. Limitations and unknowns (state plainly)

- No provider was tested; no video has been generated.
- Prices come from provider pages and third-party trackers read on 8 Dec 2026; Veo and Runway prices have changed
  several times this year.
- Capabilities such as Kling Elements limits, Seedance clip lengths, and lip-sync features are unverified.
- The attempts-per-kept-second factor is an assumption.
- YouTube policy interpretation is not legal advice, and "generic or repetitive content" enforcement is automated and
  opaque.

## 11. Sources

- Kling official API price list: https://kling.ai/document-api/pricing/base/video.md
- Veo 3.1 Lite announcement: https://blog.google/innovation-and-ai/technology/ai/veo-3-1-lite/ ;
  pricing summary: https://the-decoder.com/googles-veo-3-1-lite-cuts-video-generation-costs-by-more-than-half/
- Runway API pricing: https://docs.dev.runwayml.com/guides/pricing/
- Seedance 2.0 reseller rate card: https://dev.to/lee_315dd1e13420e63e2b813/video-generation-pricing-fully-itemized-what-a-second-of-seedance-20-actually-costs-2min ;
  fal comparison: https://fal.ai/learn/devs/seedance-2-5-vs-seedance-2-0
- ElevenLabs API pricing: https://elevenlabs.io/pricing/api
- Meshy API pricing: https://docs.meshy.ai/en/api/pricing ; Tripo API overview:
  https://www.tripo3d.ai/blog/what-3d-model-generation-api-can-convert-images-or-text-into
- YouTube: [audience settings](https://support.google.com/youtube/answer/9527654),
  [AI disclosure](https://support.google.com/youtube/answer/14328491),
  [inauthentic content](https://support.google.com/youtube/answer/1311392),
  [TechCrunch, 20 July 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)
