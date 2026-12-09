"""Script generator: builds a compact prompt, calls an LLM, then validates and repairs the result.

PROTOTYPE: the loop (prompt -> JSON -> validate -> repair) is tested with a fake LLM client; it has not
been run against the live API. The prompt carries only the characters, location and rules this episode
needs, to keep Claude prompts small (master instruction Part 10).
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any

from ..quality_control.report import Report
from ..quality_control.story_validator import validate_episode
from ..story_generator.llm import LLMClient
from ..story_generator.novelty import check_novelty
from ..story_generator.ideas import history_digest
from ..animation.spec import validate_animation_spec

SCHEMA_DOC = """\
Return ONE JSON object (no prose, no code fences) with these keys:
episode_id "PV-NNN", number int, title, slug, category (one of the allowed ids), age_group "2-8",
duration_seconds (30-60, target ~40), aspect_ratio "9:16", story_objective, summary, characters [ids],
location (location id), main_conflict, jokes [2-3 short strings], ending_type (snake_case label),
educational_topic (string or null), educational_claims [strings a human can fact-check; [] if no topic],
takeaway (string or null), opening_hook, safety_notes [strings; [] only if nothing hazardous appears],
music {overall: str, cues: [{at: seconds, cue: str}]}, ending,
scenes: [{scene_no, beat (hook|situation|incident|resolution|payoff, in that order; incident may repeat),
  start, end, location, transition_out, description,
  shots: [{shot_id "NNN-NN", start, end (seconds, contiguous), shot_type, camera, characters [ids], action,
    expressions {character_id: expression}, dialogue [{character, line, delivery}], sfx [strings], music,
    on_screen_text (optional list), animation_prompt (self-contained; refer to characters as @id, e.g. @sophie),\n    animation {mood, transition, camera {move}, actions [{character (optional), prop (optional), action, expression (optional), start, end}]}}]}]
Animation rules: every shot must include an animation object. Give each shot one clear primary physical action and a readable reaction. Use only the animation vocabulary in the system-provided catalogue; character actions must belong to the shot cast. Event times are seconds relative to the shot start and must fit within the shot duration. Props should move only when story-relevant. Use camera moves sparingly; prefer reaction cuts and follow-action for reveals.\nTiming rules: scenes and shots are contiguous from 0.0 to duration_seconds; each shot 1.2-6.0 s; hook ends by 3.5 s;
resolution starts after 55% of the runtime; last scene is the payoff.
Dialogue rules: short natural lines (max 9 words, fewer for young children); at most ~2.6 words per second of shot;
Max: at most 3 words; Charlie and Daisy never speak (use sounds). Grounded everyday life only: no magic or fantasy,
no villains, no mean humour, no unsafe behaviour for children to imitate.
"""


def build_script_prompt(brief: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any],
                        rules: dict[str, Any], history: list[dict[str, Any]]) -> tuple[str, str]:
    cast_ids = brief.get("characters") or list(bible["characters"])
    cast = {}
    for cid in cast_ids:
        c = bible["characters"][cid]
        cast[cid] = {
            "name": c["name"], "role": c["role"], "age": c["age"], "personality": c["personality"],
            "movement_style": c["movement_style"], "expressions": c["expressions"],
            "max_words_per_line": c["dialogue_rules"]["max_words_per_line"], "register": c["dialogue_rules"]["register"],
        }
    loc = locations.get(brief["location"], {})
    system = (
        "You are the head writer for Poppyville, an original children's 3D cartoon for YouTube Shorts (ages 2-8). "
        "Write a production-ready episode script as strict JSON. Entertainment first, learning woven in naturally. "
        "Every story is a complete, self-contained mini-story: hook (0-3 s), situation, main incident, resolution, "
        "emotional payoff. Write for visible performance: setup -> physical action -> facial reaction -> payoff. "
        "Avoid static talking-head shots and avoid making every character move simultaneously. Use the supported animation catalogue "
        "from src/poppyville/animation/catalog.json; never invent action names. Do not copy any existing characters, stories, songs or brands."
    )
    user = (
        f"Brief:\n{json.dumps(brief, indent=2)}\n\n"
        f"Cast (locked; do not change names, roles or personalities):\n{json.dumps(cast, indent=2)}\n\n"
        f"Location '{brief['location']}': {loc.get('name')} - {'; '.join(loc.get('anchors', []))}\n\n"
        f"Allowed categories: {', '.join(rules['category_allocation'])}\n"
        f"Allowed locations: {', '.join(locations)}\n\n"
        f"Recent episodes (do not repeat their conflicts, jokes, endings or location/cast combinations):\n"
        f"{history_digest(history)}\n\n{SCHEMA_DOC}"
    )
    return system, user


def extract_json_object(text: str) -> dict[str, Any]:
    text = text.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)```", text, flags=re.S)
    if fence:
        text = fence.group(1).strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("no JSON object found in LLM response")
    return json.loads(text[start:end + 1])


@dataclass
class ScriptResult:
    episode: dict[str, Any] | None
    report: Report | None
    attempts: int
    ok: bool
    error: str | None = None


def generate_script(llm: LLMClient, brief: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any],
                    rules: dict[str, Any], history: list[dict[str, Any]], max_repairs: int = 2) -> ScriptResult:
    """Generate a script, validate it, and ask the LLM to repair any errors (up to max_repairs times)."""
    system, user = build_script_prompt(brief, bible, locations, rules, history)
    prompt = user
    last_ep: dict[str, Any] | None = None
    last_rep: Report | None = None
    for attempt in range(1, max_repairs + 2):
        raw = llm.complete(system, prompt, max_tokens=12000)
        try:
            ep = extract_json_object(raw)
        except (ValueError, json.JSONDecodeError) as exc:
            prompt = f"{user}\n\nYour previous reply was not valid JSON ({exc}). Return the corrected JSON object only."
            last_ep, last_rep = None, None
            continue
        rep = validate_episode(ep, bible, locations, rules)
        for issue in validate_animation_spec(ep):
            rep.add(issue.severity, "animation_spec", issue.message, issue.path)
        for issue in check_novelty(ep, history, rules).issues:
            rep.add(issue.severity, issue.code, issue.message, issue.where)
        last_ep, last_rep = ep, rep
        if rep.ok:
            return ScriptResult(ep, rep, attempt, True)
        fixes = "\n".join(f"- {i.code} [{i.where}]: {i.message}" for i in rep.errors)
        prompt = (f"{user}\n\nYour previous script had these validation errors. Fix ALL of them and return the "
                  f"complete corrected JSON object only:\n{fixes}\n\nPrevious script:\n{json.dumps(ep)}")
    return ScriptResult(last_ep, last_rep, max_repairs + 1, False,
                        error="script still failing validation after repairs" if last_ep else "no valid JSON returned")
