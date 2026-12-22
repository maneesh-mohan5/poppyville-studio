"""Procedural music and sound effects (WORKING, offline, deterministic, original).

Everything is synthesised from code with the standard library, so there is nothing to license and nothing to
download. The same script always produces byte-identical audio (seeded by the episode id), which keeps renders
reproducible and lets the manifest store a hash.

Animal and human sounds (woof, mew, sneeze, giggle, laughter) cannot be synthesised convincingly. They are reported
as `needs_foley` in the manifest instead of being faked.
"""
from __future__ import annotations

import array
import hashlib
import math
import random
import re
import wave
from pathlib import Path
from typing import Any

RATE = 48000
NOTE = {n: i for i, n in enumerate(["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"])}
# I - V - vi - IV in C major: a bright, simple loop suited to ages 2-8
PROGRESSION = [("C", "maj"), ("G", "maj"), ("A", "min"), ("F", "maj")]
SCALE = ["C", "D", "E", "G", "A"]  # major pentatonic: every note sounds friendly over the loop
FOLEY_WORDS = ("woof", "bark", "mew", "meow", "purr", "sneeze", "giggle", "laugh", "cheer", "gasp", "voice", "toddler",
               "paw", "footstep", "steps", "skip", "pitter", "sniff", "lick", "chomp", "crunch", "whine", "pant", "chew", "clap",
               "crowd", "murmur", "rain", "train", "engine", "printing press")


def freq(name: str, octave: int) -> float:
    return 440.0 * 2 ** ((NOTE[name] + 12 * (octave + 1) - 69) / 12)


def _seed(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest()[:12], 16)


class Track:
    def __init__(self, seconds: float):
        self.buf = [0.0] * int(seconds * RATE)

    def add(self, start: float, samples: list[float], gain: float = 1.0) -> None:
        i0 = int(start * RATE)
        for i, s in enumerate(samples):
            j = i0 + i
            if 0 <= j < len(self.buf):
                self.buf[j] += s * gain

    def write(self, path: Path, peak: float = 0.5) -> str:
        m = max((abs(x) for x in self.buf), default=0.0) or 1.0
        k = peak / m
        data = array.array("h", (int(max(-1.0, min(1.0, x * k)) * 32767) for x in self.buf))
        path.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(data.tobytes())
        return hashlib.sha256(path.read_bytes()).hexdigest()


def pluck(f: float, dur: float, bright: float = 0.35) -> list[float]:
    n = int(dur * RATE)
    return [(math.sin(2 * math.pi * f * t) + bright * math.sin(4 * math.pi * f * t) + 0.12 * math.sin(6 * math.pi * f * t))
            * math.exp(-t * 5.5) * min(1.0, t * 400) for t in (i / RATE for i in range(n))]


def bell(f: float, dur: float) -> list[float]:
    n = int(dur * RATE)
    return [(math.sin(2 * math.pi * f * t) + 0.4 * math.sin(2 * math.pi * f * 2.76 * t)) * math.exp(-t * 3.2)
            * min(1.0, t * 800) for t in (i / RATE for i in range(n))]


def bass(f: float, dur: float) -> list[float]:
    n = int(dur * RATE)
    return [math.sin(2 * math.pi * f * t) * math.exp(-t * 2.0) * min(1.0, t * 200) for t in (i / RATE for i in range(n))]


def tempo_from(music: dict[str, Any], default: int = 100) -> int:
    m = re.search(r"(\d{2,3})\s*BPM", str(music.get("overall", "")), re.I)
    bpm = int(m.group(1)) if m else default
    return max(70, min(140, bpm))


def music_bed(ep: dict[str, Any], out: Path) -> dict[str, Any]:
    """A gentle ukulele-like chord loop, soft bass and a pentatonic bell melody, fading in and out."""
    dur = float(ep["duration_seconds"])
    bpm = tempo_from(ep.get("music") or {})
    beat = 60.0 / bpm
    rng = random.Random(_seed(ep["episode_id"] + "music"))
    tr = Track(dur + 0.5)
    t, bar = 0.0, 0
    while t < dur:
        root, quality = PROGRESSION[bar % 4]
        third = (NOTE[root] + (4 if quality == "maj" else 3)) % 12
        fifth = (NOTE[root] + 7) % 12
        names = [root, list(NOTE)[third], list(NOTE)[fifth]]
        for b in range(4):  # strum on every beat, a little arpeggiated
            for k, nm in enumerate(names):
                tr.add(t + b * beat + k * 0.018, pluck(freq(nm, 4), beat * 1.6), 0.22)
        tr.add(t, bass(freq(root, 2), beat * 3.5), 0.35)
        for b in range(8):  # sparse melody on eighth notes
            if rng.random() < 0.38:
                tr.add(t + b * beat / 2, bell(freq(rng.choice(SCALE), 5), beat * 1.2), 0.16)
        t += 4 * beat
        bar += 1
    fade = int(1.2 * RATE)
    for i in range(min(fade, len(tr.buf))):
        tr.buf[i] *= i / fade
    end = int(dur * RATE)
    for i in range(max(0, end - fade), len(tr.buf)):
        tr.buf[i] *= max(0.0, (end - i) / fade)
    sha = tr.write(out, peak=0.35)
    return {"file": str(out), "bpm": bpm, "progression": "I-V-vi-IV in C major", "sha256": sha, "seconds": dur,
            "source": "procedural (project code, original)"}


# ---- sound effects -------------------------------------------------------------------------------------------------
def _sweep(f0: float, f1: float, dur: float, decay: float = 6.0) -> list[float]:
    n = int(dur * RATE)
    out, ph = [], 0.0
    for i in range(n):
        t = i / RATE
        f = f0 + (f1 - f0) * (t / dur)
        ph += 2 * math.pi * f / RATE
        out.append(math.sin(ph) * math.exp(-t * decay) * min(1.0, t * 600))
    return out


def _noise(dur: float, rng: random.Random, decay: float = 8.0) -> list[float]:
    n = int(dur * RATE)
    prev, out = 0.0, []
    for i in range(n):
        prev = 0.6 * prev + 0.4 * (rng.random() * 2 - 1)  # soft low-passed noise
        out.append(prev * math.exp(-(i / RATE) * decay) * min(1.0, i / RATE * 200))
    return out


def sfx_samples(name: str, rng: random.Random) -> list[float] | None:
    n = name.lower()
    if any(w in n for w in FOLEY_WORDS):
        return None
    if "pop" in n:
        return _sweep(900, 300, 0.12, 25)
    if "boing" in n or "bounce" in n:
        return [s * (1 + 0.5 * math.sin(i / RATE * 2 * math.pi * 18)) for i, s in enumerate(_sweep(220, 520, 0.45, 5))]
    if any(w in n for w in ("chime", "sparkle", "twinkle", "glint", "ding", "sting")):
        return [a + b for a, b in zip(bell(freq("E", 6), 0.9), bell(freq("B", 6), 0.9))]
    if any(w in n for w in ("whoosh", "swish", "breeze", "flap", "rustle")):
        return _noise(0.45, rng, 6)
    if any(w in n for w in ("beep", "tick")):
        return [math.sin(2 * math.pi * 1200 * i / RATE) * (1 if i < RATE * 0.08 else 0) for i in range(int(RATE * 0.1))]
    if any(w in n for w in ("click", "shutter", "clack", "tap")):
        return _noise(0.06, rng, 60)
    if any(w in n for w in ("thump", "plop", "landing", "drop", "door", "thud")):
        return [a + b for a, b in zip(_sweep(140, 60, 0.25, 14), _noise(0.25, rng, 30))]
    if "flash" in n:
        return _sweep(2000, 3000, 0.2, 12)
    return _sweep(600, 700, 0.15, 18)  # neutral soft blip for anything unnamed but synthesisable


def sfx_track(ep: dict[str, Any], out: Path, root: Path | None = None) -> dict[str, Any]:
    """Place each shot's sound effects across the first part of the shot. Foley sounds come from the licensed
    foley library when `root` is given and a match exists; otherwise they are listed, never faked."""
    from . import foley
    dur = float(ep["duration_seconds"])
    rng = random.Random(_seed(ep["episode_id"] + "sfx"))
    tr = Track(dur + 0.5)
    placed, needs_foley = [], []
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            items = sh.get("sfx") or []
            items = items if isinstance(items, list) else [items]
            span = max(0.3, (float(sh["end"]) - float(sh["start"])) * 0.7)
            for k, name in enumerate(items):
                at = float(sh["start"]) + 0.15 + span * k / max(1, len(items))
                s = sfx_samples(str(name), rng)
                if s is None:
                    hit = foley.find(root, str(name)) if root is not None else None
                    if hit is None:
                        needs_foley.append({"shot_id": sh["shot_id"], "sfx": name, "at": round(at, 2)})
                        continue
                    tr.add(at, foley.read_samples(hit[0]), 0.7)
                    placed.append({"shot_id": sh["shot_id"], "sfx": name, "at": round(at, 2), "foley": hit[1]["file"],
                                   "licence": hit[1]["licence"], "source": hit[1]["source"]})
                    continue
                tr.add(at, s, 0.5)
                placed.append({"shot_id": sh["shot_id"], "sfx": name, "at": round(at, 2)})
    sha = tr.write(out, peak=0.4)
    return {"file": str(out), "placed": placed, "needs_foley": needs_foley, "sha256": sha,
            "source": "procedural (project code, original)"}
