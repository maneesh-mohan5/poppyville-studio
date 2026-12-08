"""Story validator: checks an episode script (JSON) against the series rules.

WORKING - covered by tests/test_story_validator.py. It checks structure, timing, cast, dialogue limits,
child-safety word lists and the 'grounded everyday life' rule. It cannot judge whether a joke is funny or a
lesson is accurate; those are flagged for human review (see safety_notes and educational_claims).
"""
from __future__ import annotations

import re
from typing import Any

from .report import Report

WORD_RE = re.compile(r"[A-Za-z0-9']+")
TOKEN_RE = re.compile(r"@([a-z_]+)")
EPS = 1e-6

REQUIRED_TOP_NONEMPTY = [
    "episode_id", "number", "title", "category", "age_group", "duration_seconds", "aspect_ratio",
    "story_objective", "characters", "location", "opening_hook", "main_conflict", "jokes",
    "ending_type", "music", "ending", "scenes",
]
REQUIRED_TOP_PRESENT = ["educational_topic", "educational_claims", "takeaway", "safety_notes"]
REQUIRED_SHOT_FIELDS = ["shot_id", "start", "end", "shot_type", "camera", "characters", "action",
                        "expressions", "dialogue", "sfx", "music", "animation_prompt"]


def count_words(text: str) -> int:
    return len(WORD_RE.findall(text))


def _phrase_in(text: str, phrase: str) -> bool:
    return re.search(r"\b" + re.escape(phrase) + r"\b", text, flags=re.IGNORECASE) is not None


def _close(a: float, b: float) -> bool:
    return abs(a - b) < EPS


def _iter_shots(ep: dict[str, Any]):
    for sc in ep.get("scenes", []):
        for sh in sc.get("shots", []):
            yield sc, sh


def validate_episode(ep: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any],
                     rules: dict[str, Any]) -> Report:
    rep = Report(subject=str(ep.get("episode_id", "<unknown>")))
    chars = bible["characters"]

    # ---- 1. required top-level fields -------------------------------------------------
    for key in REQUIRED_TOP_NONEMPTY:
        if key not in ep or ep[key] in (None, "", [], {}):
            rep.error("E_MISSING_FIELD", f"required field '{key}' is missing or empty", key)
    for key in REQUIRED_TOP_PRESENT:
        if key not in ep:
            rep.error("E_MISSING_FIELD", f"field '{key}' must be present (use null or [] if not applicable)", key)
    if not ep.get("scenes"):
        return rep  # nothing more can be checked

    # ---- 2. category, format, duration -----------------------------------------------
    if ep.get("category") not in rules["category_allocation"] and ep.get("category") not in rules.get("special_categories", {}):
        rep.error("E_CATEGORY", f"unknown category '{ep.get('category')}'", "category")
    if ep.get("aspect_ratio") != "9:16":
        rep.error("E_ASPECT", "aspect_ratio must be '9:16' (vertical Shorts)", "aspect_ratio")
    dur = ep.get("duration_seconds")
    dmin, dmax = rules["duration"]["min_seconds"], rules["duration"]["max_seconds"]
    if not isinstance(dur, (int, float)) or not (dmin <= dur <= dmax):
        rep.error("E_DURATION_RANGE", f"duration must be {dmin}-{dmax} seconds (got {dur})", "duration_seconds")
        dur = dur if isinstance(dur, (int, float)) else 0

    # ---- 3. cast and location -----------------------------------------------------------
    cast = ep.get("characters", [])
    for cid in cast:
        if cid not in chars:
            rep.error("E_CHARACTER_UNKNOWN", f"'{cid}' is not one of the seven approved characters", "characters")
    if ep.get("location") not in locations:
        rep.error("E_LOCATION_UNKNOWN", f"location '{ep.get('location')}' is not in bible/locations.json", "location")

    # ---- 4. timing and structure -------------------------------------------------------
    scenes = ep["scenes"]
    if not _close(scenes[0].get("start", -1), 0.0):
        rep.error("E_TIMING", "first scene must start at 0.0", "scenes[0]")
    for a, b in zip(scenes, scenes[1:]):
        if not _close(a.get("end", -1), b.get("start", -2)):
            rep.error("E_TIMING", f"scene {a.get('scene_no')} end {a.get('end')} != scene {b.get('scene_no')} start {b.get('start')}", "scenes")
    if dur and not _close(scenes[-1].get("end", -1), float(dur)):
        rep.error("E_TIMING", f"last scene ends at {scenes[-1].get('end')} but duration_seconds is {dur}", "scenes")

    beats = [s.get("beat") for s in scenes]
    required = rules["required_beats"]
    if beats[0] != "hook":
        rep.error("E_STRUCTURE", "first scene beat must be 'hook'", "scenes[0]")
    if beats[-1] != "payoff":
        rep.error("E_STRUCTURE", "last scene beat must be 'payoff' (emotional payoff)", "scenes[-1]")
    for b in required:
        if b not in beats:
            rep.error("E_STRUCTURE", f"missing story beat '{b}'", "scenes")
    order = [required.index(b) for b in beats if b in required]
    if order != sorted(order):
        rep.error("E_STRUCTURE", f"beats out of order: {beats}", "scenes")
    if beats[0] == "hook" and scenes[0].get("end", 99) > rules["hook"]["must_end_by_seconds"] + EPS:
        rep.error("E_HOOK", f"hook must end by {rules['hook']['must_end_by_seconds']}s (ends {scenes[0].get('end')})", "scenes[0]")
    if "resolution" in beats and dur:
        start_res = scenes[beats.index("resolution")].get("start", 0)
        if start_res / dur < rules["resolution_not_before_fraction"] - EPS:
            rep.warn("W_PACING", f"resolution starts at {start_res}s ({start_res/dur:.0%} of runtime); incident may be too short", "scenes")

    for sc in scenes:
        sno = sc.get("scene_no")
        if sc.get("location") not in locations:
            rep.error("E_LOCATION_UNKNOWN", f"scene {sno} location '{sc.get('location')}' unknown", f"scene {sno}")
        shots = sc.get("shots") or []
        if not shots:
            rep.error("E_MISSING_FIELD", f"scene {sno} has no shots", f"scene {sno}")
            continue
        if not _close(shots[0].get("start", -1), sc.get("start", -2)):
            rep.error("E_TIMING", f"first shot of scene {sno} must start at the scene start", f"scene {sno}")
        for a, b in zip(shots, shots[1:]):
            if not _close(a.get("end", -1), b.get("start", -2)):
                rep.error("E_TIMING", f"shot {a.get('shot_id')} end != shot {b.get('shot_id')} start", f"scene {sno}")
        if not _close(shots[-1].get("end", -1), sc.get("end", -2)):
            rep.error("E_TIMING", f"last shot of scene {sno} must end at the scene end", f"scene {sno}")

    # ---- 5. per-shot checks --------------------------------------------------------------
    seen_ids: set[str] = set()
    shot_chars: set[str] = set()
    min_s, max_s = rules["shots"]["min_seconds"], rules["shots"]["max_seconds"]
    dlg = rules["dialogue"]
    hazards_found: list[str] = []
    for sc, sh in _iter_shots(ep):
        sid = str(sh.get("shot_id", "?"))
        for f in REQUIRED_SHOT_FIELDS:
            if f not in sh or (f not in ("dialogue",) and sh[f] in (None, "", [], {})):
                if f == "sfx" and f in sh:
                    rep.warn("W_NO_SFX", "shot has no sound effects listed", sid)
                elif f == "characters" and f in sh:
                    rep.error("E_MISSING_FIELD", "shot lists no characters", sid)
                else:
                    rep.error("E_MISSING_FIELD", f"shot is missing '{f}'", sid)
        if sid in seen_ids:
            rep.error("E_DUP_ID", f"duplicate shot_id {sid}", sid)
        seen_ids.add(sid)

        start, end = sh.get("start"), sh.get("end")
        if isinstance(start, (int, float)) and isinstance(end, (int, float)):
            d = end - start
            if d > max_s + EPS:
                rep.error("E_SHOT_LONG", f"shot is {d:.1f}s; max is {max_s}s (video models drift on long takes)", sid)
            elif d < min_s - EPS:
                rep.warn("W_SHOT_SHORT", f"shot is {d:.1f}s; under {min_s}s may feel rushed", sid)
        else:
            d = 0.0

        sc_chars = sh.get("characters", [])
        for cid in sc_chars:
            shot_chars.add(cid)
            if cid not in chars:
                rep.error("E_CHARACTER_UNKNOWN", f"'{cid}' unknown", sid)
            elif cid not in cast:
                rep.error("E_CAST_MISMATCH", f"'{cid}' appears in shot but not in the episode cast list", sid)

        # expressions: every on-screen character should have one
        expr = sh.get("expressions", {}) or {}
        for cid in sc_chars:
            if cid not in expr:
                rep.warn("W_EXPRESSION", f"no facial expression given for '{cid}'", sid)

        # prompt tokens
        prompt = sh.get("animation_prompt", "")
        tokens = set(TOKEN_RE.findall(prompt))
        for t in tokens:
            if t not in chars:
                rep.error("E_PROMPT_TOKEN", f"animation_prompt references unknown character '@{t}'", sid)
        for cid in sc_chars:
            if cid in chars and cid not in tokens:
                rep.warn("W_PROMPT_TOKEN", f"'{cid}' is in the shot but not referenced as @{cid} in animation_prompt", sid)

        # dialogue
        words_in_shot = 0
        for line in sh.get("dialogue", []) or []:
            who, text = line.get("character"), line.get("line", "")
            n = count_words(text)
            words_in_shot += n
            if who not in chars:
                rep.error("E_CHARACTER_UNKNOWN", f"speaker '{who}' unknown", sid)
                continue
            if who not in sc_chars:
                rep.warn("W_OFFSCREEN_SPEAKER", f"'{who}' speaks but is not in the shot's character list", sid)
            limit = chars[who].get("dialogue_rules", {}).get("max_words_per_line", dlg["max_words_per_line"])
            limit = min(limit, dlg["max_words_per_line"])
            if limit == 0:
                rep.error("E_ANIMAL_SPEECH", f"{who} is an animal and must not speak (use sounds)", sid)
            elif n > limit:
                code = "E_TODDLER_COMPLEXITY" if who == "max" else "E_DIALOGUE_LONG"
                rep.error(code, f"{who}'s line has {n} words (limit {limit}): '{text}'", sid)
        if d > 0 and words_in_shot:
            wps = words_in_shot / d
            if wps > dlg["words_per_second_error"]:
                rep.error("E_DIALOGUE_SPEED", f"{words_in_shot} words in {d:.1f}s ({wps:.1f}/s) is too fast for ages 2-8", sid)
            elif wps > dlg["words_per_second_warn"]:
                rep.warn("W_DIALOGUE_SPEED", f"{words_in_shot} words in {d:.1f}s ({wps:.1f}/s) is brisk", sid)

        # hazards in the visual description
        visual = " ".join([sh.get("action", ""), sh.get("animation_prompt", "")])
        for hw in rules["hazard_words"]:
            if _phrase_in(visual, hw):
                hazards_found.append(f"{sid}:{hw}")

    for cid in cast:
        if cid in chars and cid not in shot_chars:
            rep.warn("W_CAST_UNUSED", f"'{cid}' is listed in the cast but never appears in a shot", "characters")

    # ---- 6. language and safety ------------------------------------------------------------
    texts: list[tuple[str, str]] = [("title", ep.get("title", "")), ("summary", ep.get("summary", ""))]
    for sc, sh in _iter_shots(ep):
        sid = str(sh.get("shot_id", "?"))
        texts.append((sid, sh.get("action", "")))
        texts.append((sid, sh.get("animation_prompt", "")))
        for line in sh.get("dialogue", []) or []:
            texts.append((sid, line.get("line", "")))
    for sc in scenes:
        texts.append((f"scene {sc.get('scene_no')}", sc.get("description", "")))
    for where, text in texts:
        for w in rules["banned_words"]:
            if _phrase_in(text, w):
                rep.error("E_BANNED_WORD", f"inappropriate word/phrase '{w}'", where)
        for w in rules["fantasy_words"]:
            if _phrase_in(text, w):
                rep.error("E_FANTASY", f"'{w}': Poppyville is grounded everyday life, with no magic or fantasy", where)

    if hazards_found and not ep.get("safety_notes"):
        rep.error("E_SAFETY_NOTES", f"hazard words present ({', '.join(hazards_found[:6])}) but 'safety_notes' is empty", "safety_notes")
    elif hazards_found:
        rep.warn("W_SAFETY_REVIEW", f"hazard words in {len(hazards_found)} places; a human must review these shots for safe behaviour: "
                 + ", ".join(hazards_found), "safety_notes")

    if ep.get("educational_topic") and not ep.get("educational_claims"):
        rep.error("E_EDU_CLAIMS", "an educational topic needs 'educational_claims' that a human can fact-check", "educational_claims")

    # ---- 7. music ----------------------------------------------------------------------------
    music = ep.get("music") or {}
    if isinstance(music, dict) and (not music.get("overall") or not music.get("cues")):
        rep.error("E_MUSIC", "music needs an 'overall' brief and at least one cue", "music")

    return rep
