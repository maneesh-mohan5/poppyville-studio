"""Animatic renderer (WORKING, free): turns a script JSON into a timed, playable storyboard video with ffmpeg.

An animatic is a timing and story check, NOT an episode. Every frame is stamped "ANIMATIC - NOT FINAL", the file is
written under assets/ (git-ignored), and it must never be attached to the tracker as the episode video.

Idea adapted from the reference reels where Claude assembles a video from a folder with ffmpeg; here it runs fully
offline at zero cost.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
import textwrap
from pathlib import Path
from typing import Any

W, H, FPS = 1080, 1920, 24

# Character signature colours (character bible: colour coding).
CHAR_COLOURS = {"oliver": "#1F7A7A", "emma": "#E8503A", "sophie": "#A98BE0", "leo": "#5BB8E8",
                "max": "#FFC83D", "charlie": "#C8963E", "daisy": "#222222"}
BEAT_COLOURS = {"hook": "#E8503A", "situation": "#5BB8E8", "incident": "#FFC83D", "resolution": "#5DB85C", "payoff": "#A98BE0"}

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
]


class AnimaticError(RuntimeError):
    pass


def find_font(explicit: str | None = None) -> str:
    for c in ([explicit] if explicit else []) + [os.environ.get("POPPYVILLE_FONT", "")] + FONT_CANDIDATES:
        if c and Path(c).is_file():
            return c
    if shutil.which("fc-match"):
        out = subprocess.run(["fc-match", "-f", "%{file}", "sans:bold"], capture_output=True, text=True).stdout.strip()
        if out and Path(out).is_file():
            return out
    raise AnimaticError("no usable font found; set POPPYVILLE_FONT to a .ttf file")


def _ff_path(p: Path | str) -> str:
    """Escape a path for use inside an ffmpeg filter argument (Windows drive colons, quotes)."""
    return str(p).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")


def _text(v: Any) -> str:
    if v is None:
        return ""
    if isinstance(v, list):
        return "  ".join(_text(x) for x in v)
    if isinstance(v, str):
        return re.sub(r"\s*\([^)]*\)", "", v).strip()
    if isinstance(v, dict):
        return str(v.get("text") or v.get("value") or "")
    return str(v)


def _on_screen(v: Any) -> str:
    """Short items (numerals) stay on one line; longer text is wrapped so it fits the frame."""
    items = [_text(x) for x in v] if isinstance(v, list) else [_text(v)]
    items = [i for i in items if i]
    if all(len(i) <= 3 for i in items):
        return "  ".join(items)
    return "\n".join(textwrap.fill(i, 16) for i in items)


def shot_cards(ep: dict[str, Any], bible: dict[str, Any]) -> list[dict[str, Any]]:
    """Plain data for each card, so the layout can be tested without ffmpeg."""
    names = {cid: c["name"] for cid, c in bible["characters"].items()}
    cards = []
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            speakers = [d["character"] for d in sh.get("dialogue") or []]
            lead = speakers[0] if speakers else (sh.get("characters") or [None])[0]
            body = textwrap.fill(sh.get("action", ""), 29)
            lines = [f'{names.get(d["character"], d["character"])}: "{d["line"]}"' for d in sh.get("dialogue") or []]
            cards.append({
                "shot_id": sh["shot_id"], "start": float(sh["start"]), "end": float(sh["end"]),
                "duration": round(float(sh["end"]) - float(sh["start"]), 3),
                "beat": sc.get("beat", ""), "beat_colour": BEAT_COLOURS.get(sc.get("beat", ""), "#888888"),
                "lead_colour": CHAR_COLOURS.get(lead or "", "#888888"),
                "header": f'{sh["shot_id"]}  {sc.get("beat", "").upper()}  {sh.get("shot_type", "")}',
                "cast": ", ".join(names.get(c, c) for c in sh.get("characters") or []),
                "body": body,
                "dialogue": "\n".join(textwrap.fill(l, 27) for l in lines),
                "on_screen": _on_screen(sh.get("on_screen_text")),
                "sfx": textwrap.fill("SFX: " + _text(sh.get("sfx")), 44) if sh.get("sfx") else "",
            })
    return cards


def render_animatic(ep: dict[str, Any], bible: dict[str, Any], out_path: Path, font: str | None = None,
                    ffmpeg: str = "ffmpeg") -> Path:
    if not shutil.which(ffmpeg):
        raise AnimaticError("ffmpeg not found on PATH (install it: see docs/free-production-pipeline.md)")
    fontfile = find_font(font)
    cards = shot_cards(ep, bible)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="pv-animatic-") as td:
        tdir = Path(td)
        seg_list = []
        for i, c in enumerate(cards):
            files = {}
            for key in ("header", "cast", "body", "dialogue", "on_screen", "sfx"):
                f = tdir / f"{i:02d}_{key}.txt"
                f.write_text(c[key] or " ", encoding="utf-8")
                files[key] = _ff_path(f)
            ff = _ff_path(fontfile)
            dt = lambda key, size, colour, y, x="(w-text_w)/2": (  # noqa: E731
                f"drawtext=fontfile='{ff}':textfile='{files[key]}':expansion=none:fontsize={size}:fontcolor={colour}"
                f":x={x}:y={y}:line_spacing=10")
            tc = (f"drawtext=fontfile='{ff}':expansion=normal:fontsize=44:fontcolor=#333333:x=60:y=h-150:"
                  f"text='%{{pts\\:hms\\:{c['start']}}}'")
            vf = ",".join([
                f"drawbox=x=0:y=0:w=iw:h=170:color={c['beat_colour']}:t=fill",
                f"drawbox=x=0:y=170:w=24:h=ih-170:color={c['lead_colour']}:t=fill",
                dt("header", 42, "white", 66, "50"),
                dt("cast", 40, "#555555", 230),
                dt("body", 54, "#222222", 360, "90"),
                dt("on_screen", 120 if "\n" not in c["on_screen"] and len(c["on_screen"]) <= 16 else 68,
                   c["lead_colour"], "h*0.50"),
                dt("dialogue", 58, "#1F3A5F", "h*0.66", "90"),
                dt("sfx", 36, "#777777", "h-260", "90"),
                tc,
                f"drawtext=fontfile='{ff}':text='ANIMATIC - NOT FINAL':expansion=none:fontsize=40:fontcolor=#E8503A:"
                f"x=w-text_w-50:y=h-150",
            ])
            seg = tdir / f"seg_{i:02d}.mp4"
            cmd = [ffmpeg, "-v", "error", "-y",
                   "-f", "lavfi", "-i", f"color=c=#FFF4E0:s={W}x{H}:r={FPS}:d={c['duration']}",
                   "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo",
                   "-vf", vf, "-t", str(c["duration"]), "-shortest",
                   "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", str(seg)]
            r = subprocess.run(cmd, capture_output=True, text=True)
            if r.returncode != 0:
                raise AnimaticError(f"ffmpeg failed on shot {c['shot_id']}: {r.stderr.strip()[:400]}")
            seg_list.append(seg)
        lst = tdir / "list.txt"
        lst.write_text("".join(f"file '{s.as_posix()}'\n" for s in seg_list), encoding="utf-8")
        r = subprocess.run([ffmpeg, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy",
                            "-movflags", "+faststart", str(out_path)], capture_output=True, text=True)
        if r.returncode != 0:
            raise AnimaticError(f"ffmpeg concat failed: {r.stderr.strip()[:400]}")
    if not out_path.is_file() or out_path.stat().st_size == 0:
        raise AnimaticError("ffmpeg reported success but no file was written")
    return out_path


def probe_duration(path: Path, ffprobe: str = "ffprobe") -> float:
    r = subprocess.run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())
