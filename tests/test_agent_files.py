"""The Gemini (Antigravity CLI) copies must match the Claude Code originals."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("sync_agent_files", ROOT / "scripts/sync_agent_files.py")
sync_mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_mod)


def test_generated_files_are_in_sync():
    want = sync_mod.expected(ROOT)
    stale = [str(p.relative_to(ROOT)) for p, text in want.items()
             if not p.is_file() or p.read_text(encoding="utf-8") != text]
    assert not stale, f"run `python scripts/sync_agent_files.py`; out of date: {stale}"


def test_no_orphan_copies():
    want = set(sync_mod.expected(ROOT))
    extra = [p for d in ("skills", "agents") for p in (ROOT / ".agents" / d).rglob("*") if p.is_file() and p not in want]
    assert not extra, f"copies with no original: {extra}"


def test_agents_md_carries_the_hard_rules():
    text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    for rule in ("not_made_for_kids", "Never upload", "No paid API calls", "two sources", "approve"):
        assert rule in text


def test_agent_copies_drop_claude_only_keys():
    text = (ROOT / ".agents/agents/code-reviewer.md").read_text(encoding="utf-8")
    head = text.split("---")[1]
    assert "name: code-reviewer" in head and "model:" not in head and "tools:" not in head
    assert "read-only" in text
