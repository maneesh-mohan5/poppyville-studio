"""Automatic technical QC for a rendered video file.

WORKING (free; ffmpeg/ffprobe only). Measures the file and checks what a machine can check reliably:
real playable .mp4, resolution, frame rate, duration against the script, an audio track, loudness (EBU R128,
target about -14 LUFS) and true peak (clipping), long black stretches, a caption track, and whether the
video was assembled from placeholders (a draft).

This is NOT the full QC. Character consistency, hands, faces, outfits, lip-sync and child safety still need the
human rubric in bible/visual-style-guide.md and the child-safety audit. A pass here never approves anything.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..editing.assemble import load_sidecar
from ..editing.ffmpeg_tools import FINAL_FORMAT, FFmpegError, VideoFormat, parse_rate, probe, run_ffmpeg

SCOPE_NOTE = ("Technical checks only. The human rubric (bible/visual-style-guide.md) and the child-safety audit "
              "are still required; this report never approves a video.")

_I_RE = re.compile(r"I:\s+(-?[\d.]+|-inf)\s+LUFS")
_TP_RE = re.compile(r"True peak:\s*\n\s*Peak:\s+(-?[\d.]+|-inf)\s+dBFS")
_LRA_RE = re.compile(r"LRA:\s+(-?[\d.]+)\s+LU")
_BLACK_RE = re.compile(r"black_start:\s*([\d.]+)\s+black_end:\s*([\d.]+)\s+black_duration:\s*([\d.]+)")


@dataclass
class QCThresholds:
    width: int = FINAL_FORMAT.width
    height: int = FINAL_FORMAT.height
    fps: float = FINAL_FORMAT.fps
    duration_tolerance: float = 0.5
    lufs_target: float = -14.0
    lufs_tolerance: float = 2.0
    max_true_peak: float = -1.0
    silent_below_lufs: float = -60.0
    max_black_fraction: float = 0.10
    black_min_seconds: float = 0.5

    @classmethod
    def for_format(cls, fmt: VideoFormat) -> "QCThresholds":
        return cls(width=fmt.width, height=fmt.height, fps=fmt.fps)


@dataclass
class QCReport:
    file: str
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    measurements: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return not self.errors

    def to_dict(self) -> dict[str, Any]:
        return {"file": self.file, "passed": self.passed, "errors": self.errors, "warnings": self.warnings,
                "measurements": self.measurements, "scope": SCOPE_NOTE,
                "checked_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}

    def format(self) -> str:
        head = f"{self.file}: {'PASS' if self.passed else 'FAIL'} ({len(self.errors)} errors, {len(self.warnings)} warnings)"
        lines = [head] + [f"  ERROR   {e}" for e in self.errors] + [f"  WARNING {w}" for w in self.warnings]
        m = self.measurements
        if m:
            lines.append(f"  measured: {m.get('width')}x{m.get('height')} @ {m.get('fps')} fps, {m.get('duration')} s, "
                         f"loudness {m.get('integrated_lufs')} LUFS, true peak {m.get('true_peak_dbfs')} dBFS, "
                         f"black {m.get('black_seconds')} s, captions={'yes' if m.get('has_captions') else 'no'}")
        lines.append(f"  note: {SCOPE_NOTE}")
        return "\n".join(lines)


def _num(s: str | None) -> float | None:
    if s is None:
        return None
    return float("-inf") if s == "-inf" else float(s)


def parse_ebur128(stderr: str) -> dict[str, float | None]:
    """Parse the ebur128 filter's final summary (the last values printed win)."""
    i = _I_RE.findall(stderr)
    tp = _TP_RE.findall(stderr)
    lra = _LRA_RE.findall(stderr)
    return {"integrated_lufs": _num(i[-1]) if i else None,
            "true_peak_dbfs": _num(tp[-1]) if tp else None,
            "loudness_range_lu": _num(lra[-1]) if lra else None}


def parse_blackdetect(stderr: str) -> list[dict[str, float]]:
    return [{"start": float(a), "end": float(b), "duration": float(c)} for a, b, c in _BLACK_RE.findall(stderr)]


def measure(video: Path, thresholds: QCThresholds | None = None) -> dict[str, Any]:
    """Probe the file and run one analysis pass (black frames + loudness)."""
    th = thresholds or QCThresholds()
    info = probe(video)
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    subs = [s for s in streams if s.get("codec_type") == "subtitle"]
    m: dict[str, Any] = {
        "format_name": info.get("format", {}).get("format_name"),
        "duration": round(float(info.get("format", {}).get("duration") or 0), 3),
        "size_bytes": int(info.get("format", {}).get("size") or 0),
        "has_video": v is not None, "has_audio": a is not None, "has_captions": bool(subs),
        "width": v.get("width") if v else None, "height": v.get("height") if v else None,
        "fps": round(parse_rate(v.get("avg_frame_rate") or v.get("r_frame_rate")), 3) if v else None,
        "video_codec": v.get("codec_name") if v else None, "audio_codec": a.get("codec_name") if a else None,
    }
    if v is None:
        return m
    graph = f"[0:v]blackdetect=d={th.black_min_seconds}:pix_th=0.10[vo]"
    maps = ["-map", "[vo]"]
    if a is not None:
        graph += ";[0:a]ebur128=peak=true[ao]"
        maps += ["-map", "[ao]"]
    proc = run_ffmpeg(["-i", str(video), "-filter_complex", graph, *maps, "-f", "null", "-"])
    blacks = parse_blackdetect(proc.stderr)
    m["black_intervals"] = blacks
    m["black_seconds"] = round(sum(b["duration"] for b in blacks), 3)
    if a is not None:
        m.update(parse_ebur128(proc.stderr))
    return m


def evaluate(file: str, m: dict[str, Any], expected_duration: float | None, th: QCThresholds,
             animatic: bool = False, sidecar: dict[str, Any] | None = None) -> QCReport:
    """Turn measurements into errors and warnings. Pure function (no ffmpeg), so it is easy to test."""
    r = QCReport(file=file, measurements=m)
    if not file.lower().endswith(".mp4"):
        r.errors.append("not an .mp4 file")
    if not m.get("has_video"):
        r.errors.append("no video stream: the file is not a playable video")
        return r
    if (m.get("width"), m.get("height")) != (th.width, th.height):
        r.errors.append(f"resolution is {m.get('width')}x{m.get('height')}; expected {th.width}x{th.height} (9:16)")
    if m.get("fps") is None or abs(m["fps"] - th.fps) > 0.05:
        r.errors.append(f"frame rate is {m.get('fps')} fps; expected {th.fps}")
    if expected_duration is not None and abs(m.get("duration", 0) - expected_duration) > th.duration_tolerance:
        r.errors.append(f"duration is {m.get('duration')} s; the script runs {expected_duration} s "
                        f"(tolerance {th.duration_tolerance} s)")
    if not m.get("has_captions"):
        r.warnings.append("no caption track in the file (upload the .srt separately, or re-assemble)")

    if animatic:
        r.warnings.append("animatic preview: timing check only; never publishable")
        return r

    if sidecar and sidecar.get("draft"):
        r.errors.append("assembled with placeholders (draft): missing clips "
                        f"{', '.join(sidecar.get('placeholder_clips') or []) or 'none'}, "
                        f"missing audio {len(sidecar.get('skipped_audio') or [])} file(s)")
    if not m.get("has_audio"):
        r.errors.append("no audio track")
    else:
        lufs, tp = m.get("integrated_lufs"), m.get("true_peak_dbfs")
        if lufs is None:
            r.errors.append("loudness could not be measured")
        elif lufs <= th.silent_below_lufs:
            r.errors.append(f"audio is silent ({lufs} LUFS)")
        elif abs(lufs - th.lufs_target) > th.lufs_tolerance:
            r.errors.append(f"loudness {lufs} LUFS is outside {th.lufs_target} +/- {th.lufs_tolerance} LUFS")
        if tp is not None and tp > th.max_true_peak:
            r.errors.append(f"true peak {tp} dBFS is above {th.max_true_peak} dBFS (risk of clipping)")
    dur = m.get("duration") or 0
    black = m.get("black_seconds") or 0
    if dur and black / dur > th.max_black_fraction:
        r.errors.append(f"{black} s of the video is black ({black / dur:.0%}); limit {th.max_black_fraction:.0%}")
    for b in m.get("black_intervals") or []:
        r.warnings.append(f"black from {b['start']:.2f} s to {b['end']:.2f} s: check it is an intended fade")
    return r


def check_video(video: str | Path, expected_duration: float | None = None, animatic: bool = False,
                thresholds: QCThresholds | None = None) -> QCReport:
    video = Path(video)
    th = thresholds or QCThresholds()
    if not video.is_file() or video.stat().st_size == 0:
        r = QCReport(file=str(video))
        r.errors.append("file does not exist or is empty: there is no video")
        return r
    try:
        m = measure(video, th)
    except FFmpegError as exc:
        r = QCReport(file=str(video))
        r.errors.append(f"ffmpeg could not read the file: {exc}")
        return r
    return evaluate(str(video), m, expected_duration, th, animatic=animatic, sidecar=load_sidecar(video))
