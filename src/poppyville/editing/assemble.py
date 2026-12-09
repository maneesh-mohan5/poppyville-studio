"""Final assembly: generated clips + voice lines + sound effects + music -> one finished 9:16 video.

WORKING (free; ffmpeg only). Driven by an assembly manifest (`init_assembly_manifest` writes one from the script
and storyboard) that says which media file belongs where on the timeline. Assembly:

- fits every clip to the target frame (scale + pad, never stretched), sets the frame rate, and trims or holds the
  last frame so each clip lasts exactly as long as its storyboard slot;
- places each voice line and sound effect at its start time, lowers the music under dialogue (sidechain ducking),
  and normalises loudness to about -14 LUFS with a -1.5 dBTP ceiling (YouTube's playback level);
- attaches the script captions as a soft subtitle track, writes an .srt beside the video, and saves a thumbnail.

Missing media is an error. With allow_placeholders=True, missing clips are replaced by placeholder cards and missing
audio is skipped; such a video is named *-draft.mp4 and recorded as a draft, and video QC fails it, so a draft can
never pass as a finished video. Generating the clips, voices and music is NOT done here (that needs paid services
and the owner's approval; see docs/animation-test-plan.md).
"""
from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from ..io_utils import load_json, save_json
from .placeholder_cards import iter_shots, render_shot_card
from .captions import build_captions, to_srt
from .ffmpeg_tools import FINAL_FORMAT, VideoFormat, concat_list, filter_path, find_font, run_ffmpeg

TARGET_LUFS = -14.0
TRUE_PEAK = -1.5
SIDECAR_SUFFIX = ".assembly.json"


class AssemblyError(Exception):
    pass


def media_dir(episode_id: str) -> str:
    return f"media/{episode_id}"


def init_assembly_manifest(ep: dict[str, Any], storyboard: dict[str, Any], script_rel: str) -> dict[str, Any]:
    """Build an assembly manifest: one entry per storyboard clip and per dialogue line, with expected file paths."""
    eid = ep["episode_id"]
    md = media_dir(eid)
    clips = [{"clip_id": c["clip_id"], "shot_ids": c["shot_ids"], "start": c["start"],
              "duration": round(c["end"] - c["start"], 3), "file": f"{md}/clips/{c['clip_id']}.mp4"}
             for c in storyboard["clips"]]
    voice = []
    caps = build_captions(ep)
    lines = [(sh["shot_id"], d) for _, sh in iter_shots(ep) for d in (sh.get("dialogue") or [])]
    counter: dict[str, int] = {}
    for (shot_id, d), cap in zip(lines, caps):
        counter[shot_id] = counter.get(shot_id, 0) + 1
        voice.append({"shot_id": shot_id, "character": d["character"], "line": d["line"], "start": cap["start"],
                      "volume": 1.0, "file": f"{md}/voice/{shot_id}-{counter[shot_id]}.wav"})
    stem = Path(script_rel).stem
    return {
        "episode_id": eid,
        "script": script_rel,
        "note": "Assembly manifest. Put each media file at the listed path (media/ is kept out of Git), adjust voice "
                "'start' times to the recorded takes if needed, then run: python -m poppyville assemble <this file>. "
                "Add sound effects to 'sfx' as {file, start, volume}. Set music.file to a licensed or original track.",
        "duration": round(max(sh["end"] for _, sh in iter_shots(ep)), 3),
        "clips": clips,
        "voice": voice,
        "sfx": [],
        "music": {"file": None, "volume": 0.35, "duck_under_voice": True},
        "thumbnail_time": None,
        "output": f"renders/{eid}/{stem}-final.mp4",
    }


def _default_thumbnail_time(ep: dict[str, Any]) -> float:
    """Middle of the shot with the most characters (ties: the longest), which usually reads best as a thumbnail."""
    best = max((sh for _, sh in iter_shots(ep)), key=lambda s: (len(s["characters"]), s["end"] - s["start"]))
    return round((best["start"] + best["end"]) / 2, 3)


def caption_style(fmt: VideoFormat) -> str:
    """libass style for burned-in captions: large rounded white text with a dark outline, placed in the lower
    third but above the area Shorts/Reels cover with their own buttons and descriptions."""
    # libass scales styles from a 384x288 script canvas; FontSize/MarginV are in those units.
    size = 15 if fmt.height >= fmt.width else 11
    return (f"FontName=Arial,FontSize={size},Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,"
            f"BackColour=&H64000000,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=70,MarginL=20,MarginR=20")


def build_filtergraph(clip_durations: list[float], audio_items: list[dict[str, Any]], total: float,
                      fmt: VideoFormat, music: dict[str, Any] | None, first_audio_input: int,
                      burn_srt: Path | None = None) -> tuple[str, str, str]:
    """Return (filter_complex, video_label, audio_label).

    Inputs are expected in this order: clips 0..N-1, then one input per audio item, then the music (if any).
    Each audio item has 'start' (s), 'volume' and 'kind' ('voice' or 'sfx').
    """
    W, H, F = fmt.width, fmt.height, fmt.fps
    parts: list[str] = []
    for i, d in enumerate(clip_durations):
        parts.append(
            f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=decrease,"
            f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1,fps={F},format=yuv420p,"
            f"tpad=stop_mode=clone:stop_duration={d},trim=duration={d},setpts=PTS-STARTPTS[v{i}]")
    joined = "".join(f"[v{i}]" for i in range(len(clip_durations))) + f"concat=n={len(clip_durations)}:v=1:a=0"
    if burn_srt is not None:
        joined += f",subtitles=filename={filter_path(burn_srt)}:force_style='{caption_style(fmt)}'"
    parts.append(joined + "[vout]")

    fmt_a = "aresample=48000,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo"
    parts.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={total}[base]")
    voice_labels, sfx_labels = [], []
    for k, item in enumerate(audio_items):
        ms = max(0, round(item["start"] * 1000))
        label = f"a{k}"
        parts.append(f"[{first_audio_input + k}:a]{fmt_a},volume={item.get('volume', 1.0)},adelay={ms}|{ms}[{label}]")
        (voice_labels if item.get("kind", "voice") == "voice" else sfx_labels).append(label)

    def mix(labels: list[str], out: str) -> None:
        ins = "[base_" + out + "]" + "".join(f"[{l}]" for l in labels)
        parts.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={total}[base_{out}]")
        parts.append(f"{ins}amix=inputs={len(labels) + 1}:normalize=0:duration=first[{out}]")

    buses: list[str] = []
    if voice_labels:
        mix(voice_labels, "voicebus")
    if sfx_labels:
        mix(sfx_labels, "sfxbus")
        buses.append("sfxbus")
    if music:
        m = first_audio_input + len(audio_items)
        parts.append(f"[{m}:a]{fmt_a},volume={music.get('volume', 0.35)},atrim=duration={total}[mus]")
        if voice_labels and music.get("duck_under_voice", True):
            parts.append("[voicebus]asplit=2[voicemix][voicekey]")
            parts.append("[mus][voicekey]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[musd]")
            buses += ["voicemix", "musd"]
        else:
            if voice_labels:
                buses.append("voicebus")
            buses.append("mus")
    elif voice_labels:
        buses.append("voicebus")

    if buses:
        ins = "[base]" + "".join(f"[{b}]" for b in buses)
        parts.append(f"{ins}amix=inputs={len(buses) + 1}:normalize=0:duration=first,"
                     f"loudnorm=I={TARGET_LUFS}:TP={TRUE_PEAK}:LRA=11,{fmt_a},atrim=duration={total}[aout]")
    else:
        parts.append("[base]anull[aout]")
    return ";".join(parts), "[vout]", "[aout]"


def _resolve(root: Path, p: str | None) -> Path | None:
    if not p:
        return None
    path = Path(p)
    return path if path.is_absolute() else root / path


def assemble(manifest: dict[str, Any], root: Path, ep: dict[str, Any], bible: dict[str, Any] | None,
             fmt: VideoFormat = FINAL_FORMAT, allow_placeholders: bool = False,
             keep_work: bool = False, output: Path | None = None, burn_captions: bool = False) -> dict[str, Any]:
    """Assemble the finished video described by the manifest. Returns a summary (also saved as a sidecar JSON)."""
    if manifest.get("episode_id") != ep["episode_id"]:
        raise AssemblyError(f"manifest is for {manifest.get('episode_id')}, script is {ep['episode_id']}")
    total = float(manifest.get("duration") or max(sh["end"] for _, sh in iter_shots(ep)))
    out = output or _resolve(root, manifest["output"])
    assert out is not None
    missing: list[str] = []
    placeholders: list[str] = []
    skipped_audio: list[str] = []

    clips = manifest["clips"]
    clip_files: list[Path | None] = []
    for c in clips:
        f = _resolve(root, c.get("file"))
        clip_files.append(f if f and f.is_file() else None)
        if clip_files[-1] is None:
            missing.append(c.get("file") or f"clip {c['clip_id']} (no file set)")

    audio_items: list[dict[str, Any]] = []
    for kind in ("voice", "sfx"):
        for item in manifest.get(kind, []):
            f = _resolve(root, item.get("file"))
            if f and f.is_file():
                audio_items.append({**item, "kind": kind, "path": f})
            else:
                missing.append(item.get("file") or f"{kind} at {item.get('start')}s (no file set)")
                skipped_audio.append(item.get("file") or "?")
    music = dict(manifest.get("music") or {})
    music_path = _resolve(root, music.get("file"))
    if music.get("file") and not (music_path and music_path.is_file()):
        missing.append(music["file"])
        skipped_audio.append(music["file"])
        music_path = None

    if missing and not allow_placeholders:
        raise AssemblyError("missing media (put the files in place, or use placeholders for a draft):\n  - "
                            + "\n  - ".join(missing))

    draft = bool(missing)
    if burn_captions:  # a separate file: the clean version keeps soft captions for YouTube
        out = out.with_name(out.stem + "-captioned.mp4")
    if draft:
        out = out.with_name(out.stem.replace("-final", "") + "-draft.mp4")
    out.parent.mkdir(parents=True, exist_ok=True)
    work = out.parent / f"_work-{out.stem}"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir(parents=True)

    shots_by_id = {sh["shot_id"]: (sc, sh) for sc, sh in iter_shots(ep)}
    font = find_font() if any(f is None for f in clip_files) else None
    for i, (c, f) in enumerate(zip(clips, clip_files)):
        if f is not None:
            continue
        segs = [render_shot_card(ep, *shots_by_id[sid], bible, work / f"{c['clip_id']}-{sid}.mp4", fmt, font)
                for sid in c["shot_ids"]]
        lst = concat_list(segs, work / f"{c['clip_id']}.txt")
        ph = work / f"{c['clip_id']}-placeholder.mp4"
        run_ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(ph)])
        clip_files[i] = ph
        placeholders.append(c["clip_id"])

    caps = build_captions(ep)
    srt = out.with_suffix(".srt")
    srt.write_text(to_srt(caps), encoding="utf-8")

    durations = [float(c["duration"]) for c in clips]
    graph, vlab, alab = build_filtergraph(durations, audio_items, total, fmt,
                                          {**music} if music_path else None, first_audio_input=len(clips),
                                          burn_srt=srt if burn_captions else None)
    args: list[str] = []
    for f in clip_files:
        args += ["-i", str(f)]
    for item in audio_items:
        args += ["-i", str(item["path"])]
    if music_path:
        args += ["-stream_loop", "-1", "-i", str(music_path)]
    sub_index = len(clips) + len(audio_items) + (1 if music_path else 0)
    args += ["-i", str(srt)]
    (work / "filtergraph.txt").write_text(graph, encoding="utf-8", newline="\n")  # kept for debugging with --keep-work
    # Passed inline: the option for reading a graph from a file differs between ffmpeg 6 and 7+.
    args += ["-filter_complex", graph, "-map", vlab, "-map", alab, "-map", f"{sub_index}:s",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fmt.fps),
             "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
             "-c:s", "mov_text", "-metadata:s:s:0", "language=eng",
             "-t", f"{total}", "-movflags", "+faststart",
             "-metadata", f"title={ep['title']}" + (" (DRAFT)" if draft else ""), str(out)]
    run_ffmpeg(args)

    thumb_t = manifest.get("thumbnail_time")
    thumb_t = float(thumb_t) if thumb_t is not None else _default_thumbnail_time(ep)
    thumb = out.with_suffix(".jpg")
    run_ffmpeg(["-ss", f"{min(thumb_t, max(0.0, total - 0.1))}", "-i", str(out), "-frames:v", "1", "-q:v", "2", str(thumb)])

    if not keep_work:
        shutil.rmtree(work, ignore_errors=True)
    summary = {
        "episode_id": ep["episode_id"], "output": str(out), "captions": str(srt), "thumbnail": str(thumb),
        "thumbnail_time": thumb_t, "duration": total, "format": fmt.size, "fps": fmt.fps,
        "draft": draft, "burned_captions": burn_captions, "placeholder_clips": placeholders, "skipped_audio": skipped_audio,
        "voice_lines": sum(1 for a in audio_items if a["kind"] == "voice"),
        "sfx": sum(1 for a in audio_items if a["kind"] == "sfx"), "music": bool(music_path),
        "loudness_target_lufs": TARGET_LUFS if audio_items or music_path else None,
    }
    save_json(sidecar_path(out), summary)
    return summary


def sidecar_path(video: Path) -> Path:
    return Path(str(video) + SIDECAR_SUFFIX)


def load_sidecar(video: Path) -> dict[str, Any] | None:
    p = sidecar_path(video)
    return load_json(p) if p.is_file() else None


def burn_in_captions(video: Path, srt: Path, out: Path, fmt: VideoFormat = FINAL_FORMAT) -> Path:
    """Copy a finished video with its captions drawn into the picture (for Instagram Reels, which shows no
    soft subtitles). Audio is copied untouched, so loudness is unchanged."""
    out.parent.mkdir(parents=True, exist_ok=True)
    run_ffmpeg(["-i", str(video), "-vf", f"subtitles=filename={filter_path(srt)}:force_style='{caption_style(fmt)}'",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                "-c:a", "copy", "-movflags", "+faststart", str(out)])
    if not out.is_file() or out.stat().st_size == 0:
        raise AssemblyError(f"burning captions failed: {out} is empty")
    return out
