"""General-audience script checks (WORKING): explainers, true stories, science facts, quizzes and everyday explainers.

A script is a list of timed beats. Each beat has a role (hook, mechanism, answer, ...), narration, what we see
(`visual`), optional camera move, on-screen text, sound effects and the ids of the research claims it relies on:

    {"content_mode": "general_explainer", "video_id": "GX-0001", "format": "how_it_works",
     "title": "...", "audience": "general", "made_for_kids_review": "required",
     "aspect": "9:16", "duration_seconds": 30, "fps": 30, "research_file": "explainers/GX-0001/research.json",
     "music_mood": "curious",
     "beats": [{"id": "b1", "role": "hook", "start": 0, "end": 4, "narration": "...", "visual": "...",
                "camera": "push_in", "on_screen_text": "...", "sfx": ["whoosh"], "claims": ["c1"]}]}

Each format's roles follow the editorial blueprint in config/content-modes.json (flexible: extra beats may sit in
between, but the required roles must all appear, in order). The checks never approve or publish anything.
"""
from __future__ import annotations

import re
from typing import Any

from ..quality_control import Report
from .narrator import check_narrator
from .research import claim_ids, validate_research

WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)*")   # counts accented names like "Bíró" as one word


def _words(text: str) -> int:
    return len(WORD.findall(text or ""))


def validate_explainer(script: dict[str, Any], mode: dict[str, Any], kids_cast: list[str],
                       research: dict[str, Any] | None = None) -> Report:
    rep = Report(script.get("video_id", "general script"))
    _check_header(script, mode, rep)
    check_narrator(script, mode, rep)
    beats = script.get("beats") or []
    if not beats:
        rep.error("E_NO_BEATS", "the script has no beats")
        return rep
    _check_roles(script, mode, beats, rep)
    _check_timing(script, mode, beats, rep)
    _check_text(script, mode, beats, kids_cast, rep)
    _check_claims(script, beats, research, rep)
    if script.get("format") == "quiz":
        _check_quiz(script, mode, beats, rep)
    return rep


def _check_header(s: dict[str, Any], mode: dict[str, Any], rep: Report) -> None:
    for key in ("video_id", "title", "format"):
        if not str(s.get(key, "")).strip():
            rep.error("E_FIELD_MISSING", f"missing {key}")
    if s.get("audience") != "general":
        rep.error("E_AUDIENCE", "general-audience scripts must declare audience: general")
    if s.get("made_for_kids_review") != "required":
        rep.error("E_MFK_REVIEW", "made_for_kids_review must be 'required' (the owner decides before any upload)")
    if s.get("format") and s["format"] not in mode["formats"]:
        rep.error("E_FORMAT", f"unknown format {s['format']!r}; expected one of {sorted(mode['formats'])}")
    if s.get("status") in ("approved", "published", "uploaded"):
        rep.error("E_STATUS", "a script cannot mark itself approved or published; only the owner approves")


def _check_roles(s: dict[str, Any], mode: dict[str, Any], beats: list[dict[str, Any]], rep: Report) -> None:
    fmt = mode["formats"].get(s.get("format"))
    if not fmt:
        return
    required = fmt["required_roles"]
    known = set(required) | set(mode.get("optional_roles", []))
    roles = [b.get("role") for b in beats]
    for i, r in enumerate(roles):
        if r not in known:
            rep.warn("W_ROLE_UNKNOWN", f"role {r!r} is not part of the {s['format']} blueprint", f"beats[{i}]")
    pos = -1
    for r in required:
        try:
            nxt = roles.index(r, pos + 1)
        except ValueError:
            where = "missing" if r not in roles else "out of order"
            rep.error("E_ROLE_ORDER", f"required beat {r!r} is {where} (blueprint: {' -> '.join(required)})")
            continue
        pos = nxt


def _check_timing(s: dict[str, Any], mode: dict[str, Any], beats: list[dict[str, Any]], rep: Report) -> None:
    spec = next((v for v in mode["video_specs"].values() if v["aspect"] == s.get("aspect")), None)
    if spec is None:
        rep.error("E_ASPECT", f"aspect must be one of {[v['aspect'] for v in mode['video_specs'].values()]}")
    dur = s.get("duration_seconds")
    if not isinstance(dur, (int, float)) or dur <= 0:
        rep.error("E_DURATION", "duration_seconds must be a positive number")
        return
    if spec and not spec["min_seconds"] <= dur <= spec["max_seconds"]:
        rep.error("E_DURATION_RANGE", f"{s['aspect']} videos run {spec['min_seconds']}-{spec['max_seconds']} s, "
                                      f"this one is {dur} s")
    t = 0.0
    for i, b in enumerate(beats):
        where = f"beats[{i}]"
        st, en = b.get("start"), b.get("end")
        if not isinstance(st, (int, float)) or not isinstance(en, (int, float)) or en <= st:
            rep.error("E_BEAT_TIME", "beat needs start < end (seconds)", where)
            continue
        if abs(st - t) > 0.05:
            rep.error("E_BEAT_GAP", f"beat starts at {st} s but the previous one ends at {t} s", where)
        if en - st < 1.0:
            rep.warn("W_BEAT_SHORT", "beat is under 1 second", where)
        t = en
    if abs(t - dur) > 0.05:
        rep.error("E_BEAT_TOTAL", f"beats end at {t} s but duration_seconds is {dur}")
    words = sum(_words(b.get("narration", "")) for b in beats)
    nar = mode["narration"]
    rate = words / dur
    if rate > nar["max_words_per_second"]:
        rep.error("E_NARRATION_FAST", f"{words} words in {dur} s is {rate:.1f} words/s; too fast to follow")
    elif rate > nar["comfortable_words_per_second"]:
        rep.warn("W_NARRATION_BRISK", f"{rate:.1f} words/s is brisk; consider trimming")


def _check_text(s: dict[str, Any], mode: dict[str, Any], beats: list[dict[str, Any]], kids_cast: list[str],
                rep: Report) -> None:
    cast = set(kids_cast)   # matched as capitalised names, so ordinary words like "max" are not flagged
    used_cast = s.get("owner_allows_kids_cast") is True
    for i, b in enumerate(beats):
        where = f"beats[{i}]"
        if not str(b.get("visual", "")).strip():
            rep.error("E_BEAT_VISUAL", "every beat must say what we see (visual)", where)
        if not str(b.get("narration", "")).strip() and not str(b.get("on_screen_text", "")).strip():
            rep.error("E_BEAT_EMPTY", "beat has neither narration nor on-screen text", where)
        if _words(b.get("on_screen_text", "")) > mode["on_screen_text_max_words"]:
            rep.warn("W_TEXT_LONG", f"on-screen text over {mode['on_screen_text_max_words']} words is hard to read "
                                    "on a phone", where)
        if not used_cast:
            text = " ".join(str(b.get(k, "")) for k in ("narration", "visual", "on_screen_text"))
            hit = sorted(n for n in cast if re.search(rf"\b{re.escape(n)}\b", text))
            if hit:
                rep.error("E_KIDS_CAST", f"children's-show characters {hit} are not used in general videos "
                                         "unless the owner decides so", where)
        if b.get("dramatized") and not b.get("labelled_illustrative"):
            rep.error("E_DRAMATIZED_LABEL", "a dramatized reconstruction must be labelled as illustrative on screen",
                      where)


def _check_claims(s: dict[str, Any], beats: list[dict[str, Any]], research: dict[str, Any] | None,
                  rep: Report) -> None:
    used = [(i, c) for i, b in enumerate(beats) for c in (b.get("claims") or [])]
    if not used:
        rep.error("E_NO_CLAIMS", "no beat cites a research claim; general videos must be sourced")
        return
    if not s.get("research_file"):
        rep.error("E_RESEARCH_FILE", "research_file is missing")
    if research is None:
        rep.error("E_RESEARCH_MISSING", "research dossier not found, so the claims cannot be checked")
        return
    validate_research(research, rep)
    known = claim_ids(research)
    for i, c in used:
        if c not in known:
            rep.error("E_CLAIM_UNKNOWN", f"claim {c!r} is not in the research dossier", f"beats[{i}]")


def _check_quiz(s: dict[str, Any], mode: dict[str, Any], beats: list[dict[str, Any]], rep: Report) -> None:
    q = s.get("quiz") or {}
    if not str(q.get("question", "")).strip() or not str(q.get("answer", "")).strip():
        rep.error("E_QUIZ_FIELDS", "quiz needs a question and an answer")
    think = q.get("thinking_seconds", 0)
    if not isinstance(think, (int, float)) or think < mode["quiz_min_thinking_seconds"]:
        rep.error("E_QUIZ_THINK", f"give viewers at least {mode['quiz_min_thinking_seconds']} s to think")
    cd = [b for b in beats if b.get("role") == "countdown"]
    if cd and isinstance(think, (int, float)) and cd[0]["end"] - cd[0]["start"] + 0.05 < think:
        rep.error("E_QUIZ_COUNTDOWN", "the countdown beat is shorter than thinking_seconds")
    ans = [b for b in beats if b.get("role") == "answer"]
    if ans and not ans[0].get("claims"):
        rep.error("E_QUIZ_ANSWER_SOURCE", "the answer beat must cite a research claim")
    if q.get("answer") and ans and str(q["answer"]).lower() not in (
            str(ans[0].get("narration", "")) + " " + str(ans[0].get("on_screen_text", ""))).lower():
        rep.warn("W_QUIZ_ANSWER_TEXT", "the answer beat does not state the quiz answer")
