# Reference videos from the owner (8 Dec 2026): ideas adopted for Poppyville

The owner shared 13 short screen recordings of Instagram reels about using Claude to make and run video channels.
They were reviewed frame by frame (the speech could not be transcribed in this workspace, so on-screen text was
used; several reels are in Malayalam). Creator handles are as shown on screen. **Nothing was copied from them:**
the ideas below were adapted to Poppyville's rules ($0 budget, Made for Kids, owner approval for everything).

## What each video showed

| # | File | Creator (on screen) | What it shows |
|---|---|---|---|
| 1 | 184123 | @shakirc.ai | Claude edits a trip reel: put clips and a song in a folder, tell Claude the vibe, download the MP4. No Premiere or CapCut. |
| 2 | 184125 | @david_knowsai | One Claude skill per reel format (`/business-short-reels`, `/ranking-format`, `/depth-ui-reel`, `/cutout-grid-reel`, `/explainer-panel-reel`): write the command, get that format. |
| 3 | 184127 | @canwe.ai | The open-source "YouTube agent skill" (11 skills) plus YouTube Data API v3 through Google Cloud. Uploads arrive **private**; he still presses publish himself. |
| 4 | 184129 | @canwe.ai | Six-step pipeline: idea, script, voice, video built by Claude Code, title and thumbnail, upload. Notes the slow part: about an hour of Google Cloud setup, and API uploads stay private until Google audits the project. |
| 5 | 184131 | @david_knowsai | Six Claude animation skills (3D "what-if" explainer, minimal graphics, breakdown/exploded view, animated graph, map route, stick-figure cartoon): animation drawn by code. |
| 6 | 184133 | @tonistelk | One character drawn in ten styles: claymation, anime, pixel art, flat vector, comic book, 3D, cartoon, retro low-poly, storybook, toy bricks. |
| 7 | 184135 | @shalid.dgt (Malayalam) | Reels made with free Claude: write a Malayalam script, make the voice in a voice tool, give the MP3 to Claude, ask for a vertical reel, download the MP4. Free limit resets after about 5 hours. |
| 8 | 184137 | @contentlab.cc | Same YouTube agent skill: weekly plan, niche outliers, hook formulas, script and edit decision list. |
| 9 | 184140 | @junaboutech | Faceless 3D-animation channels said to earn a lot by posting 5-10 videos a day with an AI pipeline. |
| 10 | 184143 | @junaboutech | Same YouTube agent skill walk-through. |
| 11 | 184147 | @shakirc.ai | The 11 skills one by one: `/yt-script` (21 hook formulas, scored), `/yt-package` (title and thumbnail linted together), `/yt-edit` (cut list), `/yt-plan`, `/yt-viral`. "Open source, 100% free." |
| 12 | 184149 | @faizbinsavad | Ask Claude to write the animation prompt, then paste it into a Google editor's "AI video clip" panel with two character reference images. (The tool looks like Google Vids; its free allowance and terms were not verified.) |
| 13 | 184151 | @anzalrbc (Malayalam) | Five ways to stretch Claude limits: Headroom (send only the needed part of a file), Claude Mem (memory across sessions), Anthropic's free Claude Code setup plugin, a "task observer" that turns repeated prompts into skills, and OmniRoute (fall back to other free AI models). |

Every reel ended with "comment a word and I'll DM you the link".

## Ideas adopted (built now, working)

| Idea (from video) | What Poppyville now has |
|---|---|
| One skill per format (2), skills as slash commands (3, 11) | Project skills in `.claude/skills/`: `/pv-session`, `/pv-plan-week`, `/pv-episode` (with `formats.md`: mix-up comedy, count-along mystery, mess-and-fix, feeling of the day, sing-along, outing), `/pv-animatic`, `/pv-review-package`, `/pv-style-test`. They call our tested commands, so results are checked, not just prompted. |
| Claude assembles video with ffmpeg (1, 7) | `python -m poppyville animatic <script>`: a free, timed storyboard video of the whole episode (shot cards, dialogue, numerals, beat colours, timecode). Real playable MP4s for all three pilots, stamped "ANIMATIC - NOT FINAL". The tracker refuses to record an animatic as the episode. |
| Title and thumbnail judged as one pair (3, 11) | `python -m poppyville title-check`: our own kid-safe rules (no clickbait, no shouting, no "subscribe/comment", 3-word thumbnail, character name helps). The MIT linter from the YouTube agent skill is installed as a second opinion. |
| One character in many styles (6) | `python -m poppyville style-prompts`: a prompt sheet of Sophie in ten styles, rated for how easy each is to animate for free. The owner picks; changing from 3D needs approval. |
| "Send the page, not the book"; repeat once, automate it (13) | `/pv-session` loads only the newest report and status; `CLAUDE.md` tells Claude to open single files and to propose a skill when the owner repeats a request. Anthropic's official `claude-code-setup` and `claude-md-management` plugins are recommended (both verified to exist). |
| Uploads stay private, the human publishes (3, 4) | Already our rule; the publishing gate enforces it. When upload is built, the YouTube Data API is free, but an unaudited Google Cloud project can only upload private videos, which fits our approval step. |
| Code-drawn animation (5) | Free route for Poppyville: HyperFrames (HTML and GSAP compositions rendered to MP4 on your computer, already installed as skills) with 2.5D puppet characters. See `docs/free-production-pipeline.md`. |
| Free voice, then video (7, 12) | Kokoro (open-weight voice model, Apache-2.0, runs on your computer; HyperFrames' `tts` command uses it). No child voices exist, so adult voices pitched slightly up need an owner listening test. |

## Ideas adapted with care

- **YouTube agent skill (3, 8, 10, 11).** Reviewed: MIT licence, six small Python tools, no network and no upload
  code. Its title linter and retention reader help. Its hook formulas and "virality engine" are written for adult
  creator channels ("I let an AI run my channel...", outlier hunting), so they are **not** used to write kids'
  scripts. Pinned in `scripts/third-party.lock`, cloned to `third_party/` (not committed).
- **Image-referenced AI video in a Google tool (12).** Possibly a free way to animate shots with character
  references. Not verified: check the free allowance, watermark and commercial terms before any test.

## Ideas rejected for Poppyville

- **"Comment X and I'll DM you"** (every reel). Comments are switched off on Made for Kids videos, and calls to
  action aimed at children are against our safety rules. `title-check` rejects "comment" and "subscribe".
- **5-10 videos a day** (9). This is the exact pattern YouTube's July 2026 repetitive and mass-produced content
  rules target, and the earnings figures in such reels are unverified. Quality first.
- **OmniRoute, falling back to other AI models** (13). This would send project work to other providers under
  other terms. Not needed: our checks are code, not tokens.
- **Claude Mem** (13). It exists (Apache-2.0) but adds a background service and promotes cloud sync. Our memory is
  already in files: `CLAUDE.md`, `stories/episode-history.json` and `reports/`. Optional later.
- **Headroom, Task Observer** (13). Could not be verified as specific projects; their ideas are covered by
  `/pv-session` and the "repeat once, make a skill" rule.
- **Anime and toy-brick styles** (6). They drift toward existing franchises and a famous toy brand.
