# Production engine (local, free)

_Built and tested 9 Dec 2026. Implements Stage C of the daily local production design (pull request #2,
`docs/daily-production-architecture.md` on branch `feature/daily-local-production`)._

```
python -m poppyville produce episodes/<script>.json              # real run: READY_FOR_OWNER_REVIEW or BLOCKED
python -m poppyville produce episodes/<script>.json --tech-test  # pipeline proof with placeholder art; never an episode
```

## What each stage does

| # | Stage | Tool | Status |
|---|---|---|---|
| 1 | Script validation (sources, numbers, timing) + novelty, honest-title check | project code | WORKING |
| 2 | Dialogue voices: one WAV per line at its caption time; one narrator voice plus role voices; a story may override a role's voice | Kokoro (local) + ffmpeg | IMPLEMENTED; tested with a stand-in voice. Kokoro's model downloads from Hugging Face, which the cloud workspace cannot reach, so it must be installed and tried on your laptop |
| 3 | Original music bed (I-V-vi-IV, ukulele-like plucks, bells, soft bass; tempo from the script) and sound effects | project code (standard library) | WORKING, deterministic: the same script gives identical audio |
| 4 | Composition: one scene per shot with background, characters, mouth movement while speaking, on-screen text, captions | HyperFrames (HTML + GSAP) | WORKING with placeholder puppets; uses `assets/characters/<id>/puppet.svg` when your approved art exists |
| 5 | Render to 1080x1920, 24 fps | HyperFrames CLI (local Chrome) | WORKING: PV-003 (44 s) renders in about 80 s in the cloud workspace |
| 6 | Final assembly: loudness to about -14 LUFS, true peak under -1 dBTP, exact length | ffmpeg | WORKING |
| 7 | Media QC: decodes, length, size, frame rate, audio, loudness, true peak, black frames, silence, captions fit | ffmpeg / ffprobe | WORKING (it caught a raw render at -27.8 LUFS) |
| 8 | Run report + review files (`run-report.json`, `qc-report.json`, `script.md`, `captions.srt`) | project code | WORKING |

## Honest status rules

- **READY_FOR_OWNER_REVIEW** only with approved character art, real voices and a QC pass. It still needs your review.
- **TECH_TEST_COMPLETE** whenever placeholder art or missing voices were used. Files are named `*-techtest.mp4` and
  stamped "TECH TEST · PLACEHOLDER ART · NOT AN EPISODE" on every frame; the tracker refuses them as episode videos.
- **BLOCKED** with the exact reason when any required stage cannot run (voices, art, renderer, QC).
- No run ever approves, registers, uploads, schedules or publishes. No paid service is ever called. HyperFrames
  telemetry is switched off for every render (`DO_NOT_TRACK`, `HYPERFRAMES_NO_TELEMETRY`).

## What it still needs from you

1. **Approved character art.** Approve the design language in `bible/character-bible.json`, then one SVG puppet per role in
   `assets/characters/<id>/puppet.svg`. Until then every run is a tech test or BLOCKED.
2. **Voices.** On your laptop: `python -m pip install kokoro soundfile` (it downloads its model once), then listen to
   the proposed voices in `config/voices.json` and approve or swap them.
3. **Foley.** Dog, cat and human sounds (woofs, mews, giggles, laughter, footsteps) are not faked by code. Each run
   lists them under `needs_foley`; they need a licensed sound library or recordings you make yourself.
4. **A supervised pilot** before the daily schedule is enabled (PR #2 rule).

## Known limits

- The placeholder puppets are simple shapes. The quality of the final look depends entirely on the approved art.
- Mouth movement is a simple open/close flap timed to the captions, not phoneme lip-sync.
- The narrator voice is the channel's identity: choose it by listening before the first real video.
- Rendering speed on your laptop (8 GB RAM) is untested; the design limits work to one render at a time.

## Spending guard (added 9 Dec 2026)

`config/paid-services.json` holds the owner's switches; all are off. Before any ElevenLabs use, the account is checked
through its read-only subscription endpoint, and use is refused when the plan is not free, fewer than 1,000 credits would
remain, paid overage is possible, the account cannot be verified, or the audio is meant for a published video (the free
plan has no commercial licence and needs attribution). Every decision is logged to `records/spend-guard-log.json`
(local only). Production runs refuse ElevenLabs voices outright; published videos use Kokoro.

```
python -m poppyville spend-check                      # is ElevenLabs still free to use for auditions?
python -m poppyville voice-audition narrator          # Kokoro sample lines to listen to
python -m poppyville voice-audition narrator --engine elevenlabs   # free-credit audition only (needs ELEVENLABS_API_KEY in .env)
```

## Foley library (added 9 Dec 2026)

Real dog, cat and people sounds, CC0 or owner-recorded only, in `assets/audio/foley/` (see its README).
`python -m poppyville foley-add <file> --tags woof,bark --licence CC0 --source <freesound URL>` converts and records a
sound; production runs then use it automatically, with its licence and source in the run report.
`python -m poppyville foley-check` lists what the scripts still need (33 sounds across the current scripts).
