"""Render a story script (JSON, the source of truth) as a readable Markdown script for owner review.

WORKING - covered by tests/test_story_validator.py.
"""
from __future__ import annotations

from typing import Any


def _fmt(t: float) -> str:
    return f"{float(t):.1f}s"


def _cell(v: Any) -> str:
    return str(v).replace("|", "/").replace("\n", " ")


def render_markdown(ep: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any],
                    category_labels: dict[str, str] | None = None) -> str:
    chars = bible["characters"]
    cast = ep.get("story_cast") or {}

    def who(cid: str) -> str:
        plays = (cast.get(cid) or {}).get("plays")
        return f"{chars.get(cid, {}).get('name', cid)}" + (f" ({plays})" if plays else "")

    out = [f"# {ep['title']}", "",
           f"_Internal ID {ep['episode_id']} (never shown to viewers). Generated from the JSON; edit the JSON, then re-render._", "",
           "| Field | Value |", "|---|---|"]
    rows = [("Category", (category_labels or {}).get(ep["category"], ep["category"])),
            ("Structure", ep.get("structure")), ("Format", f"{ep.get('format')} · {ep['duration_seconds']} s · {ep['aspect_ratio']}"),
            ("Topic", ep.get("topic")), ("Hook", ep.get("hook_line")), ("Payoff", ep.get("payoff")),
            ("Main set", locations.get(ep["location"], {}).get("name", ep["location"]))]
    out += [f"| {k} | {_cell(v)} |" for k, v in rows]
    out += ["", "## Summary", ep.get("summary", ""), "", "## Who plays whom"]
    for cid, info in cast.items():
        extra = []
        if info.get("real_person"):
            extra.append("real person, " + ("living" if info.get("living") else "not living"))
        if info.get("costume"):
            extra.append("costume: " + info["costume"])
        out.append(f"- **{chars.get(cid, {}).get('name', cid)}** plays {info.get('plays')}" + (f" ({'; '.join(extra)})" if extra else ""))
    out += ["", "## Fact claims (owner checks each one against its source before approving)"]
    for c in ep.get("fact_claims") or []:
        out.append(f"- **{c.get('id')}** {c.get('claim')} — sources: {', '.join(c.get('source_ids') or [])}")
    out += ["", "## Sources"]
    for s in ep.get("sources") or []:
        out.append(f"- **{s.get('id')}** {s.get('publisher')}: [{s.get('title')}]({s.get('url')}) (accessed {s.get('accessed')})")
    out += ["", "## Safety notes"]
    out += [f"- {n}" for n in (ep.get("safety_notes") or ["None required."])]
    music = ep.get("music") or {}
    out += ["", "## Music", music.get("overall", ""), "", "| At | Cue |", "|---|---|"]
    out += [f"| {_fmt(c['at'])} | {_cell(c['cue'])} |" for c in music.get("cues", [])]
    out += ["", "## Scenes"]
    for sc in ep["scenes"]:
        sloc = locations.get(sc["location"], {}).get("name", sc["location"])
        out += ["", f"### {sc['scene_no']}. {sc['beat'].title()} ({_fmt(sc['start'])}–{_fmt(sc['end'])}) · {sloc}", sc.get("description", "")]
        for sh in sc["shots"]:
            out += ["", f"**Shot {sh['shot_id']}** ({_fmt(sh['start'])}–{_fmt(sh['end'])}) · {sh['shot_type']} · {sh['camera']}"]
            if sh.get("characters"):
                out.append(f"- On screen: {', '.join(who(c) for c in sh['characters'])}")
            out.append(f"- Action: {sh['action']}")
            for d in sh.get("dialogue") or []:
                out.append(f"- **{chars.get(d['character'], {}).get('name', d['character'])}:** \"{d['line']}\"")
            ost = sh.get("on_screen_text")
            if ost:
                out.append(f"- On-screen text: {', '.join(ost) if isinstance(ost, list) else ost}")
            if sh.get("sfx"):
                out.append(f"- Sound: {', '.join(sh['sfx'])}")
            out.append(f"- Animation: {sh['animation_prompt']}")
    out.append("")
    return "\n".join(out)
