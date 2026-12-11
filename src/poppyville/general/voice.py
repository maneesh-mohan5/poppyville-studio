"""Narration audio for general-audience videos with local Kokoro (kokoro-onnx). Free, offline, no account.

Each beat is spoken with the narrator cast by ``narrator.cast_narrator`` (Voice A by default, pace per mood/tone)
and placed at the beat's start time in one WAV the length of the video. A beat whose speech runs past its end is
reported so the script (or the beat timing) can be adjusted; nothing is cut off silently.

Model files live outside the repo (default C:/Users/<you>/Tools/kokoro, override with POPPYVILLE_KOKORO_DIR).
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Callable

from .narrator import cast_narrator

Synth = Callable[[str, str, float, str], tuple[Any, int]]  # (text, voice, speed, lang) -> (float samples, rate)


class VoiceUnavailable(RuntimeError):
    pass


def kokoro_dir() -> Path:
    return Path(os.environ.get("POPPYVILLE_KOKORO_DIR", Path.home() / "Tools" / "kokoro"))


def onnx_synth(model_dir: Path | None = None) -> Synth:
    d = model_dir or kokoro_dir()
    try:
        from kokoro_onnx import Kokoro  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise VoiceUnavailable("kokoro-onnx is not installed (pip install -e .[voice])") from exc
    model, voices = d / "kokoro-v1.0.onnx", d / "voices-v1.0.bin"
    if not model.exists() or not voices.exists():
        raise VoiceUnavailable(f"Kokoro model files not found in {d}")
    k = Kokoro(str(model), str(voices))

    def synth(text: str, voice: str, speed: float, lang: str) -> tuple[Any, int]:
        return k.create(text, voice=voice, speed=speed, lang=lang)

    return synth


def _trim_silence(samples: Any, rate: int, floor: float = 0.004) -> Any:
    """Drop leading/trailing near-silence so each beat starts on its first word."""
    n = len(samples)
    a = 0
    while a < n and abs(float(samples[a])) < floor:
        a += 1
    b = n
    while b > a and abs(float(samples[b - 1])) < floor:
        b -= 1
    pad = int(0.03 * rate)
    return samples[max(0, a - pad):min(n, b + pad)]


def render_narration(script: dict[str, Any], mode: dict[str, Any], out_dir: Path,
                     synth: Synth | None = None, lead_in: float = 0.15) -> dict[str, Any]:
    """Write narration.wav and narration.json (per-beat timings) into out_dir. Returns the timing report."""
    import numpy as np  # noqa: PLC0415  (installed with kokoro-onnx)
    import soundfile as sf  # type: ignore  # noqa: PLC0415

    synth = synth or onnx_synth()
    cast = cast_narrator(script, mode)
    rate = 24000
    total = float(script["duration_seconds"])
    track = np.zeros(int(total * rate), dtype=np.float32)
    beats_out = []
    for beat, delivery in zip(script["beats"], cast["beats"]):
        text = (beat.get("narration") or "").strip()
        start = float(beat["start"]) + (lead_in if float(beat["start"]) == 0 else 0.0)
        if not text:
            beats_out.append({"id": beat["id"], "start": start, "end": start, "spoken": 0.0, "overrun": 0.0})
            continue
        samples, r = synth(text, cast["voice"], delivery["speed"], cast["lang"])
        if r != rate:
            raise VoiceUnavailable(f"unexpected sample rate {r}")
        samples = _trim_silence(np.asarray(samples, dtype=np.float32), rate)
        i0 = int(start * rate)
        i1 = min(len(track), i0 + len(samples))
        track[i0:i1] += samples[: i1 - i0]
        spoken = len(samples) / rate
        overrun = max(0.0, start + spoken - float(beat["end"]))
        beats_out.append({"id": beat["id"], "mood": delivery["mood"], "speed": delivery["speed"], "start": round(start, 3),
                          "end": round(start + spoken, 3), "spoken": round(spoken, 3), "overrun": round(overrun, 3)})
    peak = float(np.max(np.abs(track))) or 1.0
    track = track * min(1.0, 0.89 / peak)
    out_dir.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_dir / "narration.wav"), track, rate, subtype="PCM_16")
    report = {"video_id": script.get("video_id"), "voice": cast["voice"], "lang": cast["lang"], "mood": cast["mood"],
              "duration_seconds": total, "beats": beats_out}
    (out_dir / "narration.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
