"""Animatic: a free preview video built straight from a script, before any animation exists.

WORKING. Each shot becomes a coloured card that lasts exactly as long as the shot, showing the shot ID, time,
beat, camera, characters in frame, action, dialogue, sound effects and on-screen text. Script captions are
attached as a soft subtitle track. The result shows the story's pacing and lets the owner review a script as a
video. It is clearly labelled as a preview and is never a publishable video.
"""
from __future__ import annotations

import shutil
import textwrap
from pathlib import Path
from typing import Any

from .captions import build_captions, to_srt
from .ffmpeg_tools import (FINAL_FORMAT, VideoFormat, concat_list, filter_path, find_font, run_ffmpeg)

# Soft, high-contrast-with-dark-text backgrounds; one per scene, cycling.
PALETTE = ["0xFFE8A3", "0xBDE7F5", "0xCDEBC0", "0xF9C9D4", "0xE3D5F7", "0xFFD8B0", "0xD5ECE6"]
FOOTER = "ANIMATIC PREVIEW - timing only, not final art"


def iter_shots(ep: dict[str, Any]):
    """Yield (scene, shot) pairs in timeline order."""
    for sc in ep["scenes"]:
        for sh in sc["shots"]:
            yield sc, sh


def _names(ids: list[str], bible: dict[str, Any] | None) -> list[str]:
    chars = (bible or {}).get("characters", {})
    return [chars.get(c, {}).get("name", c.title()) for c in ids]


def _wrap(text: str, width: int) -> list[str]:
    return textwrap.wrap(text, width=width, break_long_words=True) or [""]


def card_lines(ep: dict[str, Any], scene: dict[str, Any], shot: dict[str, Any], bible: dict[str, Any] | None,
               width_chars: int, max_lines: int) -> tuple[str, list[str]]:
    """Return (header, body lines) for one shot card, wrapped and trimmed to fit."""
    header = f"{ep['episode_id']}  |  Shot {shot['shot_id']}  |  {shot['start']:.1f}-{shot['end']:.1f}s"
    body: list[str] = []
    body += _wrap(f"Scene {scene['scene_no']} - {scene['beat']} - {shot['shot_type']}", width_chars)
    body += _wrap("In shot: " + (", ".join(_names(shot["characters"], bible)) or "nobody"), width_chars)
    body += _wrap(f"Camera: {shot['camera']}", width_chars)
    body.append("")
    for d in shot.get("dialogue") or []:
        speaker = _names([d["character"]], bible)[0].upper()
        body += _wrap(f'{speaker}: "{d["line"]}"', width_chars)
    if shot.get("dialogue"):
        body.append("")
    body += _wrap("Action: " + shot.get("action", ""), width_chars)
    if shot.get("sfx"):
        body += _wrap("SFX: " + ", ".join(shot["sfx"]), width_chars)
    if shot.get("on_screen_text"):
        body += _wrap("On screen: " + " / ".join(shot["on_screen_text"]), width_chars)
    if len(body) > max_lines:
        body = body[:max_lines - 1] + [body[max_lines - 1][: max(0, width_chars - 3)] + "..."]
    return header, body


def _layout(fmt: VideoFormat) -> dict[str, int]:
    head = max(10, round(fmt.height * 0.030))
    body = max(8, round(fmt.height * 0.023))
    foot = max(7, round(fmt.height * 0.018))
    width_chars = max(16, int(fmt.width * 0.86 / (body * 0.53)))
    max_lines = max(4, int(fmt.height * 0.76 / (body * 1.55)))  # body area: 13% to 89% of the height
    return {"head": head, "body": body, "foot": foot, "width_chars": width_chars, "max_lines": max_lines}


def render_shot_card(ep: dict[str, Any], scene: dict[str, Any], shot: dict[str, Any], bible: dict[str, Any] | None,
                     out: Path, fmt: VideoFormat = FINAL_FORMAT, font: str | None = None,
                     color: str | None = None) -> Path:
    """Render one shot as a card video (H.264 + silent AAC) exactly as long as the shot."""
    lay = _layout(fmt)
    font = font or find_font()
    color = color or PALETTE[(scene["scene_no"] - 1) % len(PALETTE)]
    duration = round(shot["end"] - shot["start"], 3)
    header, body = card_lines(ep, scene, shot, bible, lay["width_chars"], lay["max_lines"])
    out.parent.mkdir(parents=True, exist_ok=True)
    head_f = out.with_suffix(".head.txt")
    body_f = out.with_suffix(".body.txt")
    foot_f = out.with_suffix(".foot.txt")
    # newline="\n": on Windows the default "\r\n" makes drawtext render every line break twice.
    head_f.write_text(header, encoding="utf-8", newline="\n")
    body_f.write_text("\n".join(body), encoding="utf-8", newline="\n")
    foot_f.write_text(FOOTER, encoding="utf-8", newline="\n")
    ff = filter_path(font)
    common = f"fontfile={ff}:expansion=none:fontcolor=0x2B2B2B"
    vf = ",".join([
        f"drawbox=x=0:y=0:w=iw:h={round(fmt.height * 0.085)}:color=white@0.55:t=fill",
        f"drawtext={common}:textfile={filter_path(head_f)}:fontsize={lay['head']}:x=(w-text_w)/2:y={round(fmt.height * 0.028)}",
        f"drawtext={common}:textfile={filter_path(body_f)}:fontsize={lay['body']}:line_spacing={round(lay['body'] * 0.35)}"
        f":x={round(fmt.width * 0.07)}:y={round(fmt.height * 0.13)}",
        f"drawbox=x=0:y=ih-{round(fmt.height * 0.07)}:w=iw:h={round(fmt.height * 0.07)}:color=white@0.55:t=fill",
        f"drawtext={common}:textfile={filter_path(foot_f)}:fontsize={lay['foot']}:x=(w-text_w)/2:y=h-{round(fmt.height * 0.047)}",
    ])
    run_ffmpeg([
        "-f", "lavfi", "-i", f"color=c={color}:s={fmt.size}:r={fmt.fps}:d={duration}",
        "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
        "-vf", vf, "-map", "0:v", "-map", "1:a", "-t", f"{duration}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p", "-r", str(fmt.fps),
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
        str(out),
    ])
    for f in (head_f, body_f, foot_f):
        f.unlink(missing_ok=True)
    return out


def build_animatic(ep: dict[str, Any], bible: dict[str, Any] | None, out: Path, fmt: VideoFormat = FINAL_FORMAT,
                   keep_work: bool = False, with_captions: bool = True) -> dict[str, Any]:
    """Render every shot card, join them, and attach the script captions. Returns a summary dict."""
    font = find_font()
    out = Path(out)
    work = out.parent / f"_work-{out.stem}"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)
    segments = []
    for scene, shot in iter_shots(ep):
        segments.append(render_shot_card(ep, scene, shot, bible, work / f"{shot['shot_id']}.mp4", fmt, font))
    lst = concat_list(segments, work / "segments.txt")
    args = ["-f", "concat", "-safe", "0", "-i", str(lst)]
    caps = build_captions(ep)
    srt_path = None
    if with_captions and caps:
        srt_path = out.with_suffix(".srt")
        srt_path.write_text(to_srt(caps), encoding="utf-8")
        args += ["-i", str(srt_path), "-map", "0:v", "-map", "0:a", "-map", "1:s",
                 "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
    else:
        args += ["-map", "0", "-c", "copy"]
    args += ["-movflags", "+faststart", "-metadata", f"title={ep['title']} (animatic preview)", str(out)]
    run_ffmpeg(args)
    if not keep_work:
        shutil.rmtree(work, ignore_errors=True)
    expected = max(sh["end"] for _, sh in iter_shots(ep))
    return {"episode_id": ep["episode_id"], "output": str(out), "captions": str(srt_path) if srt_path else None,
            "shots": len(segments), "expected_seconds": expected, "format": fmt.size, "fps": fmt.fps}
