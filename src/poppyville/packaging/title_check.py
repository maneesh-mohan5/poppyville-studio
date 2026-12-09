"""Honest title + thumbnail-text checker for a general-audience channel.

Inspired by the title/thumbnail linter in jakeschincariol/youtube-agent-skill (MIT): judge the title and thumbnail
text as ONE pairing. Curiosity is fine; a promise the video does not keep is not. Fake urgency, shock bait,
engagement bait and shouting are errors, because misleading packaging hurts retention and breaks YouTube's
spam and deceptive-practices rules.
"""
from __future__ import annotations

import re
from typing import Any

from ..quality_control.report import Report

BAIT = ["you won't believe", "you wont believe", "gone wrong", "must watch", "omg", "wait for it", "watch till the end",
        "watch until the end", "don't skip", "dont skip", "secret revealed", "exposed", "subscribe", "comment below",
        "like and share", "giveaway", "only 1%", "99% of people", "nobody knows", "they don't want you to know",
        "doctors hate", "100% real", "not clickbait"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
STOP = {"the", "a", "an", "and", "of", "to", "in", "on", "did", "go", "is", "it", "how", "why", "what"}


def _words(s: str) -> list[str]:
    return [re.sub(r"'s$", "", w) for w in re.findall(r"[A-Za-z0-9']+", s.lower())]


def check_title(title: str, thumb: str = "", character_names: list[str] | None = None) -> Report:
    """character_names is accepted for backward compatibility and ignored."""
    rep = Report("title")
    t = title.strip()
    if not t:
        rep.error("E_TITLE_EMPTY", "title is empty", "title")
        return rep
    if len(t) > 70:
        rep.error("E_TITLE_LONG", f"{len(t)} characters; keep under 70 (search cut-off)", "title")
    elif len(t) > 50:
        rep.warn("W_TITLE_MOBILE", f"{len(t)} characters; over 50 may be cut on phones", "title")
    low = t.lower() + " " + thumb.lower()
    for phrase in BAIT:
        if re.search(r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])", low):
            rep.error("E_CLICKBAIT", f"'{phrase}' is bait or fake urgency", "title")
    if re.search(r"\b(episode|ep\.?\s*\d+|part\s*\d+|season\s*\d+|chapter\s*\d+)\b|#\s*\d+", low):
        rep.error("E_EPISODE_LANGUAGE", "every video stands alone: no episode, part or season labels", "title")
    caps = [w for w in re.findall(r"[A-Za-z]{3,}", t) if w.isupper()]
    if len(caps) > 1:
        rep.error("E_SHOUTING", f"{len(caps)} all-caps words ({', '.join(caps)}); one at most", "title")
    if re.search(r"[!?]{2,}", t + thumb):
        rep.error("E_PUNCTUATION", "repeated !! or ?? reads as hype; use one", "title")
    if len(EMOJI.findall(t)) > 1:
        rep.error("E_EMOJI", "at most one emoji in the title", "title")
    if thumb:
        tw = _words(thumb)
        if len(tw) > 4:
            rep.error("E_THUMB_WORDS", f"thumbnail text has {len(tw)} words; 4 at most (readable at feed size)", "thumbnail")
        overlap = (set(tw) - STOP) & (set(_words(t)) - STOP)
        if tw and len(overlap) >= max(1, len(set(tw) - STOP)):
            rep.warn("W_THUMB_REPEATS", "thumbnail text only repeats the title; add something new", "thumbnail")
    return rep


def summarise(rep: Report) -> dict[str, Any]:
    return rep.to_dict()
