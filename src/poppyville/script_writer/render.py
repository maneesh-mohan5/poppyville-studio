"""Render an episode script (JSON, the source of truth) as a readable production script in Markdown.

WORKING - covered by tests/test_script_writer.py.
"""
from __future__ import annotations

from typing import Any


def _names(ids: list[str], bible: dict[str, Any]) -> str:
    return ", ".join(bible["characters"][i]["name"] if i in bible["characters"] else i for i in ids)


def _fmt(t: float) -> str:
    return f"{t:.1f}s"


def render_markdown(ep: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any],
                    category_labels: dict[str, str] | None = None) -> str:
    cat = (category_labels or {}).get(ep["category"], ep["category"])
    loc = locations.get(ep["location"], {}).get("name", ep["location"])
    out: list[str] = []
    out.append(f"# Episode {ep['number']:03d} — {ep['title']}")
    out.append("")
    out.append("_Generated from the episode JSON (the source of truth). Edit the JSON, then re-render._")
    out.append("")
    out.append("| Field | Value |")
    out.append("|---|---|")
    rows = [
        ("Episode ID", ep["episode_id"]),
        ("Episode number", f"{ep['number']:03d}"),
        ("Title", ep["title"]),
        ("Content category", cat),
        ("Target age group", ep["age_group"]),
        ("Duration", f"~{ep['duration_seconds']} seconds ({ep['aspect_ratio']} vertical)"),
        ("Story objective", ep["story_objective"]),
        ("Characters appearing", _names(ep["characters"], bible)),
        ("Location", loc),
        ("Opening hook (0-3 s)", ep["opening_hook"]),
        ("Main conflict", ep["main_conflict"]),
        ("Educational topic", ep.get("educational_topic") or "None (entertainment first)"),
        ("Takeaway", ep.get("takeaway") or "None"),
        ("Ending", ep["ending"]),
    ]
    for k, v in rows:
        out.append(f"| {k} | {str(v).replace('|', '/')} |")
    out.append("")
    out.append("## Summary")
    out.append(ep.get("summary", ""))
    out.append("")
    if ep.get("educational_claims"):
        out.append("## Educational claims (a human must fact-check these)")
        out.extend(f"- {c}" for c in ep["educational_claims"])
        out.append("")
    out.append("## Child-safety notes")
    out.extend(f"- {n}" for n in (ep.get("safety_notes") or ["None required."]))
    out.append("")
    out.append("## Background music instructions")
    out.append(ep["music"]["overall"])
    out.append("")
    out.append("| At | Cue |")
    out.append("|---|---|")
    for c in ep["music"]["cues"]:
        out.append(f"| {_fmt(c['at'])} | {c['cue']} |")
    out.append("")
    out.append("## Scene-by-scene breakdown")
    for sc in ep["scenes"]:
        sloc = locations.get(sc["location"], {}).get("name", sc["location"])
        out.append("")
        out.append(f"### Scene {sc['scene_no']} — {sc['beat'].title()} ({_fmt(sc['start'])}–{_fmt(sc['end'])}) — {sloc}")
        out.append(sc["description"])
        for sh in sc["shots"]:
            out.append("")
            out.append(f"#### Shot {sh['shot_id']} ({_fmt(sh['start'])}–{_fmt(sh['end'])}): {sh['shot_type']}")
            out.append(f"- **Camera:** {sh['camera']}")
            out.append(f"- **Characters:** {_names(sh['characters'], bible)}")
            out.append(f"- **Action:** {sh['action']}")
            expr = "; ".join(f"{bible['characters'].get(k, {}).get('name', k)}: {v}" for k, v in sh["expressions"].items())
            out.append(f"- **Facial expressions:** {expr}")
            if sh["dialogue"]:
                out.append("- **Dialogue:**")
                for d in sh["dialogue"]:
                    nm = bible["characters"].get(d["character"], {}).get("name", d["character"])
                    out.append(f"  - **{nm}** ({d['delivery']}): \"{d['line']}\"")
            else:
                out.append("- **Dialogue:** none")
            out.append(f"- **Sound effects:** {', '.join(sh['sfx'])}")
            out.append(f"- **Music:** {sh['music']}")
            if sh.get("on_screen_text"):
                out.append(f"- **On-screen text:** {', '.join(sh['on_screen_text'])}")
            out.append(f"- **Animation prompt:** {sh['animation_prompt']}")
        out.append("")
        out.append(f"_Transition out: {sc.get('transition_out', 'cut')}_")
    out.append("")
    out.append("## Ending")
    out.append(ep["ending"])
    out.append("")
    return "\n".join(out)
