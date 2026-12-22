"""Script validator for narrated true-story and science shorts.

WORKING - covered by tests/test_story_validator.py. It checks structure, timing, cast, narration speed, the
hook, sources and fact claims, unsourced numbers, language and safety words. It cannot judge whether a fact is
true or a joke is funny: every claim is listed for the owner to check against its source before approval.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

from .report import Report

WORD_RE = re.compile(r"[A-Za-z0-9']+")
TOKEN_RE = re.compile(r"@([a-z_]+)")
NUMBER_RE = re.compile(r"\d[\d,.]*")
EPS = 1e-6

REQUIRED_TOP_NONEMPTY = [
    "episode_id", "number", "title", "category", "format", "structure", "duration_seconds", "aspect_ratio",
    "topic", "summary", "hook_line", "payoff", "story_cast", "characters", "location", "sources", "fact_claims",
    "music", "scenes",
]
REQUIRED_TOP_PRESENT = ["safety_notes"]
REQUIRED_SHOT_FIELDS = ["shot_id", "start", "end", "shot_type", "camera", "characters", "action",
                        "dialogue", "sfx", "animation_prompt"]


def count_words(text: str) -> int:
    return len(WORD_RE.findall(text))


def _phrase_in(text: str, phrase: str) -> bool:
    return re.search(r"(?<![A-Za-z0-9])" + re.escape(phrase) + r"(?![A-Za-z0-9])", text, flags=re.IGNORECASE) is not None


def _close(a: float, b: float) -> bool:
    return abs(a - b) < EPS


def _iter_shots(ep: dict[str, Any]):
    for sc in ep.get("scenes", []):
        for sh in sc.get("shots", []):
            yield sc, sh


def _numbers(text: str) -> set[str]:
    return {n.rstrip(".,").replace(",", "") for n in NUMBER_RE.findall(text or "") if n.rstrip(".,")}


def _on_screen(v: Any) -> str:
    if isinstance(v, list):
        return " ".join(str(x) for x in v)
    return str(v or "")


def validate_episode(ep: dict[str, Any], bible: dict[str, Any], locations: dict[str, Any],
                     rules: dict[str, Any]) -> Report:
    rep = Report(subject=str(ep.get("episode_id", "<unknown>")))
    chars = bible["characters"]

    # ---- 1. required fields -------------------------------------------------------------
    for key in REQUIRED_TOP_NONEMPTY:
        if key not in ep or ep[key] in (None, "", [], {}):
            rep.error("E_MISSING_FIELD", f"required field '{key}' is missing or empty", key)
    for key in REQUIRED_TOP_PRESENT:
        if key not in ep:
            rep.error("E_MISSING_FIELD", f"field '{key}' must be present (use [] if not applicable)", key)
    if not ep.get("scenes"):
        return rep

    # ---- 2. category, structure, format --------------------------------------------------
    if ep.get("category") not in rules["category_allocation"]:
        rep.error("E_CATEGORY", f"unknown category '{ep.get('category')}'", "category")
    if ep.get("structure") not in rules["structures"]:
        rep.error("E_STRUCTURE_TYPE", f"unknown story structure '{ep.get('structure')}'", "structure")
    fmt = rules["formats"].get(ep.get("format", ""))
    dur = ep.get("duration_seconds")
    if not fmt:
        rep.error("E_FORMAT", f"unknown format '{ep.get('format')}'", "format")
    else:
        if not fmt.get("enabled"):
            rep.error("E_FORMAT_DISABLED", f"format '{ep.get('format')}' is not enabled yet", "format")
        if ep.get("aspect_ratio") != fmt["aspect_ratio"]:
            rep.error("E_ASPECT", f"{ep.get('format')} videos must be {fmt['aspect_ratio']}", "aspect_ratio")
        if not isinstance(dur, (int, float)) or not (fmt["min_seconds"] <= dur <= fmt["max_seconds"]):
            rep.error("E_DURATION_RANGE", f"duration must be {fmt['min_seconds']}-{fmt['max_seconds']} seconds (got {dur})",
                      "duration_seconds")
    if not isinstance(dur, (int, float)):
        dur = 0

    # ---- 3. cast and sets ---------------------------------------------------------------
    cast = ep.get("characters", [])
    for cid in cast:
        if cid not in chars:
            rep.error("E_CHARACTER_UNKNOWN", f"'{cid}' is not a role in bible/character-bible.json", "characters")
    story_cast = ep.get("story_cast") or {}
    for cid in cast:
        if cid in chars and not chars[cid].get("offscreen_voice") and cid not in story_cast:
            rep.error("E_STORY_CAST", f"role '{cid}' needs a story_cast entry saying who it plays", "story_cast")
    for cid, info in story_cast.items():
        if cid not in cast:
            rep.warn("W_STORY_CAST_UNUSED", f"story_cast has '{cid}' but it is not in the cast list", "story_cast")
        if not isinstance(info, dict) or not info.get("plays"):
            rep.error("E_STORY_CAST", f"story_cast '{cid}' needs 'plays'", "story_cast")
            continue
        if info.get("real_person") and "living" not in info:
            rep.error("E_REAL_PERSON", f"'{cid}' plays a real person: say whether they are living", "story_cast")
        if info.get("real_person") and info.get("living"):
            rep.warn("W_LIVING_PERSON", f"'{cid}' plays a living person ({info['plays']}); owner must check the portrayal is fair and sourced",
                     "story_cast")
            if cid == "rival":
                rep.error("E_LIVING_RIVAL", "a living real person must not be cast as the doubter; use an institution or a crowd", "story_cast")
    if ep.get("location") not in locations:
        rep.error("E_LOCATION_UNKNOWN", f"set '{ep.get('location')}' is not in bible/locations.json", "location")

    # ---- 4. timing and beats ---------------------------------------------------------------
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
    optional_last = rules.get("optional_final_beat")
    allowed = required + ([optional_last] if optional_last else [])
    for b in beats:
        if b not in allowed:
            rep.error("E_STRUCTURE", f"unknown beat '{b}' (allowed: {', '.join(allowed)})", "scenes")
    if beats[0] != "hook":
        rep.error("E_STRUCTURE", "first scene beat must be 'hook'", "scenes[0]")
    for b in required:
        if b not in beats:
            rep.error("E_STRUCTURE", f"missing story beat '{b}'", "scenes")
    order = [allowed.index(b) for b in beats if b in allowed]
    if order != sorted(order):
        rep.error("E_STRUCTURE", f"beats out of order: {beats}", "scenes")
    if optional_last in beats and beats[-1] != optional_last:
        rep.error("E_STRUCTURE", f"'{optional_last}' may only be the last scene", "scenes")
    if beats[0] == "hook" and scenes[0].get("end", 99) > rules["hook"]["must_end_by_seconds"] + EPS:
        rep.error("E_HOOK", f"hook must end by {rules['hook']['must_end_by_seconds']}s (ends {scenes[0].get('end')})", "scenes[0]")
    if beats[0] == "hook" and not any((l.get("line") or "").strip() for sh in scenes[0].get("shots", [])
                                      for l in sh.get("dialogue") or []) and not any(
            _on_screen(sh.get("on_screen_text")) for sh in scenes[0].get("shots", [])):
        rep.error("E_HOOK", "the hook has no words: say or show the question in the first seconds", "scenes[0]")
    if "payoff" in beats and dur:
        start_pay = scenes[beats.index("payoff")].get("start", 0)
        if start_pay / dur < rules["payoff_not_before_fraction"] - EPS:
            rep.warn("W_PACING", f"payoff starts at {start_pay}s ({start_pay / dur:.0%}); the build-up may be too short", "scenes")

    for sc in scenes:
        sno = sc.get("scene_no")
        if sc.get("location") not in locations:
            rep.error("E_LOCATION_UNKNOWN", f"scene {sno} set '{sc.get('location')}' unknown", f"scene {sno}")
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

    # ---- 5. shots, narration speed ------------------------------------------------------------
    seen: set[str] = set()
    used: set[str] = set()
    min_s, max_s = rules["shots"]["min_seconds"], rules["shots"]["max_seconds"]
    dlg = rules["dialogue"]
    for sc, sh in _iter_shots(ep):
        sid = str(sh.get("shot_id", "?"))
        for f in REQUIRED_SHOT_FIELDS:
            if f not in sh:
                rep.error("E_MISSING_FIELD", f"shot is missing '{f}'", sid)
            elif f in ("shot_type", "camera", "action", "animation_prompt") and not sh[f]:
                rep.error("E_MISSING_FIELD", f"shot field '{f}' is empty", sid)
        if sh.get("sfx") == []:
            rep.warn("W_NO_SFX", "shot has no sound effects listed", sid)
        if sid in seen:
            rep.error("E_DUP_ID", f"duplicate shot_id {sid}", sid)
        seen.add(sid)
        start, end = sh.get("start"), sh.get("end")
        d = (end - start) if isinstance(start, (int, float)) and isinstance(end, (int, float)) else 0.0
        if d > max_s + EPS:
            rep.error("E_SHOT_LONG", f"shot is {d:.1f}s; max is {max_s}s (keeps the picture moving)", sid)
        elif 0 < d < min_s - EPS:
            rep.warn("W_SHOT_SHORT", f"shot is {d:.1f}s; under {min_s}s may feel rushed", sid)

        on = sh.get("characters") or []
        for cid in on:
            used.add(cid)
            if cid not in chars:
                rep.error("E_CHARACTER_UNKNOWN", f"'{cid}' unknown", sid)
            elif chars[cid].get("offscreen_voice"):
                rep.error("E_OFFSCREEN_ON_SCREEN", f"'{cid}' is a voice only and cannot appear in a shot", sid)
            elif cid not in cast:
                rep.error("E_CAST_MISMATCH", f"'{cid}' appears in a shot but not in the cast list", sid)
        tokens = set(TOKEN_RE.findall(sh.get("animation_prompt", "")))
        for t in tokens:
            if t not in chars:
                rep.error("E_PROMPT_TOKEN", f"animation_prompt references unknown role '@{t}'", sid)

        words = 0
        for line in sh.get("dialogue") or []:
            who, text = line.get("character"), line.get("line", "")
            n = count_words(text)
            words += n
            if who not in chars:
                rep.error("E_CHARACTER_UNKNOWN", f"speaker '{who}' unknown", sid)
                continue
            used.add(who)
            if who not in cast:
                rep.error("E_CAST_MISMATCH", f"'{who}' speaks but is not in the cast list", sid)
            if not chars[who].get("offscreen_voice") and who not in on:
                rep.warn("W_OFFSCREEN_SPEAKER", f"'{who}' speaks but is not in the shot", sid)
            limit = min(chars[who].get("dialogue_rules", {}).get("max_words_per_line", dlg["max_words_per_line"]),
                        dlg["max_words_per_line"])
            if n > limit:
                rep.error("E_DIALOGUE_LONG", f"{who}'s line has {n} words (limit {limit}): '{text}'", sid)
        if d > 0 and words:
            wps = words / d
            if wps > dlg["words_per_second_error"]:
                rep.error("E_DIALOGUE_SPEED", f"{words} words in {d:.1f}s ({wps:.1f}/s) is too fast to follow", sid)
            elif wps > dlg["words_per_second_warn"]:
                rep.warn("W_DIALOGUE_SPEED", f"{words} words in {d:.1f}s ({wps:.1f}/s) is brisk", sid)
    for cid in cast:
        if cid in chars and cid not in used:
            rep.warn("W_CAST_UNUSED", f"'{cid}' is in the cast but never appears or speaks", "characters")

    # ---- 6. sources and fact claims -------------------------------------------------------------
    src_rules = rules["sources"]
    sources = ep.get("sources") or []
    ids, publishers = set(), set()
    for s in sources:
        sid = s.get("id", "?")
        for f in ("id", "publisher", "title", "url", "accessed"):
            if not s.get(f):
                rep.error("E_SOURCE", f"source {sid} is missing '{f}'", "sources")
        url = urlparse(s.get("url", ""))
        if url.scheme not in ("https", "http") or not url.netloc:
            rep.error("E_SOURCE", f"source {sid} needs a full web address", "sources")
        ids.add(sid)
        publishers.add((s.get("publisher") or "").strip().lower())
    if len(sources) < src_rules["min_sources"]:
        rep.error("E_SOURCES_FEW", f"{len(sources)} source(s); at least {src_rules['min_sources']} needed", "sources")
    if len(publishers - {""}) < src_rules["min_distinct_publishers"]:
        rep.error("E_SOURCES_FEW", f"sources come from {len(publishers - {''})} publisher(s); need {src_rules['min_distinct_publishers']}", "sources")
    claims = ep.get("fact_claims") or []
    claim_numbers: set[str] = set()
    for c in claims:
        cid = c.get("id", "?")
        if not c.get("claim"):
            rep.error("E_CLAIM", f"claim {cid} has no text", "fact_claims")
        refs = c.get("source_ids") or []
        if not refs:
            rep.error("E_CLAIM", f"claim {cid} has no source", "fact_claims")
        for r in refs:
            if r not in ids:
                rep.error("E_CLAIM", f"claim {cid} cites unknown source '{r}'", "fact_claims")
        claim_numbers |= _numbers(c.get("claim", ""))

    # every number said or shown must come from a sourced claim
    shown: list[tuple[str, str]] = [("title", ep.get("title", "")), ("hook_line", ep.get("hook_line", ""))]
    for sc, sh in _iter_shots(ep):
        sid = str(sh.get("shot_id", "?"))
        shown.append((sid, _on_screen(sh.get("on_screen_text"))))
        for line in sh.get("dialogue") or []:
            shown.append((sid, line.get("line", "")))
    for where, text in shown:
        for n in sorted(_numbers(text) - claim_numbers):
            rep.error("E_UNSOURCED_NUMBER", f"'{n}' is not in any sourced fact claim", where)
        for w in rules["absolute_words"]:
            if _phrase_in(text, w):
                rep.warn("W_ABSOLUTE", f"'{w}' is an absolute claim; make sure the source says exactly this", where)

    # ---- 7. language and safety -------------------------------------------------------------------
    texts = list(shown) + [("summary", ep.get("summary", "")), ("payoff", ep.get("payoff", ""))]
    for sc, sh in _iter_shots(ep):
        sid = str(sh.get("shot_id", "?"))
        texts += [(sid, sh.get("action", "")), (sid, sh.get("animation_prompt", ""))]
    for sc in scenes:
        texts.append((f"scene {sc.get('scene_no')}", sc.get("description", "")))
    hazards, sensitive = [], []
    for where, text in texts:
        for w in rules["banned_words"]:
            if _phrase_in(text, w):
                rep.error("E_BANNED_WORD", f"inappropriate word '{w}'", where)
        for w in rules["hazard_words"]:
            if _phrase_in(text, w):
                hazards.append(f"{where}:{w}")
        for w in rules["sensitive_words"]:
            if _phrase_in(text, w):
                sensitive.append(f"{where}:{w}")
    if hazards and not ep.get("safety_notes"):
        rep.error("E_SAFETY_NOTES", f"danger words present ({', '.join(hazards[:6])}) but 'safety_notes' is empty", "safety_notes")
    elif hazards:
        rep.warn("W_SAFETY_REVIEW", "danger words; check nothing invites copying: " + ", ".join(hazards), "safety_notes")
    if sensitive:
        rep.warn("W_SENSITIVE_TOPIC", "health, money, politics or religion words; tell the story, never give advice: "
                 + ", ".join(sensitive), "fact_claims")

    music = ep.get("music") or {}
    if isinstance(music, dict) and (not music.get("overall") or not music.get("cues")):
        rep.error("E_MUSIC", "music needs an 'overall' brief and at least one cue", "music")
    return rep
