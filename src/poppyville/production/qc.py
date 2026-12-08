"""Final assembly and automatic media QC (WORKING, ffmpeg/ffprobe).

`finalize` normalises loudness to about -14 LUFS with a true-peak ceiling and keeps the picture untouched.
`media_qc` checks the delivered file: it exists and decodes, length matches the script, 1080x1920 at the planned
frame rate, has an audio track, loudness and true peak are in range, no long black or silent stretches, and the
caption file fits the video. Human review (faces, hands, safety, story) is still required on top.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

TARGET_LUFS, LUFS_TOL, MAX_TRUE_PEAK = -14.0, 2.0, -1.0


class MediaError(RuntimeError):
    pass


def _ff(args: list[str], timeout: int = 900) -> subprocess.CompletedProcess[str]:
    if not shutil.which(args[0]):
        raise MediaError(f"{args[0]} not found on PATH")
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


def finalize(render: Path, out: Path, duration: float | None = None) -> Path:
    """Loudness-normalise the render's audio (two-pass loudnorm); copy the video stream untouched."""
    r = _ff(["ffmpeg", "-hide_banner", "-i", str(render), "-af",
             f"loudnorm=I={TARGET_LUFS}:TP={MAX_TRUE_PEAK - 0.5}:LRA=11:print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        raise MediaError(f"loudness analysis failed: {r.stderr[-300:]}")
    j = json.loads(m.group(0))
    af = (f"loudnorm=I={TARGET_LUFS}:TP={MAX_TRUE_PEAK - 0.5}:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}"
          f":measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out.parent.mkdir(parents=True, exist_ok=True)
    trim = ["-t", f"{duration:.3f}"] if duration else []
    r = _ff(["ffmpeg", "-v", "error", "-y", "-i", str(render), *trim, "-c:v", "copy", "-af", af, "-ar", "48000",
             "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(out)])
    if r.returncode != 0 or not out.is_file() or out.stat().st_size == 0:
        raise MediaError(f"final assembly failed: {r.stderr[-300:]}")
    return out


def probe(path: Path) -> dict[str, Any]:
    r = _ff(["ffprobe", "-v", "error", "-show_entries",
             "format=duration:stream=codec_type,width,height,r_frame_rate", "-of", "json", str(path)])
    if r.returncode != 0:
        raise MediaError(f"ffprobe cannot read {path}: {r.stderr[:200]}")
    return json.loads(r.stdout)


def loudness(path: Path) -> tuple[float | None, float | None]:
    r = _ff(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"])
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)
    p = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", r.stderr)
    to_f = lambda v: None if v in (None, "-inf") else float(v)  # noqa: E731
    return to_f(i[-1] if i else None), to_f(p[-1] if p else None)


def _spans(path: Path, filt: str, key: str) -> list[float]:
    r = _ff(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), *filt.split(" "), "-f", "null", "-"])
    return [float(x) for x in re.findall(key + r"\s*[:=]\s*([\d.]+)", r.stderr)]


def media_qc(path: Path, ep: dict[str, Any], fps: int = 24, srt: Path | None = None) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    def add(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    if not path.is_file() or path.stat().st_size == 0:
        add("file exists", False, f"{path} missing or empty")
        return {"passed": False, "checks": checks}
    try:
        info = probe(path)
    except MediaError as exc:
        add("decodes", False, str(exc))
        return {"passed": False, "checks": checks}
    add("file exists", True, f"{path.stat().st_size} bytes")
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"]["duration"])
    want = float(ep["duration_seconds"])
    add("duration", abs(dur - want) <= 0.25, f"{dur:.2f}s (script {want:.2f}s)")
    add("resolution 1080x1920", bool(v) and (v["width"], v["height"]) == (1080, 1920),
        f"{v['width']}x{v['height']}" if v else "no video stream")
    if v:
        n, d = (int(x) for x in v["r_frame_rate"].split("/"))
        add(f"frame rate {fps}", abs(n / d - fps) < 0.01, f"{n / d:.3f} fps")
    add("audio track", a is not None, "present" if a else "missing")
    if a:
        i, tp = loudness(path)
        add("loudness", i is not None and abs(i - TARGET_LUFS) <= LUFS_TOL, f"{i} LUFS (target {TARGET_LUFS}±{LUFS_TOL})")
        add("true peak", tp is not None and tp <= MAX_TRUE_PEAK + 0.1, f"{tp} dBTP (max {MAX_TRUE_PEAK})")
        silences = _spans(path, "-af silencedetect=n=-50dB:d=2", "silence_duration")
        add("no long silence", not silences, f"{len(silences)} silent stretches over 2s")
    blacks = _spans(path, "-vf blackdetect=d=0.5:pix_th=0.10", "black_duration")
    add("no black frames", not blacks, f"{len(blacks)} black stretches over 0.5s")
    if srt is not None:
        ends = [sum(float(x) * m for x, m in zip(re.split("[:,]", t)[:3], (3600, 60, 1))) + int(t[-3:]) / 1000
                for t in re.findall(r"--> (\d\d:\d\d:\d\d,\d\d\d)", srt.read_text(encoding="utf-8"))]
        add("captions fit", bool(ends) and max(ends) <= dur + 0.05, f"{len(ends)} captions, last ends {max(ends or [0]):.2f}s")
    return {"passed": all(c["ok"] for c in checks), "checks": checks, "file": str(path)}
