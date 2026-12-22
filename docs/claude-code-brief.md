# Brief for Claude Code: first real Poppyville video (PV-101)

Paste this into Claude Code in the poppyville-studio folder, after `git pull` on the branch
`feature/new-format-facts-quiz` (or on `main` once PR #6 is merged). Read `CLAUDE.md` first; it governs.

1. **Set up.** Run `scripts\setup-windows.ps1`, then `python scripts\doctor.py`. Fix every red line that does not
   cost money. Install kokoro-onnx and Rhubarb Lip Sync from `docs/research/production-toolkit-2026-12.md`; pin
   them in `scripts/third-party.lock`.
2. **Voice.** `python -m poppyville voice-audition narrator` with 3 Kokoro voices (am_michael, bm_george,
   af_heart). Put the WAVs in `review/pending/voices/` and stop for the owner to pick one.
3. **Characters.** Draw draft SVG puppets for lead, rival, expert, sidekick and crowd in
   `assets/characters/<role>/draft/` following `bible/character-bible.json` → design_language: separate layers
   for body, eyebrows, eyes, mouth shapes A–F and X, arms; role colour as base; costume layer slots. Render one
   PNG contact sheet for the owner. They become `puppet.svg` (approved) only after the owner says yes.
4. **Sets.** From CC0 KayKit / Kenney / Quaternius packs build three.js set kits for `station`, `office`,
   `workshop` and `explainer_stage` (warm key light, cool fill, soft depth of field). Log packs in
   `assets/sets/manifest.json`.
5. **Lip sync.** Run Rhubarb on each voice line; extend `production/compose.py` to swap mouth layers from the
   cues. Add tests.
6. **Pilot.** `python -m poppyville produce episodes/episode-101-tube-map-too-radical.json` using the draft
   puppets marked as drafts. Watch the MP4 frame by frame (ffmpeg stills every 2 s), fix problems, re-render.
7. **Hand over.** Commit on a new branch, push, open a pull request with the MP4 path, the contact sheet and the
   voice samples. Do not approve, merge, upload or spend anything.
