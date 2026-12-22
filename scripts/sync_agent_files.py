"""Mirror the Claude Code rules, skills and helper agents for Google Antigravity CLI (Gemini).

Claude Code reads CLAUDE.md and .claude/; Antigravity CLI reads AGENTS.md and .agents/. CLAUDE.md and .claude/
stay the source of truth: edit them, then run `python scripts/sync_agent_files.py`. The test suite fails if the
copies drift (tests/test_agent_files.py), so both assistants always follow the same rules.
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HEADER = ("<!-- Generated from CLAUDE.md by scripts/sync_agent_files.py for Antigravity CLI (Gemini). "
          "Do not edit here: edit CLAUDE.md and re-run the script. -->\n\n")
AGENT_HEADER = ("<!-- Generated from .claude/agents/{name}.md by scripts/sync_agent_files.py. "
                "Do not edit here. -->\n")


def _agent(text: str, name: str) -> str:
    """Keep name and description; drop Claude-only keys (model, tools) the other tool would misread."""
    m = re.match(r"---\n(.*?)\n---\n(.*)", text, flags=re.S)
    if not m:
        return AGENT_HEADER.format(name=name) + text
    keep = [l for l in m.group(1).splitlines() if l.split(":", 1)[0].strip() in ("name", "description")]
    body = m.group(2)
    note = ("\nWork read-only: read and search files, never edit them, unless the task explicitly says otherwise.\n"
            if "tools: Read, Grep, Glob" in m.group(1) else "")
    return "---\n" + "\n".join(keep) + "\n---\n" + AGENT_HEADER.format(name=name) + note + body


def expected(root: Path = ROOT) -> dict[Path, str]:
    """Every generated file and the text it must hold."""
    out = {root / "AGENTS.md": HEADER + (root / "CLAUDE.md").read_text(encoding="utf-8")}
    for skill in sorted((root / ".claude/skills").iterdir()):
        for f in sorted(p for p in skill.rglob("*") if p.is_file()):
            out[root / ".agents/skills" / skill.name / f.relative_to(skill)] = f.read_text(encoding="utf-8")
    for agent in sorted((root / ".claude/agents").glob("*.md")):
        out[root / ".agents/agents" / agent.name] = _agent(agent.read_text(encoding="utf-8"), agent.stem)
    return out


def sync(root: Path = ROOT) -> list[Path]:
    want = expected(root)
    for d in (root / ".agents/skills", root / ".agents/agents"):
        if d.exists():
            shutil.rmtree(d)
    for path, text in want.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return sorted(want)


if __name__ == "__main__":
    files = sync()
    print(f"synced {len(files)} files for Antigravity CLI:")
    for f in files:
        print("  " + str(f.relative_to(ROOT)))
    sys.exit(0)
