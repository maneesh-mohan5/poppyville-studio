"""Caption (subtitle) builder: derives timed captions from the script's dialogue and narration.

WORKING for script-derived timing (tested). Final caption timing must later be re-aligned to the real
generated voice audio (forced alignment) - PROPOSED.
"""
from __future__ import annotations

import re
import textwrap
from typing import Any

WORD = re.compile(r"[A-Za-z0-9']+")


def _cards(text: str, width: int, max_lines: int) -> list[str]:
    """Split a line into the fewest caption cards that fit, with the words shared out evenly between them."""
    words = text.split()
    if not words:
        return [text]
    n = 1
    while True:
        size = -(-len(words) // n)
        chunks = [words[i:i + size] for i in range(0, len(words), size)]
        rows = [textwrap.wrap(" ".join(c), width=width) for c in chunks]
        if all(len(r) <= max_lines for r in rows) or n >= len(words):
            return ["\n".join(r) for r in rows]
        n += 1


def build_captions(ep: dict[str, Any], lead_in: float = 0.2, tail_out: float = 0.1,
                   max_chars_per_line: int = 24, max_lines: int = 2) -> list[dict[str, Any]]:
    """Captions from the script's dialogue, spread across each shot in proportion to word count.

    A line too long for one caption card (max_lines x max_chars_per_line) becomes several consecutive cards, so no
    word is ever dropped. Every card carries the full spoken line ("line"), its index ("line_no") and its card
    number within that line ("part"); the voice step speaks the full line once, at part 0.
    """
    caps: list[dict[str, Any]] = []
    line_no = 0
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
                cards = _cards(line["line"], max_chars_per_line, max_lines)
                sizes = [max(1, len(WORD.findall(c))) for c in cards]
                k = t
                for part, (card, n) in enumerate(zip(cards, sizes)):
                    d = dur * n / sum(sizes)
                    caps.append({"start": round(k, 3), "end": round(k + d - 0.05, 3), "speaker": line["character"],
                                 "text": card, "line": line["line"], "line_no": line_no, "part": part})
                    k += d
                line_no += 1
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
