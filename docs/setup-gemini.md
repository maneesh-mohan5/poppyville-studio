# Using Poppyville with Gemini (Antigravity CLI)

Google's terminal coding agent for Gemini is now **Antigravity CLI** (`agy`); the old Gemini CLI moved its free
individual access there in June 2026. Antigravity reads `AGENTS.md` and the `.agents/` folder the way Claude Code
reads `CLAUDE.md` and `.claude/`, so this repository works in both.

## What is shared
| Claude Code | Antigravity CLI (Gemini) | How it stays the same |
|---|---|---|
| `CLAUDE.md` | `AGENTS.md` | Generated copy |
| `.claude/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` | Generated copy (`/pv-session`, `/pv-story`, `/poppy-plan`, `/poppy-review`, `/poppy-test`) |
| `.claude/agents/*.md` | `.agents/agents/*.md` | Generated copy (architecture-advisor, code-reviewer, test-engineer) |
| HyperFrames skills (`npx skills add heygen-com/hyperframes`) | Same command | Installs to `~/.agents/skills`, which Antigravity also reads |
| Python tools, tests, installers | Same | Plain commands, no assistant needed |

Edit only the Claude files, then run `python scripts/sync_agent_files.py`. `python -m pytest -q` fails if the copies
are out of date.

## Not shared
- **claude.ai connectors** (GitHub, ElevenLabs, HyperFrames by HeyGen, Google Drive and the rest) belong to your Claude
  account. Gemini needs its own: add MCP servers in Antigravity with `/mcp` (stored in `~/.gemini/config/mcp_config.json`).
  None is needed for the free pipeline. Never put API keys in this repository.
- **Permissions**: Claude Code's `.claude/settings.json` does not apply. In Antigravity, keep
  `"toolPermission": "request-review"` in `~/.gemini/antigravity-cli/settings.json` until you trust it, and review
  `/permissions`.

## Setup on the Windows laptop
1. Install Antigravity CLI from https://antigravity.google/docs and sign in with your Google account.
2. If you used Gemini CLI before: `agy plugin import gemini` copies its old settings over.
3. `cd` into the `poppyville-studio` folder and run `agy`.
4. Check it sees the project: `/skills` should list pv-session, pv-story, poppy-plan, poppy-review and poppy-test;
   `/agents` should list the three helpers.
5. Start with `/pv-session`, or: `read docs/claude-code-brief.md and do it step by step`.

## Use one assistant at a time
Two assistants working on the repository at once produce clashing branches and pull requests. Pick Claude Code or
Gemini for a task, let it finish and open its pull request, then switch.
