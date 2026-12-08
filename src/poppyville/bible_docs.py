"""Render the human-readable character bible from bible/character-bible.json (single source of truth)."""
from __future__ import annotations

from typing import Any

ORDER = ["oliver", "emma", "sophie", "leo", "max", "charlie", "daisy"]


def _list(items: list[str]) -> str:
    return ", ".join(items)


def render_character_bible_md(bible: dict[str, Any]) -> str:
    chars = bible["characters"]
    out: list[str] = [
        "# Poppyville Character Bible",
        "",
        f"_Version {bible['version']}. Generated from `bible/character-bible.json`; edit the JSON, then run "
        "`python -m poppyville render-bible`._",
        "",
        f"**Status:** {bible['status']}",
        "",
        f"**Locked fields (owner-defined, never changed without permission):** {_list(bible['locked_fields'])}.",
        "",
        "## Look-and-feel rules shared by every character",
        "",
        f"- **Style block (added to every animation prompt):** {bible['style_block']}",
        f"- **Negative block (added to every animation prompt):** {bible['negative_block']}",
        f"- **Colour coding:** {bible['colour_coding']}",
        f"- **Forms of address:** {bible['forms_of_address']}",
        "- **Palette:** " + ", ".join(f"{k.replace('_', ' ')} `{v}`" for k, v in bible["palette"].items()),
        "",
        "### Relative heights (Oliver = 100)",
        "",
        "| Character | Height | Dialogue limit (words per line) |",
        "|---|---|---|",
    ]
    for cid in ORDER:
        c = chars[cid]
        out.append(f"| {c['name']} | {c.get('relative_height_pct', '-')} | {c['dialogue_rules']['max_words_per_line'] or 'no speech'} |")
    for cid in ORDER:
        c = chars[cid]
        age = f", age {c['age']}" if c.get("age") else ""
        occ = f", {c['occupation']}" if c.get("occupation") else ""
        out += ["", f"## {c['name']} - {c['role']}{age}{occ}", "",
                f"**Personality (locked):** {_list(c['personality'])}.", "",
                f"- **Proportions:** {c['proportions']}",
                f"- **Face:** {c['face']}",
                f"- **Eyes:** {c['eyes']}",
                f"- **Hair / coat:** {c['hair']}"]
        if c.get("skin") and c["skin"] != "n/a":
            out.append(f"- **Skin:** {c['skin']}")
        if c.get("distinguishing"):
            out.append(f"- **Key identifier (silhouette/face):** {c['distinguishing']}")
        if c.get("footwear"):
            out.append(f"- **Footwear:** {c['footwear']}")
        if c.get("accessories"):
            out.append(f"- **Accessories:** {c['accessories'] if isinstance(c['accessories'], str) else _list(c['accessories'])}")
        if c.get("family_role_notes"):
            out.append(f"- **Role in the family:** {c['family_role_notes']}")
        out.append(f"- **Signature outfit:** {c['outfit']['signature']}")
        for k, v in c["outfit"].get("alternates", {}).items():
            out.append(f"  - _{k.replace('_', ' ')}:_ {v}")
        out += [f"- **Voice:** {c['voice']['type']} (pace: {c['voice']['pace']}; pitch: {c['voice']['pitch']}). {c['voice']['notes']}",
                f"- **Movement:** {c['movement_style']}",
                f"- **Expression set:** {_list(c['expressions'])}",
                f"- **Dialogue style:** {c['dialogue_rules']['register']}",
                f"- **Prompt tag (used for consistency):** `{c['prompt_tag']}`"]
        refs = c.get("reference_assets", {})
        if refs:
            out.append("- **Reference sheets (not yet created):** " + ", ".join(f"`{p}`" for p in refs.values() if isinstance(p, str)))
    out += ["", "## Supporting cast (PROPOSED, not yet designed or approved)", "",
            "| Name | Role | Note |", "|---|---|---|"]
    for s in bible.get("supporting_cast_PROPOSED", []):
        out.append(f"| {s['name']} | {s['role']} | {s['note']} |")
    out += ["", "Supporting characters must not appear in a script until the owner approves their name and role and a "
                "reference sheet exists.", ""]
    return "\n".join(out)


NEIGHBOURHOOD_INTRO = """# Poppyville Neighbourhood Guide

_Generated from `bible/locations.json` plus this introduction. Edit the JSON, then run
`python -m poppyville render-bible`._

## What Poppyville is

Poppyville is a modern, comfortable and friendly residential neighbourhood. It is neither a rural village nor a crowded
metropolis. Indian and international everyday life sit side by side: family meals, school routines, festivals, grocery
trips, birthday parties and children's games. The goal is a world that feels familiar to children from many backgrounds.

**Rules of the world (from the owner's brief):**

- Everything is grounded in everyday life. No magical kingdom, supernatural powers, fantasy creatures or fantasy settings.
- Do not exaggerate cultural differences or create stereotypes. Variety shows up in food, clothing, festivals and games as
  ordinary parts of life, never as a lesson about "other cultures".
- The house must be instantly recognisable from episode to episode (same colours, same shape, same layout).
- No real brands, real schools or real products appear on screen.
- Adults supervise anything with risk (stove, knives, roads, water, tools); see `bible/child-safety-rules.md`.

## Supporting residents (PROPOSED names, not yet designed or approved by the owner)

| Resident | Where they live in the world |
|---|---|
| Ms. Meera, Sophie's teacher | Classroom |
| Zoya, Sophie's classmate | Classroom, playground |
| Leo's friend (name to be decided by the owner) | Playground, park |
| Auntie Rosa, neighbour and gardener | Neighbours' houses (yellow door, flower balcony) |
| Mr. Tan, neighbour and flute player | Neighbours' houses, park |
| Mr. Dev, grocer | Grocery shop |
| Mrs. Okafor, baker | Bakery |

## Locations

Each location has a stable id (used in scripts and the validator), fixed visual anchors that appear in every shot set
there, and notes. Anchors are copied into animation prompts so the place looks the same every time.
"""


def render_neighbourhood_md(locations: dict[str, Any]) -> str:
    out = [NEIGHBOURHOOD_INTRO]
    for lid, loc in locations.items():
        out += [f"### {loc['name']} (`{lid}`, {loc['kind']})", ""]
        out += [f"- {a}" for a in loc["anchors"]]
        if loc.get("notes"):
            out.append(f"- **Note:** {loc['notes']}")
        out.append("")
    return "\n".join(out)
