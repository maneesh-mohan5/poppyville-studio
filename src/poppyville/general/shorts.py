"""Short-video audio builder (free, offline): voices (Kokoro), music bed, sound effects and a timeline.

A short is a list of scenes; each scene has spoken lines (narrator or a character) and sound effects. The video
length follows the voices, so a short can be any length the content needs. Output, in out_dir:

    mix.wav         narration + character voices + music (ducked under speech) + sound effects
    timeline.json   scene and line timings, per-word timings for captions, and a mouth-open curve per frame
                    (30 fps) used to lip-sync the animated characters

Spec (shorts/<id>/short.json):
    {"id": "GS-0001", "title": "...", "music": {"mood": "mystery"},
     "cast": {"N": {"voice": "af_heart"}, "BENNY": {"voice": "am_puck", "speed": 1.05}},
     "scenes": [{"id": "s1", "lines": [{"who": "N", "text": "...", "tone": "excited"}],
                 "sfx": [{"name": "crack", "at": 0.4}], "hold": 0.4, "min": 2.0}]}
"""
from __future__ import annotations

import json
import math
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from .voice import _trim_silence, onnx_synth

RATE = 24000
FPS = 30
TONE_SPEED = {"curious": 1.0, "excited": 1.1, "playful": 1.05, "calm": 0.95, "serious": 0.92, "suspense": 0.88,
              "whisper": 0.9, "shout": 1.12}


# ---------------------------------------------------------------- synth helpers

def _t(dur: float) -> np.ndarray:
    return np.arange(int(dur * RATE)) / RATE


def _env(n: int, a: float = 0.005, r: float = 0.2) -> np.ndarray:
    e = np.ones(n)
    na, nr = max(1, int(a * RATE)), max(1, min(n, int(r * RATE)))
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e


def _noise(dur: float, rng: np.random.Generator) -> np.ndarray:
    return rng.uniform(-1, 1, int(dur * RATE))


def _lowpass(x: np.ndarray, k: float) -> np.ndarray:
    """One-pole low-pass; k in (0,1], smaller = darker."""
    y = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc)
        y[i] = acc
    return y


def _sweep(f0: float, f1: float, dur: float, shape: str = "sine") -> np.ndarray:
    t = _t(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * math.pi * np.cumsum(f) / RATE
    return np.sin(ph) if shape == "sine" else np.sign(np.sin(ph)) * 0.6


def sfx(name: str, rng: np.random.Generator) -> np.ndarray:
    n = name.lower()
    if n == "whoosh":
        x = _lowpass(_noise(0.55, rng), 0.18) * np.hanning(int(0.55 * RATE)) * 2.2
    elif n == "whoosh_down":
        x = _lowpass(_noise(1.4, rng), 0.12) * np.hanning(int(1.4 * RATE)) * 2.4 + 0.25 * _sweep(900, 120, 1.4) * np.hanning(int(1.4 * RATE))
    elif n == "crack":
        x = np.concatenate([_noise(0.03, rng) * 1.0, _lowpass(_noise(0.4, rng), 0.3) * np.exp(-_t(0.4) * 12)])
    elif n == "thud":
        x = (np.sin(2 * math.pi * 55 * _t(0.5)) + 0.6 * _lowpass(_noise(0.5, rng), 0.05)) * np.exp(-_t(0.5) * 9)
    elif n == "dig":
        x = _lowpass(_noise(0.22, rng), 0.35) * np.exp(-_t(0.22) * 18) + 0.3 * np.sin(2 * math.pi * 140 * _t(0.22)) * np.exp(-_t(0.22) * 30)
    elif n == "clink":
        t = _t(0.9)
        x = sum(np.sin(2 * math.pi * f * t) * np.exp(-t * d) for f, d in ((2637, 6), (3951, 8), (5274, 11))) * 0.45
    elif n == "shimmer":
        t = _t(1.6)
        x = sum(np.sin(2 * math.pi * f * t + i) * np.exp(-t * 2.2) * (0.5 + 0.5 * np.sin(t * 30 + i))
                for i, f in enumerate((1568, 2093, 2637, 3136, 4186))) * 0.22
    elif n == "coins":
        x = np.zeros(int(1.2 * RATE))
        for _ in range(14):
            s = int(rng.uniform(0, 1.0) * RATE)
            c = sfx("clink", rng)[: int(0.3 * RATE)] * rng.uniform(0.3, 0.7)
            x[s:s + len(c)] += c[: len(x) - s]
    elif n == "pop":
        x = _sweep(300, 1200, 0.09) * np.exp(-_t(0.09) * 25)
    elif n == "boing":
        t = _t(0.6)
        x = np.sin(2 * math.pi * (180 + 90 * np.sin(t * 40) * np.exp(-t * 5)) * t) * np.exp(-t * 5)
    elif n == "riser":
        x = (_lowpass(_noise(1.5, rng), 0.25) * 0.6 + 0.4 * _sweep(200, 1600, 1.5)) * np.linspace(0, 1, int(1.5 * RATE)) ** 2
    elif n == "hit":
        x = (np.sin(2 * math.pi * 48 * _t(1.2)) * 1.1 + _lowpass(_noise(1.2, rng), 0.2) * 0.8) * np.exp(-_t(1.2) * 4)
    elif n == "alarm":
        t = _t(1.8)
        gate = (np.floor(t * 8) % 2 == 0).astype(float)
        x = np.sign(np.sin(2 * math.pi * 1900 * t)) * 0.28 * gate
    elif n == "ding":
        t = _t(1.2)
        x = (np.sin(2 * math.pi * 1318 * t) + 0.4 * np.sin(2 * math.pi * 2636 * t)) * np.exp(-t * 3) * 0.6
    elif n == "cash":
        x = np.concatenate([sfx("pop", rng) * 0.5, np.zeros(int(0.05 * RATE)), sfx("ding", rng)])
    elif n == "tick":
        x = _lowpass(_noise(0.04, rng), 0.6) * np.exp(-_t(0.04) * 80)
    elif n == "glitch":
        x = np.sign(np.sin(2 * math.pi * 120 * _t(0.35))) * (rng.uniform(0, 1, int(0.35 * RATE)) > 0.5) * 0.4
    elif n == "swoosh_up":
        x = _lowpass(_noise(0.5, rng), 0.25) * np.hanning(int(0.5 * RATE)) * 1.5 + 0.2 * _sweep(300, 1400, 0.5) * np.hanning(int(0.5 * RATE))
    else:
        raise ValueError(f"unknown sound effect {name!r}")
    x = x * _env(len(x), 0.002, min(0.15, len(x) / RATE / 3))
    return x.astype(np.float32)


# ---------------------------------------------------------------- music

MOODS = {
    # chords as semitone roots relative to A (220 Hz), minor/major quality, bpm
    "mystery": {"bpm": 92, "chords": [(0, "m"), (-4, "M"), (-7, "M"), (-2, "M")], "beat": "soft"},
    "dreamy": {"bpm": 84, "chords": [(3, "M"), (-2, "M"), (0, "m"), (-4, "M")], "beat": "none"},
    "upbeat": {"bpm": 112, "chords": [(3, "M"), (-2, "M"), (0, "m"), (-4, "M")], "beat": "pop"},
    "tense": {"bpm": 100, "chords": [(0, "m"), (1, "M"), (0, "m"), (-2, "M")], "beat": "soft"},
    "curious": {"bpm": 104, "chords": [(3, "M"), (8, "M"), (5, "m"), (-2, "M")], "beat": "pop"},
}


def _chord_freqs(root: int, q: str) -> list[float]:
    third = 4 if q == "M" else 3
    base = 220 * 2 ** (root / 12)
    return [base, base * 2 ** (third / 12), base * 2 ** (7 / 12)]


def music_bed(mood: str, dur: float, seed: int = 7) -> np.ndarray:
    m = MOODS.get(mood, MOODS["curious"])
    rng = np.random.default_rng(seed)
    beat = 60 / m["bpm"]
    bar = beat * 4
    out = np.zeros(int((dur + 2) * RATE), dtype=np.float64)
    nbars = int(dur / bar) + 2
    for b in range(nbars):
        root, q = m["chords"][b % len(m["chords"])]
        fs = _chord_freqs(root, q)
        s0 = int(b * bar * RATE)
        t = _t(bar)
        # warm pad
        pad = sum(np.sin(2 * math.pi * f * t) + 0.3 * np.sin(2 * math.pi * f * 2.003 * t) for f in fs) / 6
        pad *= _env(len(t), 0.3, 0.4)
        # bass
        bass = np.sin(2 * math.pi * fs[0] / 2 * t) * 0.35 * _env(len(t), 0.01, 0.3)
        # arpeggio plucks (8ths)
        arp = np.zeros(len(t))
        notes = fs + [fs[0] * 2, fs[1] * 2]
        for k in range(8):
            f = notes[int(rng.integers(0, len(notes)))] * 2
            st = int(k * beat / 2 * RATE)
            tt = _t(beat / 2 * 1.5)
            p = (np.sin(2 * math.pi * f * tt) + 0.3 * np.sin(2 * math.pi * 2 * f * tt)) * np.exp(-tt * 7) * 0.22
            arp[st:st + len(p)] += p[: len(arp) - st]
        seg = pad * 0.5 + bass + arp
        if m["beat"] != "none":
            for k in range(4):
                st = int(k * beat * RATE)
                kick = np.sin(2 * math.pi * (50 + 80 * np.exp(-_t(0.25) * 30)) * _t(0.25)) * np.exp(-_t(0.25) * 12)
                seg[st:st + len(kick)] += kick[: len(seg) - st] * (0.55 if m["beat"] == "pop" else 0.35)
                hs = st + int(beat / 2 * RATE)
                hat = rng.uniform(-1, 1, int(0.05 * RATE)) * np.exp(-_t(0.05) * 90) * 0.08
                if hs < len(seg):
                    seg[hs:hs + len(hat)] += hat[: len(seg) - hs]
        if s0 >= len(out):
            break
        out[s0:s0 + len(seg)] += seg[: len(out) - s0]
    out = out[: int(dur * RATE)]
    out *= _env(len(out), 1.0, 1.5)
    return (out / (np.max(np.abs(out)) + 1e-9)).astype(np.float32)


# ---------------------------------------------------------------- build

def _word_times(text: str, start: float, spoken: float) -> list[dict[str, Any]]:
    words = text.split()
    weights = [max(2, len(re.sub(r"[^\w]", "", w))) + (3 if re.search(r"[.,!?…]$", w) else 0) for w in words]
    tot = sum(weights)
    out, acc = [], start
    for w, k in zip(words, weights):
        d = spoken * k / tot
        out.append({"w": w, "s": round(acc, 3), "e": round(acc + d, 3)})
        acc += d
    return out


def build_short(spec: dict[str, Any], out_dir: Path, synth=None, lufs: float = -14.0) -> dict[str, Any]:
    synth = synth or onnx_synth()
    rng = np.random.default_rng(11)
    cast = spec["cast"]
    voice_parts: list[tuple[float, np.ndarray]] = []
    sfx_parts: list[tuple[float, np.ndarray, float]] = []
    scenes_out = []
    t = 0.0
    for sc in spec["scenes"]:
        s_start = t
        t += sc.get("lead", 0.15)
        lines_out = []
        for ln in sc.get("lines", []):
            who = cast[ln["who"]]
            speed = who.get("speed", 1.0) * TONE_SPEED.get(ln.get("tone", ""), 1.0)
            lang = who.get("lang", "en-gb" if who["voice"].startswith("b") else "en-us")
            samples, r = synth(ln["text"], who["voice"], speed, lang)
            samples = _trim_silence(np.asarray(samples, dtype=np.float32), r)
            gain = who.get("gain", 1.0)
            voice_parts.append((t, samples * gain))
            spoken = len(samples) / RATE
            lines_out.append({"who": ln["who"], "text": ln["text"], "start": round(t, 3), "end": round(t + spoken, 3),
                              "words": _word_times(ln["text"], t, spoken)})
            t += spoken + ln.get("gap", 0.28)
        t = max(t, s_start + sc.get("min", 0.0)) + sc.get("hold", 0.2)
        for fx in sc.get("sfx", []):
            sfx_parts.append((s_start + fx.get("at", 0.0), sfx(fx["name"], rng), fx.get("gain", 0.8)))
        scenes_out.append({"id": sc["id"], "start": round(s_start, 3), "end": round(t, 3), "lines": lines_out})
    total = t + spec.get("tail", 0.6)
    n = int(total * RATE)
    voice = np.zeros(n, dtype=np.float32)
    for st, s in voice_parts:
        i = int(st * RATE)
        voice[i:i + len(s)] += s[: n - i]
    fx = np.zeros(n, dtype=np.float32)
    for st, s, g in sfx_parts:
        i = int(st * RATE)
        if i < n:
            fx[i:i + len(s)] += s[: n - i] * g
    mus = music_bed(spec.get("music", {}).get("mood", "curious"), total, seed=hash(spec["id"]) % 1000)
    # duck music under speech
    env = np.abs(voice)
    win = int(0.25 * RATE)
    env = np.convolve(env, np.ones(win) / win, mode="same")
    duck = 1.0 - 0.65 * np.clip(env / (env.max() + 1e-9) * 6, 0, 1)
    mix = voice / (np.abs(voice).max() + 1e-9) * 0.85 + fx * 0.55 + mus * spec.get("music", {}).get("level", 0.16) * duck
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.95
    out_dir.mkdir(parents=True, exist_ok=True)
    import soundfile as sf  # type: ignore  # noqa: PLC0415
    raw = out_dir / "mix_raw.wav"
    sf.write(str(raw), mix, RATE, subtype="PCM_16")
    final = out_dir / "mix.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", f"loudnorm=I={lufs}:TP=-1.5:LRA=11", "-ar", "48000",
                    str(final)], check=True)
    raw.unlink()
    # mouth curve per frame from voice energy
    per = RATE // FPS
    frames = int(total * FPS)
    mouth = []
    vmax = np.abs(voice).max() + 1e-9
    for f in range(frames):
        seg = voice[f * per:(f + 1) * per]
        v = float(np.sqrt(np.mean(seg ** 2)) / vmax * 4.0) if len(seg) else 0.0
        mouth.append(round(min(1.0, v), 2))
    tl = {"id": spec["id"], "title": spec.get("title"), "fps": FPS, "duration": round(total, 3),
          "frames": frames, "scenes": scenes_out, "mouth": mouth}
    (out_dir / "timeline.json").write_text(json.dumps(tl), encoding="utf-8")
    return tl


def main(argv: list[str] | None = None) -> int:
    import sys  # noqa: PLC0415
    args = argv if argv is not None else sys.argv[1:]
    spec_path = Path(args[0])
    out_dir = Path(args[1])
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    tl = build_short(spec, out_dir)
    print(f"{tl['id']}: {tl['duration']:.1f}s, {len(tl['scenes'])} scenes")
    for s in tl["scenes"]:
        print(f"  {s['id']}: {s['start']:.2f}-{s['end']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
