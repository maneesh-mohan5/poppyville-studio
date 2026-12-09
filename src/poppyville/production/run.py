"""One production run: script -> voices -> music/SFX -> composition -> render -> final MP4 -> QC -> review folder.

Statuses (the daily task reports exactly one):
- READY_FOR_OWNER_REVIEW: a real, QC-passing MP4 made with approved character art and real voices exists.
- TECH_TEST_COMPLETE: the pipeline ran end to end, but with placeholder art and/or no voices. Never an episode.
- BLOCKED: a required stage could not run; the reasons say exactly why.

The runner never approves, registers, uploads, schedules or publishes anything, and never calls a paid service.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .. import config
from ..editing import build_captions, to_srt
from ..packaging import check_title
from ..quality_control import validate_episode
from ..script_writer import render_markdown
from ..story_generator import check_novelty
from .audio import music_bed, sfx_track
from .compose import build_project
from .qc import MediaError, finalize, media_qc
from .voices import VoiceUnavailable, load_voice_map, synthesize_dialogue

READY, TECH, BLOCKED = "READY_FOR_OWNER_REVIEW", "TECH_TEST_COMPLETE", "BLOCKED"
NO_TRACK = {"DO_NOT_TRACK": "1", "HYPERFRAMES_NO_TELEMETRY": "1", "HF_CLI_TELEMETRY_DISABLED": "1"}


def hyperframes_cmd() -> list[str] | None:
    """Local HyperFrames CLI: $POPPYVILLE_HYPERFRAMES_CLI, an installed skill, or npx."""
    env = os.environ.get("POPPYVILLE_HYPERFRAMES_CLI")
    if env:
        return env.split()
    for base in (Path.home() / ".agents/skills/hyperframes", Path.home() / ".claude/skills/hyperframes"):
        cli = base / "scripts" / "plugin-cli.mjs"
        if cli.is_file() and shutil.which("node"):
            return ["node", str(cli)]
    return ["npx", "hyperframes"] if shutil.which("npx") else None


def _run(cmd: list[str], cwd: Path, timeout: int) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env={**os.environ, **NO_TRACK})


def produce(script: Path, root: Path, tech_test: bool = False, synth=None, renderer: list[str] | None = None,
            render_timeout: int = 3600, burn_captions: bool = False) -> dict[str, Any]:
    ep = config.load_episode(script)
    bible, locs, rules = config.load_character_bible(root), config.load_locations(root), config.load_rules(root)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    kind = "techtest" if tech_test else "candidate"
    work = root / "assets" / "video" / ("tech-tests" if tech_test else "production") / f"{ep['episode_id']}-{stamp}"
    stages: list[dict[str, Any]] = []
    result: dict[str, Any] = {"episode_id": ep["episode_id"], "title": ep["title"], "mode": kind, "work_dir": str(work),
                              "stages": stages, "uploaded": False, "approved": False}

    def stage(name: str, ok: bool, detail: Any) -> bool:
        stages.append({"stage": name, "ok": ok, "detail": detail})
        return ok

    def blocked(reason: str) -> dict[str, Any]:
        result.update(status=BLOCKED, reason=reason)
        _write_report(work, result)
        return result

    rep = validate_episode(ep, bible, locs, rules)
    hist_file = root / "stories" / "episode-history.json"
    history = json.loads(hist_file.read_text(encoding="utf-8")).get("episodes", []) if hist_file.is_file() else []
    for i in check_novelty(ep, history, rules).issues:
        rep.add(i.severity, i.code, i.message, i.where)
    if not stage("script", rep.ok, rep.format()):
        return blocked("script fails validation")
    title = check_title(ep["title"], "", [c["name"] for c in bible["characters"].values()])
    if not stage("title", title.ok, title.format()):
        return blocked("title fails the kid-safe title check")

    work.mkdir(parents=True, exist_ok=True)
    srt = work / "captions.srt"
    srt.write_text(to_srt(build_captions(ep)), encoding="utf-8")
    (work / "script.md").write_text(render_markdown(ep, bible, locs, rules["category_labels"]), encoding="utf-8")

    voices: list[dict[str, Any]] = []
    try:
        vm = synthesize_dialogue(ep, load_voice_map(root), work / "voices", synth=synth)
        voices = vm["lines"]
        stage("voices", not vm["problems"], {"lines": len(voices), "problems": vm["problems"], "map": vm["voice_map_status"]})
        if vm["problems"] and not tech_test:
            return blocked("voice problems: " + "; ".join(vm["problems"]))
    except VoiceUnavailable as exc:
        stage("voices", False, str(exc))
        if not tech_test:
            return blocked(f"voices unavailable: {exc}")

    music = music_bed(ep, work / "audio" / "music.wav")
    sfx = sfx_track(ep, work / "audio" / "sfx.wav")
    stage("music_sfx", True, {"music_sha256": music["sha256"], "sfx_placed": len(sfx["placed"]), "needs_foley": sfx["needs_foley"]})

    meta = build_project(ep, bible, locs, root, work / "hyperframes",
                         audio={"music": music["file"], "sfx": sfx["file"], "voices": voices})
    art_ok = meta["approved_character_art"]
    stage("composition", True, meta)
    if not art_ok and not tech_test:
        return blocked("approved character art is missing (assets/characters/<id>/puppet.svg); owner must approve designs")

    cmd = renderer or hyperframes_cmd()
    if not cmd:
        stage("render", False, "HyperFrames CLI not found (install: npx skills add heygen-com/hyperframes; needs Node 22.19+)")
        return blocked("renderer unavailable")
    raw = work / "render.mp4"
    try:
        r = _run([*cmd, "render", "--fps", "24", "--quality", "looks" if not tech_test else "draft", "--quiet",
                  "-o", str(raw), str(work / "hyperframes")], work, render_timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        stage("render", False, str(exc))
        return blocked("render failed")
    if r.returncode != 0 or not raw.is_file() or raw.stat().st_size == 0:
        stage("render", False, (r.stderr or r.stdout)[-600:])
        return blocked("render failed")
    stage("render", True, str(raw))

    final = work / f"{ep['slug'] if 'slug' in ep else ep['episode_id']}-{kind}.mp4"
    try:
        finalize(raw, final, float(ep["duration_seconds"]))
        qc = media_qc(final, ep, srt=srt)
    except MediaError as exc:
        stage("assembly_qc", False, str(exc))
        return blocked("assembly or QC failed")
    (work / "qc-report.json").write_text(json.dumps(qc, indent=2), encoding="utf-8")
    stage("qc", qc["passed"], qc["checks"])
    raw.unlink(missing_ok=True)
    if not qc["passed"]:
        return blocked("media QC failed: " + ", ".join(c["check"] for c in qc["checks"] if not c["ok"]))

    if burn_captions:
        from ..editing.assemble import AssemblyError, burn_in_captions
        from ..editing.ffmpeg_tools import FFmpegError
        cap = final.with_name(final.stem + "-captioned.mp4")
        try:
            burn_in_captions(final, srt, cap)
            stage("burn_captions", True, str(cap))
            result["captioned_mp4"] = str(cap)
        except (AssemblyError, FFmpegError) as exc:
            stage("burn_captions", False, str(exc))
            return blocked("burning captions failed")

    real = art_ok and bool(voices) and not tech_test
    result.update(status=READY if real else TECH, final_mp4=str(final), qc_passed=True,
                  reason=None if real else "placeholder art and/or no voices: pipeline proof only, never an episode")
    _write_report(work, result)
    return result


def _write_report(work: Path, result: dict[str, Any]) -> None:
    work.mkdir(parents=True, exist_ok=True)
    (work / "run-report.json").write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
