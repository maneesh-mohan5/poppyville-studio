# Third-party tools

Reviewed 8 Dec 2026. Anything that runs code is pinned in `scripts/third-party.lock` and cloned into
`third_party/` (git-ignored) by `scripts/install-third-party.sh` (Mac/Linux) or `.ps1` (Windows).

| Tool | Status | Licence | Why / limits |
|---|---|---|---|
| [jakeschincariol/youtube-agent-skill](https://github.com/jakeschincariol/youtube-agent-skill) | Pinned | MIT | Title/thumbnail linter (`skills/yt-package/title.py`), retention reader (after publishing), weekly-plan ideas. No network or upload code (checked). Hooks are for adult creators: never used to write kids' scripts. |
| [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) skills | Recommended | see repo | Free local rendering of code-drawn animation; `tts` uses Kokoro on device. Avoid its paid cloud, avatar and voice features. Install yourself: `npx skills add heygen-com/hyperframes`. |
| [hexgrad/kokoro](https://github.com/hexgrad/kokoro) | Pinned (reference) | Apache-2.0 | Free voices on your computer. No child voices. |
| [remotion](https://www.remotion.dev) 4.0.549 | Installed 9 Dec 2026 in `video/` (pinned in `video/package-lock.json`) | Remotion licence: free for individuals and companies up to 3 people, commercial use allowed | Scenes, captions and camera moves for the general-audience mode. Renders locally; the first render downloads its own headless browser (~100 MB). |
| [thewh1teagle/kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) 0.6.1 | Installed 9 Dec 2026 in `.venv` (`pip install -e ".[voice]"`) | MIT (code), Apache-2.0 (Kokoro model) | Same free Kokoro voices without PyTorch, so it fits 8 GB RAM and Python 3.13. Model files `kokoro-v1.0.onnx` (sha256 7d5df8ec…3636a6c5) and `voices-v1.0.bin` (sha256 bca610b8…9f1fbf7d) come from the project's `model-files-v1.0` GitHub release and are stored outside the repo (`Tools/kokoro` in the user folder), never in Git. |
| Anthropic `claude-code-setup` plugin | Recommended | Anthropic | Scans the repo and suggests hooks, skills and subagents. In Claude Code: `/plugin install claude-code-setup@claude-plugins-official` (if the marketplace is missing, first `/plugin marketplace add anthropics/claude-plugins-official`). |
| Anthropic `claude-md-management` plugin | Recommended | Anthropic | Keeps `CLAUDE.md` short and current, which saves usage. `/plugin install claude-md-management@claude-plugins-official` |
| [thedotmack/claude-mem](https://github.com/thedotmack/claude-mem) | Not now | Apache-2.0 | Background memory service; our memory already lives in files. |
| OmniRoute (other AI models) | Rejected | - | Sends work to other providers; not needed. |

Rule: before adding any new tool, read its licence and code, pin the commit, and note it here.
