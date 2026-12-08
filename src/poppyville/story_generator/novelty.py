"""Originality checks against the episode history (the 'story database').

WORKING - covered by tests/test_novelty.py. Detects repeated locations, character combinations, lead
characters, educational topics, endings, and near-duplicate jokes or conflicts. It compares wording, so
it catches repeats but cannot judge whether two differently-worded gags are 'the same joke'.
"""
from __future__ import annotations

import re
from typing import Any

from ..quality_control.report import Report

STOP = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "at", "his", "her", "their", "is", "are", "was",
    "it", "its", "for", "with", "by", "as", "that", "this", "he", "she", "they", "into", "from", "up",
}
TOKEN = re.compile(r"[a-z']+")


def tokens(text: str) -> set[str]:
    return {t for t in TOKEN.findall(text.lower()) if t not in STOP and len(t) > 2}


def jaccard(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def lead_character(ep: dict[str, Any]) -> str:
    """Character with the most dialogue words; falls back to the first listed character."""
    words: dict[str, int] = {}
    for sc in ep.get("scenes", []):
        for sh in sc.get("shots", []):
            for line in sh.get("dialogue", []) or []:
                n = len(re.findall(r"[A-Za-z0-9']+", line.get("line", "")))
                words[line["character"]] = words.get(line["character"], 0) + n
    if words:
        return max(words.items(), key=lambda kv: (kv[1], -list(words).index(kv[0])))[0]
    return (ep.get("characters") or [""])[0]


def fingerprint(ep: dict[str, Any]) -> dict[str, Any]:
    return {
        "episode_id": ep.get("episode_id"),
        "number": ep.get("number"),
        "title": ep.get("title"),
        "category": ep.get("category"),
        "characters": list(ep.get("characters", [])),
        "location": ep.get("location"),
        "main_conflict": ep.get("main_conflict", ""),
        "jokes": list(ep.get("jokes", [])),
        "ending_type": ep.get("ending_type"),
        "educational_topic": ep.get("educational_topic"),
        "lead_character": lead_character(ep),
    }


def _recent(history: list[dict[str, Any]], window: int, exclude_id: str | None) -> list[dict[str, Any]]:
    items = [h for h in sorted(history, key=lambda h: h.get("number", 0)) if h.get("episode_id") != exclude_id]
    return items[-window:] if window else items


def check_novelty(candidate: dict[str, Any], history: list[dict[str, Any]], rules: dict[str, Any]) -> Report:
    """Compare a candidate (episode JSON or fingerprint) with prior episodes.

    Episodes with a lower number than the candidate are 'prior'; the candidate itself is ignored if present.
    """
    fp = candidate if "lead_character" in candidate else fingerprint(candidate)
    rep = Report(subject=f"novelty:{fp.get('episode_id') or fp.get('title')}")
    cand_no = fp.get("number")
    prior = [h for h in history if h.get("episode_id") != fp.get("episode_id")
             and (cand_no is None or h.get("number", 0) < cand_no)]
    cd = rules["cooldowns"]

    special = rules.get("special_categories", {}).get(fp.get("category"))
    if special:
        same = [h for h in history if h.get("category") == fp.get("category") and h.get("episode_id") != fp.get("episode_id")]
        if len(same) >= special.get("max_count", 1):
            rep.error("E_SPECIAL_LIMIT", f"'{fp.get('category')}' is limited to {special.get('max_count', 1)} "
                      f"(already: {', '.join(h.get('episode_id', '?') for h in same)})", "category")

    def cooldown(rule_name: str, label: str, value: Any, getter) -> None:
        if value in (None, "", ()):
            return
        r = cd[rule_name]
        recent = _recent(prior, r["window"], None)
        count = sum(1 for h in recent if getter(h) == value)
        if count >= r["max_in_window"]:
            rep.add(r["severity"], f"{'E' if r['severity'] == 'error' else 'W'}_REPEAT_{rule_name.upper()}",
                    f"{label} '{value}' already used {count}x in the last {r['window']} episodes "
                    f"(allowed {r['max_in_window']})", rule_name)

    cooldown("location", "location", fp.get("location"), lambda h: h.get("location"))
    cooldown("ending_type", "ending type", fp.get("ending_type"), lambda h: h.get("ending_type"))
    cooldown("educational_topic", "educational topic", fp.get("educational_topic"), lambda h: h.get("educational_topic"))
    combo = tuple(sorted(fp.get("characters", [])))
    cooldown("character_combo", "character combination", combo, lambda h: tuple(sorted(h.get("characters", []))))
    cooldown("lead_character", "lead character", fp.get("lead_character"), lambda h: h.get("lead_character"))

    sim = rules["similarity"]
    for h in prior:
        for cj in fp.get("jokes", []):
            for hj in h.get("jokes", []):
                s = jaccard(cj, hj)
                if s >= sim["joke_jaccard"]:
                    rep.error("E_REPEAT_JOKE", f"joke too similar ({s:.2f}) to {h['episode_id']}: '{hj}'", "jokes")
        s = jaccard(fp.get("main_conflict", ""), h.get("main_conflict", ""))
        if s >= sim["conflict_jaccard"]:
            rep.error("E_REPEAT_CONFLICT", f"main conflict too similar ({s:.2f}) to {h['episode_id']}", "main_conflict")
    return rep
