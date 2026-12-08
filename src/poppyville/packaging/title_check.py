"""Kid-safe title + thumbnail-text checker.

Inspired by the title/thumbnail linter in jakeschincariol/youtube-agent-skill (MIT), whose idea is to judge the title
and thumbnail text as ONE pairing. The rules here are our own and are written for a Made for Kids channel: clarity
for parents, no clickbait, no shouting, no pressure on children. Grown-up "growth" tactics (shock words, fake urgency,
"comment to get the link") are rejected, not scored.
"""
from __future__ import annotations

import re
from typing import Any

from ..quality_control.report import Report

CLICKBAIT = ["you won't believe", "you wont believe", "shocking", "gone wrong", "insane", "crazy", "must watch",
             "omg", "wait for it", "watch till the end", "watch until the end", "don't skip", "dont skip",
             "challenge", "prank", "scary", "creepy", "secret revealed", "exposed", "subscribe", "comment",
             "like and share", "free", "giveaway", "only 1%", "99%", "impossible", "worst", "fail"]
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")
STOP = {"the", "a", "an", "and", "of", "to", "in", "on", "did", "go", "is", "it"}


def _words(s: str) -> list[str]:
    return [re.sub(r"'s$", "", w) for w in re.findall(r"[A-Za-z0-9']+", s.lower())]


def check_title(title: str, thumb: str = "", character_names: list[str] | None = None) -> Report:
    rep = Report("title")
    t = title.strip()
    if not t:
        rep.error("E_TITLE_EMPTY", "title is empty", "title")
        return rep
    if len(t) > 60:
        rep.error("E_TITLE_LONG", f"{len(t)} characters; keep under 60 (YouTube search cut-off)", "title")
    elif len(t) > 40:
        rep.warn("W_TITLE_MOBILE", f"{len(t)} characters; over 40 may be cut on phones", "title")
    low = t.lower() + " " + thumb.lower()
    for phrase in CLICKBAIT:
        if re.search(r"(?<![a-z])" + re.escape(phrase) + r"(?![a-z])", low):
            rep.error("E_CLICKBAIT", f"'{phrase}' is clickbait or pressure; not allowed on a kids channel", "title")
    if re.search(r"\b(episode|ep\.?\s*\d+|part\s*\d+|season\s*\d+|chapter\s*\d+)\b|#\s*\d+", low):
        rep.error("E_EPISODE_LANGUAGE", "sitcom format: no episode, part, season or number labels shown to viewers", "title")
    caps = [w for w in re.findall(r"[A-Za-z]{2,}", t) if w.isupper()]
    if caps:
        rep.error("E_SHOUTING", f"all-caps words in the title ({', '.join(caps)}); write in normal case", "title")
    if re.search(r"[!?]{2,}", t + thumb):
        rep.error("E_PUNCTUATION", "repeated !! or ?? reads as hype; use one", "title")
    n_emoji = len(EMOJI.findall(t))
    if n_emoji > 1:
        rep.error("E_EMOJI", f"{n_emoji} emoji in the title; at most one", "title")
    if thumb:
        tw = _words(thumb)
        if len(tw) > 3:
            rep.error("E_THUMB_WORDS", f"thumbnail text has {len(tw)} words; 3 at most (readable at feed size)", "thumbnail")
        overlap = (set(tw) - STOP) & (set(_words(t)) - STOP)
        if tw and len(overlap) >= max(1, len(set(tw) - STOP)):
            rep.warn("W_THUMB_REPEATS", "thumbnail text only repeats the title; say something different", "thumbnail")
    if character_names and not any(n.lower() in t.lower() for n in character_names):
        rep.warn("W_NO_CHARACTER", "no Poppyville character named; a familiar name helps children find the series", "title")
    return rep


def summarise(rep: Report) -> dict[str, Any]:
    return rep.to_dict()
