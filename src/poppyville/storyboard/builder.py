"""Storyboard generator: turns an episode script into per-shot generation specs.

WORKING (deterministic, tested). For each shot it expands the @character tokens in the script's animation
prompt into the locked character descriptions, adds the series style block, location anchors, camera and
negative prompt, lists the reference images each character needs, and groups shots into provider-sized clips.
It flags two real production risks up front: shots that need more character reference images than a video
model accepts, and reference images that have not been created yet.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ..paths import repo_root

TOKEN_RE = re.compile(r"@([a-z_]+)")
EPS = 1e-6


def expand_prompt_tokens(text: str, bible: dict[str, Any], introduced: set[str]) -> str:
    """Replace @id with the full locked description on first mention, then just the name."""
    def repl(m: re.Match[str]) -> str:
        cid = m.group(1)
        char = bible["characters"].get(cid)
        if not char:
            return m.group(0)
        if cid in introduced:
            return char["name"]
        introduced.add(cid)
        return char["prompt_tag"]
    return TOKEN_RE.sub(repl, text)


def build_shot_prompt(shot: dict[str, Any], scene: dict[str, Any], bible: dict[str, Any],
                      locations: dict[str, Any]) -> str:
    introduced: set[str] = set()
    action = expand_prompt_tokens(shot["animation_prompt"], bible, introduced)
    loc = locations.get(scene["location"], {})
    anchors = "; ".join(loc.get("anchors", [])[:4])
    extra = [bible["characters"][c]["prompt_tag"] for c in shot["characters"]
             if c in bible["characters"] and c not in introduced]
    parts = [
        f"{bible['style_block']}.",
        f"Location: {loc.get('name', scene['location'])} ({anchors}).",
        f"Shot: {shot['shot_type']}. Camera: {shot['camera']}.",
        f"Action: {action}",
    ]
    if extra:
        parts.append("Also in frame: " + "; ".join(extra) + ".")
    expr = "; ".join(f"{bible['characters'].get(k, {}).get('name', k)}: {v}" for k, v in shot["expressions"].items())
    parts.append(f"Expressions: {expr}.")
    parts.append(f"Duration {shot['end'] - shot['start']:.1f} seconds. Vertical 9:16.")
    return " ".join(parts)


def group_into_clips(shots: list[dict[str, Any]], max_seconds: float,
                     max_shots: int | None = None) -> list[dict[str, Any]]:
    """Greedily pack consecutive shots of the same scene into clips of at most max_seconds
    (and at most max_shots shots, e.g. a multi-shot model's per-generation shot limit)."""
    clips: list[dict[str, Any]] = []
    cur: dict[str, Any] | None = None
    for sh in shots:
        d = sh["duration"]
        if (cur and cur["scene_no"] == sh["scene_no"] and cur["duration"] + d <= max_seconds + EPS
                and (max_shots is None or len(cur["shot_ids"]) < max_shots)):
            cur["shot_ids"].append(sh["shot_id"])
            cur["end"] = sh["end"]
            cur["duration"] = round(cur["duration"] + d, 3)
            for c in sh["characters"]:
                if c not in cur["characters"]:
                    cur["characters"].append(c)
        else:
            cur = {"scene_no": sh["scene_no"], "shot_ids": [sh["shot_id"]], "start": sh["start"], "end": sh["end"],
                   "duration": d, "characters": list(sh["characters"])}
            clips.append(cur)
    for i, c in enumerate(clips, 1):
        c["clip_id"] = f"C{i:02d}"
        c["reference_slots_needed"] = len(c["characters"])
    return clips


def build_storyboard(ep: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any],
                     max_clip_seconds: float = 8.0, max_reference_slots: int = 3,
                     root: Path | None = None) -> dict[str, Any]:
    base = root or repo_root()
    shots: list[dict[str, Any]] = []
    missing: set[str] = set()
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            refs: dict[str, list[str]] = {}
            for cid in sh["characters"]:
                assets = bible["characters"][cid]["reference_assets"]
                refs[cid] = [assets["front"], assets["three_quarter"]]
                for p in refs[cid]:
                    if not (base / p).exists():
                        missing.add(p)
            warnings: list[str] = []
            if len(sh["characters"]) > max_reference_slots:
                warnings.append(
                    f"needs {len(sh['characters'])} character references (limit {max_reference_slots}); split the shot, "
                    f"use a model with more reference slots, or composite")
            shots.append({
                "shot_id": sh["shot_id"], "scene_no": sc["scene_no"], "beat": sc["beat"],
                "start": sh["start"], "end": sh["end"], "duration": round(sh["end"] - sh["start"], 3),
                "shot_type": sh["shot_type"], "camera": sh["camera"], "location": sc["location"],
                "characters": sh["characters"], "reference_slots_needed": len(sh["characters"]),
                "reference_images": refs,
                "prompt": build_shot_prompt(sh, sc, bible, locations),
                "negative_prompt": bible["negative_block"],
                "dialogue": sh["dialogue"], "sfx": sh["sfx"], "music": sh["music"],
                "on_screen_text": sh.get("on_screen_text", []),
                "warnings": warnings,
            })
    clips = group_into_clips(shots, max_clip_seconds)
    over = [s["shot_id"] for s in shots if s["warnings"]]
    return {
        "episode_id": ep["episode_id"], "title": ep["title"], "aspect_ratio": ep["aspect_ratio"],
        "fps": 24, "target_resolution": "1080x1920",
        "max_clip_seconds": max_clip_seconds, "max_reference_slots": max_reference_slots,
        "summary": {
            "shots": len(shots), "clips": len(clips),
            "total_shot_seconds": round(sum(s["duration"] for s in shots), 3),
            "max_characters_in_one_shot": max(s["reference_slots_needed"] for s in shots),
            "shots_over_reference_limit": over,
            "missing_reference_images": sorted(missing),
        },
        "shots": shots, "clips": clips,
    }


def render_storyboard_markdown(sb: dict[str, Any]) -> str:
    s = sb["summary"]
    out = [f"# Storyboard — {sb['episode_id']} {sb['title']}", "",
           f"Generated automatically from the script. {s['shots']} shots, {s['clips']} clips "
           f"(max {sb['max_clip_seconds']}s each), {s['total_shot_seconds']}s total, {sb['target_resolution']} at {sb['fps']} fps.", ""]
    if s["shots_over_reference_limit"]:
        out += [f"**Reference-limit warnings ({sb['max_reference_slots']} character images per generation):** "
                + ", ".join(s["shots_over_reference_limit"]), ""]
    if s["missing_reference_images"]:
        out += [f"**{len(s['missing_reference_images'])} character reference images do not exist yet** "
                f"(create the reference sheets before any generation).", ""]
    out += ["## Clips", "", "| Clip | Scene | Time | Shots | Characters |", "|---|---|---|---|---|"]
    for c in sb["clips"]:
        out.append(f"| {c['clip_id']} | {c['scene_no']} | {c['start']:.1f}–{c['end']:.1f}s ({c['duration']:.1f}s) | "
                   f"{', '.join(c['shot_ids'])} | {', '.join(c['characters'])} |")
    out += ["", "## Shots"]
    for sh in sb["shots"]:
        out += ["", f"### {sh['shot_id']} — {sh['beat']} — {sh['start']:.1f}–{sh['end']:.1f}s — {sh['shot_type']}",
                f"- **Characters ({sh['reference_slots_needed']}):** {', '.join(sh['characters'])}",
                f"- **Camera:** {sh['camera']}"]
        if sh["dialogue"]:
            out.append("- **Dialogue:** " + " / ".join(f"{d['character']}: \"{d['line']}\"" for d in sh["dialogue"]))
        out.append(f"- **SFX:** {', '.join(sh['sfx'])}")
        for w in sh["warnings"]:
            out.append(f"- **Warning:** {w}")
        out.append(f"- **Generation prompt:** {sh['prompt']}")
    out += ["", "## Negative prompt (all shots)", "", sb["shots"][0]["negative_prompt"], ""]
    return "\n".join(out)
