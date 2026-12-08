"""Thin, dependency-free wrappers around the free ffmpeg / ffprobe command-line tools.

WORKING. Nothing here calls a paid service or uploads anything. The binaries are found through the
POPPYVILLE_FFMPEG / POPPYVILLE_FFPROBE environment variables, or on PATH. A font for on-screen text is
found through POPPYVILLE_FONT, or from common system locations.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


class FFmpegError(RuntimeError):
    pass


@dataclass(frozen=True)
class VideoFormat:
    width: int = 1080
    height: int = 1920
    fps: int = 24

    @property
    def size(self) -> str:
        return f"{self.width}x{self.height}"


FINAL_FORMAT = VideoFormat()

FONT_CANDIDATES = [
    "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf", "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf", "/Library/Fonts/Arial.ttf",
]


def find_tool(name: str) -> str:
    env = os.environ.get(f"POPPYVILLE_{name.upper()}")
    if env:
        found = shutil.which(env)
        if not found:
            raise FFmpegError(f"POPPYVILLE_{name.upper()} is set to {env!r}, which is not an executable file")
        return found
    found = shutil.which(name)
    if not found:
        raise FFmpegError(f"{name} not found: install ffmpeg (free) and put it on PATH, "
                          f"or set POPPYVILLE_{name.upper()} to its full path")
    return found


def available() -> bool:
    try:
        find_tool("ffmpeg")
        find_tool("ffprobe")
        return True
    except FFmpegError:
        return False


def find_font() -> str:
    env = os.environ.get("POPPYVILLE_FONT")
    if env and Path(env).is_file():
        return env
    for cand in FONT_CANDIDATES:
        if Path(cand).is_file():
            return cand
    raise FFmpegError("no font found for on-screen text: set POPPYVILLE_FONT to a .ttf file")


def _tail(text: str, lines: int = 15) -> str:
    return "\n".join(text.strip().splitlines()[-lines:])


def run_ffmpeg(args: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """Run ffmpeg with the given arguments (no shell). Raises FFmpegError with the stderr tail on failure."""
    cmd = [find_tool("ffmpeg"), "-hide_banner", "-nostdin", "-y", *map(str, args)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise FFmpegError(f"ffmpeg failed (exit {proc.returncode}):\n{_tail(proc.stderr)}")
    return proc


def probe(path: str | Path) -> dict[str, Any]:
    cmd = [find_tool("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise FFmpegError(f"ffprobe could not read {path}:\n{_tail(proc.stderr)}")
    return json.loads(proc.stdout or "{}")


def filter_path(p: str | Path) -> str:
    """Quote a file path for a filtergraph option such as fontfile= or textfile= (works for Windows drive paths)."""
    s = Path(p).resolve().as_posix().replace("'", r"'\''").replace(":", r"\:")
    return f"'{s}'"


def concat_list(files: Sequence[Path], list_file: Path) -> Path:
    """Write an ffmpeg concat-demuxer list file."""
    lines = []
    for f in files:
        s = Path(f).resolve().as_posix().replace("'", r"'\''")
        lines.append(f"file '{s}'")
    list_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return list_file


def parse_rate(rate: str | None) -> float:
    if not rate or rate in ("0/0", "0"):
        return 0.0
    if "/" in rate:
        num, den = rate.split("/", 1)
        return float(num) / float(den) if float(den) else 0.0
    return float(rate)
