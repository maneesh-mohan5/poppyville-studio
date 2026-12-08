"""Dialogue voices with local Kokoro TTS (IMPLEMENTED; the real engine is untested here because its model weights
download from Hugging Face, which this workspace cannot reach. Tested with a stand-in synthesiser).

Each dialogue line becomes one WAV with a deterministic name, placed at its caption time. Child characters use
adult Kokoro voices with a gentle pitch lift (ffmpeg), never a cloned or real child's voice. The voice map in
config/voices.json is a PROPOSAL until the owner approves it by listening.
"""
from __future__ import annotations

import array
import json
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Any, Callable, Iterable

from ..editing import build_captions

Synth = Callable[[str, dict[str, Any]], tuple[list[float], int]]  # (text, voice cfg) -> (samples -1..1, rate)


class VoiceUnavailable(RuntimeError):
    pass


def load_voice_map(root: Path) -> dict[str, Any]:
    return json.loads((root / "config" / "voices.json").read_text(encoding="utf-8"))


def kokoro_synth(lang_code: str = "a") -> Synth:
    """Real engine. Raises VoiceUnavailable if kokoro (or its model) is not installed locally."""
    try:
        from kokoro import KPipeline  # type: ignore
    except Exception as exc:  # noqa: BLE001
        raise VoiceUnavailable("kokoro is not installed (pip install kokoro soundfile; see docs/free-production-pipeline.md)") from exc
    try:
        pipe = KPipeline(lang_code=lang_code)
    except Exception as exc:  # noqa: BLE001  (model download blocked or missing)
        raise VoiceUnavailable(f"kokoro could not load its model: {exc}") from exc

    def synth(text: str, cfg: dict[str, Any]) -> tuple[list[float], int]:
        out: list[float] = []
        for _gs, _ps, audio in pipe(text, voice=cfg["voice"], speed=cfg.get("speed", 1.0)):
            out.extend(float(x) for x in audio)
        return out, 24000

    return synth


def _write_wav(path: Path, samples: Iterable[float], rate: int) -> None:
    data = array.array("h", (int(max(-1.0, min(1.0, s)) * 32767) for s in samples))
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(data.tobytes())


def _pitch(path: Path, factor: float, rate: int) -> None:
    """Raise pitch without changing duration (asetrate + atempo)."""
    if abs(factor - 1.0) < 1e-3:
        return
    if not shutil.which("ffmpeg"):
        raise VoiceUnavailable("ffmpeg is needed for the children's pitch lift")
    tmp = path.with_suffix(".tmp.wav")
    af = f"asetrate={int(rate * factor)},aresample={rate},atempo={1 / factor:.6f}"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-af", af, str(tmp)], capture_output=True, text=True)
    if r.returncode != 0:
        raise VoiceUnavailable(f"pitch lift failed: {r.stderr[:200]}")
    tmp.replace(path)


def wav_seconds(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def synthesize_dialogue(ep: dict[str, Any], voice_map: dict[str, Any], out_dir: Path,
                        synth: Synth | None = None) -> dict[str, Any]:
    """Write one WAV per line; return a manifest with times and any lines that overrun their caption window."""
    synth = synth or kokoro_synth(voice_map.get("lang_code", "a"))
    chars = voice_map["characters"]
    lines, problems = [], []
    shots = [sh for sc in ep["scenes"] for sh in sc["shots"]]

    def shot_at(t: float) -> str:
        return next((sh["shot_id"] for sh in shots if float(sh["start"]) <= t < float(sh["end"])), "?")

    for i, c in enumerate(build_captions(ep)):
        cap = {"character": c["speaker"], "line": " ".join(c["text"].split()), "start": c["start"], "end": c["end"],
               "shot_id": shot_at(c["start"])}
        who = cap["character"]
        if who in voice_map.get("never_speak", []):
            problems.append(f"{cap['shot_id']}: {who} must never speak")
            continue
        if who not in chars:
            problems.append(f"{cap['shot_id']}: no voice assigned to '{who}'")
            continue
        cfg = chars[who]
        samples, rate = synth(cap["line"], cfg)
        f = out_dir / f"{ep['episode_id']}_{i + 1:02d}_{cap['shot_id']}_{who}.wav"
        _write_wav(f, samples, rate)
        _pitch(f, float(cfg.get("pitch", 1.0)), rate)
        secs = wav_seconds(f)
        window = cap["end"] - cap["start"]
        entry = {"file": str(f), "character": who, "voice": cfg["voice"], "line": cap["line"], "shot_id": cap["shot_id"],
                 "at": cap["start"], "seconds": round(secs, 3), "window": round(window, 3)}
        if secs > window + 0.35:
            problems.append(f"{cap['shot_id']}: {who}'s line runs {secs - window:.1f}s past its caption window")
        lines.append(entry)
    return {"engine": voice_map.get("engine"), "voice_map_status": voice_map.get("status"), "lines": lines,
            "problems": problems}
