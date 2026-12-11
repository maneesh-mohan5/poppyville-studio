"""Narrator casting for general-audience videos.

Owner rule (2026-12-09): Voice A (Kokoro ``af_heart``) is the main narrator, and the delivery changes to suit
each video. How the voice is picked, from strongest to weakest:

1. ``script.narrator.voice``: a script may pick another approved voice when the video really needs it.
2. Otherwise the default voice from ``config/content-modes.json`` (Voice A).

How the pace is picked:

1. ``beat.tone``: one beat can change mood (for example an excited hook or a slow suspense build).
2. ``script.narrator.mood``: the mood of the whole video.
3. The format's usual mood (a quiz is "excited", a true story is "serious", ...).
"""
from __future__ import annotations

from typing import Any

from ..quality_control import Report


def _cfg(mode: dict[str, Any]) -> dict[str, Any]:
    return mode.get("narration", {})


def video_mood(script: dict[str, Any], mode: dict[str, Any]) -> str:
    cfg = _cfg(mode)
    mood = (script.get("narrator") or {}).get("mood")
    if mood:
        return mood
    return cfg.get("format_moods", {}).get(script.get("format"), "curious")


def cast_narrator(script: dict[str, Any], mode: dict[str, Any]) -> dict[str, Any]:
    """Return the voice for the whole video plus one delivery per beat."""
    cfg = _cfg(mode)
    voices = cfg.get("voices", {})
    voice = (script.get("narrator") or {}).get("voice") or cfg.get("default_voice", "af_heart")
    if voice not in voices:
        voice = cfg.get("default_voice", "af_heart")
    base = video_mood(script, mode)
    moods = cfg.get("moods", {})
    beats = []
    for b in script.get("beats") or []:
        mood = b.get("tone") or base
        speed = moods.get(mood, moods.get(base, {"speed": 1.0}))["speed"]
        beats.append({"id": b.get("id"), "mood": mood, "speed": speed})
    return {"voice": voice, "lang": voices.get(voice, {}).get("lang", "en-us"), "mood": base, "beats": beats}


def check_narrator(script: dict[str, Any], mode: dict[str, Any], rep: Report) -> None:
    cfg = _cfg(mode)
    if not cfg.get("voices"):
        return
    nar = script.get("narrator") or {}
    voice = nar.get("voice")
    if voice and voice not in cfg["voices"]:
        rep.error("E_NARRATOR_VOICE", f"narrator voice {voice!r} is not an approved voice; use one of {sorted(cfg['voices'])}")
    moods = cfg.get("moods", {})
    if nar.get("mood") and nar["mood"] not in moods:
        rep.error("E_NARRATOR_MOOD", f"narrator mood {nar['mood']!r} is unknown; use one of {sorted(moods)}")
    for i, b in enumerate(script.get("beats") or []):
        if b.get("tone") and b["tone"] not in moods:
            rep.error("E_NARRATOR_MOOD", f"beat tone {b['tone']!r} is unknown; use one of {sorted(moods)}", f"beats[{i}]")
