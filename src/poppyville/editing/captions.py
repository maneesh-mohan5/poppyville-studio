"""Caption (subtitle) builder: derives timed captions from the script's dialogue.

WORKING for script-derived timing (tested). Final caption timing must later be re-aligned to the real
generated voice audio (forced alignment) - PROPOSED.
"""
from __future__ import annotations

import re
import textwrap
from typing import Any

WORD = re.compile(r"[A-Za-z0-9']+")


def build_captions(ep: dict[str, Any], lead_in: float = 0.2, tail_out: float = 0.1,
                   max_chars_per_line: int = 24) -> list[dict[str, Any]]:
    """One caption per dialogue line, spread across its shot proportionally to word count."""
    caps: list[dict[str, Any]] = []
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            lines = sh.get("dialogue") or []
            if not lines:
                continue
            window_start, window_end = sh["start"] + lead_in, sh["end"] - tail_out
            weights = [max(1, len(WORD.findall(l["line"]))) + 1 for l in lines]  # +1 = breath
            total = sum(weights)
            span = window_end - window_start
            t = window_start
            for line, w in zip(lines, weights):
                dur = span * w / total
                text = "\n".join(textwrap.wrap(line["line"], width=max_chars_per_line)[:2]) or line["line"]
                caps.append({"start": round(t, 3), "end": round(t + dur - 0.05, 3),
                             "speaker": line["character"], "text": text})
                t += dur
    return caps


def _ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def to_srt(caps: list[dict[str, Any]]) -> str:
    blocks = []
    for i, c in enumerate(caps, 1):
        blocks.append(f"{i}\n{_ts(c['start'])} --> {_ts(c['end'])}\n{c['text']}\n")
    return "\n".join(blocks)
