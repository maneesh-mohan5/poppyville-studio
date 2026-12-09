"""Originality checks against the story history.

WORKING - covered by tests/test_story_validator.py. YouTube does not pay for videos that feel made from a template
or repetitive when watched in a row, so this blocks repeated topics and hooks and rotates story structures, sets and
categories. It compares wording: it catches repeats, but a human still judges whether two videos feel the same.
"""
from __future__ import annotations

import re
from typing import Any

from ..quality_control.report import Report

STOP = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "at", "his", "her", "their", "is", "are", "was", "were",
    "it", "its", "for", "with", "by", "as", "that", "this", "he", "she", "they", "into", "from", "up", "how", "why",
    "what", "who", "you", "your", "can", "did", "does",
}
TOKEN = re.compile(r"[a-z0-9']+")


def tokens(text: str) -> set[str]:
    return {t for t in TOKEN.findall((text or "").lower()) if t not in STOP and len(t) > 2}


def jaccard(a: str, b: str) -> float:
    ta, tb = tokens(a), tokens(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def fingerprint(ep: dict[str, Any]) -> dict[str, Any]:
    return {k: ep.get(k) for k in ("episode_id", "number", "title", "category", "structure", "format", "location",
                                   "topic", "hook_line", "payoff")}


def check_novelty(candidate: dict[str, Any], history: list[dict[str, Any]], rules: dict[str, Any]) -> Report:
    """Compare a candidate script (or fingerprint) with earlier stories (lower number)."""
    fp = fingerprint(candidate)
    rep = Report(subject=f"novelty:{fp.get('episode_id') or fp.get('title')}")
    no = fp.get("number")
    prior = sorted((h for h in history if h.get("episode_id") != fp.get("episode_id")
                    and (no is None or h.get("number", 0) < no)), key=lambda h: h.get("number", 0))

    for key, r in rules["cooldowns"].items():
        value = fp.get(key)
        if value in (None, ""):
            continue
        recent = prior[-r["window"]:]
        count = sum(1 for h in recent if h.get(key) == value)
        if count >= r["max_in_window"]:
            code = ("E" if r["severity"] == "error" else "W") + f"_REPEAT_{key.upper()}"
            rep.add(r["severity"], code, f"{key} '{value}' used {count}x in the last {r['window']} stories "
                    f"(allowed {r['max_in_window'] - 1} before this one)", key)

    sim = rules["similarity"]
    for h in prior:
        s = jaccard(fp.get("topic", ""), h.get("topic", ""))
        if s >= sim["topic_jaccard"]:
            rep.error("E_REPEAT_TOPIC", f"topic too close ({s:.2f}) to {h.get('episode_id')}: '{h.get('topic')}'", "topic")
        s = jaccard(fp.get("hook_line", ""), h.get("hook_line", ""))
        if s >= sim["hook_jaccard"]:
            rep.error("E_REPEAT_HOOK", f"hook too close ({s:.2f}) to {h.get('episode_id')}: '{h.get('hook_line')}'", "hook_line")
        s = jaccard(fp.get("payoff", ""), h.get("payoff", ""))
        if s >= sim["payoff_jaccard"]:
            rep.warn("W_REPEAT_PAYOFF", f"payoff close ({s:.2f}) to {h.get('episode_id')}", "payoff")
    return rep
