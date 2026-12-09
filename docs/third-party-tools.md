# Third-party tools

Reviewed 8 Dec 2026; new-format tools added 9 Dec 2026. Anything that runs code is pinned in `scripts/third-party.lock` and cloned into
`third_party/` (git-ignored) by `scripts/install-third-party.sh` (Mac/Linux) or `.ps1` (Windows).

| Tool | Status | Licence | Why / limits |
|---|---|---|---|
| [jakeschincariol/youtube-agent-skill](https://github.com/jakeschincariol/youtube-agent-skill) | Pinned | MIT | Title/thumbnail linter (`skills/yt-package/title.py`), retention reader (after publishing), weekly-plan ideas. No network or upload code (checked). Its hook and retention advice now fits our general-audience format; still a second opinion, never a script writer. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) skills | Recommended | see repo | Free local rendering of code-drawn animation; `tts` uses Kokoro on device. Avoid its paid cloud, avatar and voice features. Install yourself: `npx skills add heygen-com/hyperframes`. |
| [hexgrad/kokoro](https://github.com/hexgrad/kokoro) | Pinned (reference) | Apache-2.0 | Free voices on your computer (narrator and roles). |
| Anthropic `claude-code-setup` plugin | Recommended | Anthropic | Scans the repo and suggests hooks, skills and subagents. In Claude Code: `/plugin install claude-code-setup@claude-plugins-official` (if the marketplace is missing, first `/plugin marketplace add anthropics/claude-plugins-official`). |
| Anthropic `claude-md-management` plugin | Recommended | Anthropic | Keeps `CLAUDE.md` short and current, which saves usage. `/plugin install claude-md-management@claude-plugins-official` |
| [mromidev/claude-animated-shorts](https://github.com/mromidev/claude-animated-shorts) | Pinned (reference) | MIT | The workflow behind 2D-characters-in-3D-sets story shorts: three.js sets, lens blur, camera moves, numpy sound effects (crowd murmur, footsteps, water), frame-by-frame QA. We learn the method; our characters, sets and colours stay our own, and its reference frames (other creators' shorts, "for style study only") are never copied. It renders with Remotion: see the next row. |
| [Remotion](https://www.remotion.dev/docs/license/faq) | Optional | Remotion licence | Free for an individual or a team of up to 3 people, including commercial use; a company of 4+ needs a paid licence. Only needed if we adopt the skill above as-is; HyperFrames (Apache-2.0) stays the default renderer. |
| [Kenney](https://kenney.nl) and [Quaternius](https://quaternius.com) 3D packs | Recommended (assets) | CC0 | Free low-poly 3D buildings, furniture, vehicles, nature and space kits for the lit 3D sets. CC0: no attribution, commercial use allowed. Record each pack and its page in `assets/sets/manifest.json` when downloaded. |
| [Poly Haven](https://polyhaven.com) | Recommended (assets) | CC0 | Free HDRI skies and textures for set lighting. |
| [SYSTRAN/faster-whisper](https://github.com/SYSTRAN/faster-whisper) | Proposed | MIT | Word-level timestamps to line captions up with the real narration audio (the model downloads once on the laptop). |
| [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) | Not now | Apache-2.0 | Background memory service; our memory already lives in files. |
| OmniRoute (other AI models) | Rejected | - | Sends work to other providers; not needed. |

Rule: before adding any new tool, read its licence and code, pin the commit, and note it here.
