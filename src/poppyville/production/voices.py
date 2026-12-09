"""Dialogue voices with local Kokoro TTS (IMPLEMENTED; the real engine is untested here because its model weights
download from Hugging Face, which this workspace cannot reach. Tested with a stand-in synthesiser).

Each narration or dialogue line becomes one WAV with a deterministic name, placed at its caption time. Voices are
stock Kokoro voices (optionally pitch-shifted with ffmpeg), never a cloned or real person's voice. A script may
override a role's voice for one story (story_cast.<role>.voice). The voice map in config/voices.json is a
PROPOSAL until the owner approves it by listening.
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
        raise VoiceUnavailable("ffmpeg is needed for the pitch shift")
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

    caps = build_captions(ep)
    line_end = {}
    for c in caps:
        line_end[c["line_no"]] = c["end"]
    for i, c in enumerate(x for x in caps if x["part"] == 0):
        cap = {"character": c["speaker"], "line": " ".join(c["line"].split()), "start": c["start"],
               "end": line_end[c["line_no"]], "shot_id": shot_at(c["start"])}
        who = cap["character"]
        if who in voice_map.get("never_speak", []):
            problems.append(f"{cap['shot_id']}: {who} must never speak")
            continue
        if who not in chars:
            problems.append(f"{cap['shot_id']}: no voice assigned to '{who}'")
            continue
        cfg = dict(chars[who])
        override = ((ep.get("story_cast") or {}).get(who) or {}).get("voice")
        if override:
            cfg["voice"] = override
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


# ---- ElevenLabs (auditions only, behind the spending guard) ----------------------------------------------------------
ELEVEN_TTS = "https://api.elevenlabs.io/v1/text-to-speech/{voice_id}?output_format=pcm_24000"


def elevenlabs_synth(root: Path, purpose: str = "audition", api_key: str | None = None, fetch=None, post=None,
                     model_id: str = "eleven_multilingual_v2") -> Synth:
    """ElevenLabs voice for auditions. Every call re-checks the account with the spending guard first."""
    import os
    import urllib.request

    from .spend_guard import check_elevenlabs, elevenlabs_fetch, load_policy, log_decision

    key = api_key or os.environ.get("ELEVENLABS_API_KEY")
    fetch = fetch or (lambda: elevenlabs_fetch(key))

    def _post(url: str, body: dict[str, Any]) -> bytes:
        req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                     headers={"xi-api-key": key or "", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()

    post = post or _post

    def synth(text: str, cfg: dict[str, Any]) -> tuple[list[float], int]:
        voice_id = cfg.get("elevenlabs_voice_id")
        if not voice_id:
            raise VoiceUnavailable("no ElevenLabs voice id for this character (set elevenlabs_voice_id in config/voices.json)")
        res = check_elevenlabs(load_policy(root), purpose, len(text), fetch)
        log_decision(root, res)
        res.raise_if_blocked()
        pcm = post(ELEVEN_TTS.format(voice_id=voice_id), {"text": text, "model_id": model_id})
        a = array.array("h")
        a.frombytes(pcm[: len(pcm) // 2 * 2])
        return [s / 32768 for s in a], 24000

    return synth


def audition(root: Path, character: str, lines: list[str], out_dir: Path, engine: str = "kokoro",
             synth: Synth | None = None) -> list[Path]:
    """Write sample lines for one character so the owner can listen and approve a voice."""
    vm = load_voice_map(root)
    if character in vm.get("never_speak", []):
        raise VoiceUnavailable(f"{character} never speaks")
    cfg = vm["characters"].get(character)
    if not cfg:
        raise VoiceUnavailable(f"no voice entry for {character}")
    if synth is None:
        synth = kokoro_synth(vm.get("lang_code", "a")) if engine == "kokoro" else elevenlabs_synth(root)
    out = []
    for i, line in enumerate(lines, 1):
        samples, rate = synth(line, cfg)
        f = out_dir / f"{character}-{engine}-{i:02d}.wav"
        _write_wav(f, samples, rate)
        if engine == "kokoro":
            _pitch(f, float(cfg.get("pitch", 1.0)), rate)
        out.append(f)
    return out
