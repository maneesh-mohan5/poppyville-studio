"""Prompt pack: the storyboard's generation prompts laid out for pasting into an AI video tool's website by hand.

WORKING. Free: it only formats text. It is the "owner pastes prompts" route in docs/animation-test-plan.md for when
no provider account or API key is set up. Clip IDs and file names match the assembly manifest, so the downloaded
clips drop straight into `python -m poppyville assemble`.
"""
from __future__ import annotations

import math
from typing import Any

MIN_TOOL_SECONDS = 5  # many tools generate 5 s at minimum; assembly trims each clip to its slot


def _clip_prompt(clip: dict[str, Any], shots: dict[str, dict[str, Any]]) -> str:
    if len(clip["shot_ids"]) == 1:
        return shots[clip["shot_ids"][0]]["prompt"]
    parts = [f"Multi-shot sequence, {clip['duration']:.1f} seconds, cuts between shots."]
    t = 0.0
    for sid in clip["shot_ids"]:
        sh = shots[sid]
        parts.append(f"Shot {sid} ({t:.1f}-{t + sh['duration']:.1f}s): {sh['prompt']}")
        t += sh["duration"]
    return "\n\n".join(parts)


def render_prompt_pack(ep: dict[str, Any], sb: dict[str, Any], bible: dict[str, Any], manifest: dict[str, Any]) -> str:
    eid = ep["episode_id"]
    shots = {s["shot_id"]: s for s in sb["shots"]}
    files = {c["clip_id"]: c["file"] for c in manifest["clips"]}
    cast = sorted({c for s in sb["shots"] for c in s["characters"]}, key=list(bible["characters"]).index)
    out = [
        f"# Prompt pack: {ep['title']} ({eid})", "",
        f"{len(sb['clips'])} clips, {sb['summary']['total_shot_seconds']} s in total, vertical 9:16. "
        "Generated from the storyboard; paste these into an AI video tool by hand.", "",
        "## How to use it", "",
        "1. Open your AI video tool's text-to-video page. Read its terms first: free tiers often add a watermark or "
        "forbid commercial use, which matters for a monetised channel.",
        "2. Settings for every clip: **aspect ratio 9:16 (vertical)**, the shortest length it offers that covers the "
        f"clip (usually {MIN_TOOL_SECONDS} s; extra seconds are trimmed automatically), **sound off** if there is a "
        "choice (voices and music are added later), highest free quality.",
        "3. Paste the clip's prompt. If the tool has a separate **negative prompt** box, paste the negative prompt "
        "below into it; otherwise add it to the end of the prompt as \"Avoid: ...\".",
        "4. Generate. If a character looks wrong (wrong hair, extra fingers, different outfit), generate again. "
        "Keep the best take.",
        f"5. Download it and save it with the exact file name shown, inside the project folder at `media/{eid}/clips/`.",
        "6. When every clip is saved, run:", "",
        "```",
        f"python -m poppyville assemble episodes/assembly/{manifest['script'].rsplit('/', 1)[-1].replace('.json', '')}-assembly.json --allow-placeholders",
        "```", "",
        "   `--allow-placeholders` lets you preview with clips or voices still missing (the result is a DRAFT). "
        "Leave it off for the finished video.", "",
        "**Don't ask the AI for on-screen numbers or words.** Video models garble text; on-screen text is added in editing.", "",
        "## Characters (keep these looks identical in every clip)", "",
    ]
    for cid in cast:
        out.append(f"- **{bible['characters'][cid]['name']}**: {bible['characters'][cid]['prompt_tag']}")
    out += ["", "## Negative prompt (same for every clip)", "", "```", sb["shots"][0]["negative_prompt"], "```", ""]
    out += ["## Clips", ""]
    for c in sb["clips"]:
        secs = max(MIN_TOOL_SECONDS, math.ceil(c["duration"]))
        names = ", ".join(bible["characters"][x]["name"] for x in c["characters"]) or "none"
        fname = files[c["clip_id"]].rsplit("/", 1)[-1]
        out += [f"### {c['clip_id']}: shot {', '.join(c['shot_ids'])}, {c['start']:.1f}-{c['end']:.1f}s "
                f"({c['duration']:.1f} s; generate {secs} s)", "",
                f"- **Save as:** `{fname}`  ",
                f"- **In shot:** {names}"]
        lines = [d for sid in c["shot_ids"] for d in shots[sid]["dialogue"]]
        if lines:
            said = " / ".join(f"{bible['characters'].get(d['character'], {}).get('name', d['character'])}: "
                              f"\"{d['line']}\"" for d in lines)
            out.append(f"- **Spoken in this clip (added later as voice):** {said}")
        text = [t for sid in c["shot_ids"] for t in shots[sid].get("on_screen_text", [])]
        if text:
            out.append(f"- **On-screen text (added in editing, not by the AI):** {' / '.join(text)}. If the prompt "
                       "mentions numbers or words appearing and they come out garbled, delete that phrase and generate again.")
        out += ["", "```", _clip_prompt(c, shots), "```", ""]
    out += ["## Checklist", ""]
    out += [f"- [ ] `{files[c['clip_id']].rsplit('/', 1)[-1]}`" for c in sb["clips"]]
    out.append("")
    return "\n".join(out)
