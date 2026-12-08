# Free ($0) production pipeline

_Status: steps 1-4 are WORKING in this repo. Steps 5-8 are PROPOSED and need the free tools on your computer and an
owner decision on style. Nothing here costs money beyond your existing Claude Pro plan._

```
1 plan        python -m poppyville plan                    WORKING
2 script      /pv-episode -> validate -> title-check       WORKING
3 storyboard  python -m poppyville storyboard              WORKING
4 animatic    python -m poppyville animatic   (ffmpeg)     WORKING  <- timing check, never published
5 characters  style test -> reference sheets (free image tool, owner approves)        PROPOSED
6 voices      Kokoro on your computer (via `npx hyperframes tts` or `pip install kokoro`)  PROPOSED
7 animation   HyperFrames: one HTML composition per episode, 2.5D puppet characters     PROPOSED
8 finish      ffmpeg: loudness, captions, 1080x1920; review package; owner approval      PROPOSED
```

## Why this route

- Paid AI video costs about $14-22 per episode (see `docs/research/animation-services-2026-12.md`). Free AI video
  tiers are a few watermarked seconds, often without commercial rights.
- Code-drawn animation (HyperFrames renders HTML and GSAP to MP4 locally) is free and **perfectly consistent**: Riya
  is the same drawing in every shot because she is the same file.
- The trade-off is the look. A full 3D cartoon is hard for free. A 2.5D look (flat vector, paper cut-out,
  storybook or soft 2.5D characters made of layered parts that move) is realistic. **Your decision** (`/pv-style-test`).

## What each free tool does

| Tool | Licence / cost | Used for |
|---|---|---|
| ffmpeg | free (LGPL/GPL) | animatics, final assembly, loudness, captions |
| HyperFrames (`npx skills add heygen-com/hyperframes`) | open-source framework; local render free | animating scenes from HTML/CSS/SVG with GSAP; its `tts` uses Kokoro on device |
| Kokoro | Apache-2.0 weights | voices; no child voices exist, so test pitched adult voices with your ears |
| Blender | free (GPL) | only if you keep the full 3D look; much more work |
| Free image tool of your choice | check its terms | character reference sheets (commercial use must be allowed) |
| YouTube Audio Library | free, licence shown per track | music and sound effects (record the licence) |

HyperFrames asks once to send a usage note to its maker; you can say no. Its cloud rendering, avatars and premium
voices are paid; do not use them.

## The free quality test (replaces the $80 paid test)

1. Pick a style and make Riya, Kabir, Avi, Anika and Pepper as layered PNG or SVG parts (head, body, arms, eyes,
   mouth shapes).
2. Build the kitchen as 3-4 layers (back wall, counter, table, foreground).
3. Animate PV-003's 14 shots in HyperFrames from the storyboard; numerals added as text.
4. Voices with Kokoro; captions from `render-script --srt`.
5. Measure the hours it took, and judge the result against the QC rubric in `bible/visual-style-guide.md`.
6. Decide: keep this route, go 3D in Blender, or revisit paid tools later.
