"""Tests for the free video tools: animatic, assembly and technical video QC.

Pure-logic tests always run. Tests that render real video need ffmpeg and are skipped without it; they use a
small frame size so the whole file runs in a few seconds.
"""
import json

import pytest

from poppyville.cli import main
from poppyville.editing import ffmpeg_tools
from poppyville.editing.animatic import build_animatic, card_lines, iter_shots
from poppyville.editing.assemble import (AssemblyError, assemble, build_filtergraph, init_assembly_manifest,
                                         load_sidecar)
from poppyville.editing.captions import build_captions
from poppyville.editing.ffmpeg_tools import VideoFormat, filter_path, parse_rate, probe, run_ffmpeg
from poppyville.quality_control.video_qc import (QCThresholds, check_video, evaluate, parse_blackdetect,
                                                 parse_ebur128)
from poppyville.storyboard import build_storyboard

needs_ffmpeg = pytest.mark.skipif(not ffmpeg_tools.available(), reason="ffmpeg/ffprobe not installed")
SMALL = VideoFormat(180, 320, 12)


# ---------- pure logic ----------

def test_filter_path_escapes_drive_colon_and_quotes(tmp_path):
    p = tmp_path / "it's here.txt"
    q = filter_path(p)
    assert q.startswith("'") and q.endswith("'")
    assert "\\" not in q.replace("\\:", "").replace("\\''", "")  # only escape backslashes, forward slashes otherwise
    assert r"'\''" in q
    if ":" in str(p.resolve()):
        assert r"\:" in q


def test_parse_rate():
    assert parse_rate("24/1") == 24.0
    assert parse_rate("30000/1001") == pytest.approx(29.97, abs=0.01)
    assert parse_rate("0/0") == 0.0
    assert parse_rate(None) == 0.0


def test_card_lines_wrap_and_trim(ep3, bible):
    sc, sh = next((sc, sh) for sc, sh in iter_shots(ep3) if sh["dialogue"])
    header, body = card_lines(ep3, sc, sh, bible, width_chars=30, max_lines=6)
    assert sh["shot_id"] in header and ep3["episode_id"] in header
    assert len(body) == 6 and body[-1].endswith("...")
    assert all(len(line) <= 30 for line in body)
    _, full = card_lines(ep3, sc, sh, bible, width_chars=40, max_lines=200)
    speaker = bible["characters"][sh["dialogue"][0]["character"]]["name"].upper()
    assert any(line.startswith(f"{speaker}:") for line in full)


def test_init_assembly_manifest_matches_storyboard_and_captions(ep3, bible, locations):
    sb = build_storyboard(ep3, bible, locations)
    m = init_assembly_manifest(ep3, sb, "episodes/episode-003-five-apples.json")
    assert [c["clip_id"] for c in m["clips"]] == [c["clip_id"] for c in sb["clips"]]
    assert sum(c["duration"] for c in m["clips"]) == pytest.approx(m["duration"])
    lines = [d for _, sh in iter_shots(ep3) for d in sh["dialogue"]]
    assert len(m["voice"]) == len(lines)
    assert [v["start"] for v in m["voice"]] == [c["start"] for c in build_captions(ep3)]
    assert all(c["file"].startswith("media/PV-003/clips/") for c in m["clips"])
    assert len({v["file"] for v in m["voice"]}) == len(m["voice"])  # unique file per line
    assert m["music"]["file"] is None and m["output"].startswith("renders/PV-003/")


def test_filtergraph_with_voice_sfx_and_ducked_music():
    items = [{"start": 1.0, "kind": "voice"}, {"start": 2.5, "kind": "voice", "volume": 0.8},
             {"start": 0.5, "kind": "sfx"}]
    graph, v, a = build_filtergraph([3.0, 5.0], items, 8.0, SMALL, {"volume": 0.3, "duck_under_voice": True}, 2)
    assert (v, a) == ("[vout]", "[aout]")
    assert "concat=n=2:v=1:a=0[vout]" in graph
    assert "scale=180:320:force_original_aspect_ratio=decrease" in graph and "fps=12" in graph
    assert "trim=duration=3.0" in graph and "tpad=stop_mode=clone" in graph
    assert "adelay=1000|1000" in graph and "adelay=2500|2500" in graph and "adelay=500|500" in graph
    assert "[5:a]" in graph  # music is the input after 2 clips + 3 audio items
    assert "sidechaincompress" in graph and "loudnorm=I=-14.0:TP=-1.5" in graph


def test_filtergraph_without_audio_is_silent_and_skips_loudnorm():
    graph, _, _ = build_filtergraph([2.0], [], 2.0, SMALL, None, 1)
    assert "[base]anull[aout]" in graph and "loudnorm" not in graph


EBUR = """[Parsed_ebur128_1 @ 0x1] t: 1.0 M: -20.0 S: -20.0 I: -20.3 LUFS LRA: 0.0 LU
[Parsed_ebur128_1 @ 0x1] Summary:

  Integrated loudness:
    I:         -14.2 LUFS
    Threshold: -24.4 LUFS

  Loudness range:
    LRA:         3.1 LU

  True peak:
    Peak:       -1.8 dBFS
"""


def test_parse_ebur128_uses_the_summary():
    assert parse_ebur128(EBUR) == {"integrated_lufs": -14.2, "true_peak_dbfs": -1.8, "loudness_range_lu": 3.1}
    assert parse_ebur128("    I:         -70.0 LUFS\n  True peak:\n    Peak:       -inf dBFS")["true_peak_dbfs"] == float("-inf")


def test_parse_blackdetect():
    text = "[blackdetect @ 0x1] black_start:0 black_end:1.5 black_duration:1.5\n" \
           "[blackdetect @ 0x1] black_start:40.25 black_end:41 black_duration:0.75\n"
    assert parse_blackdetect(text) == [{"start": 0.0, "end": 1.5, "duration": 1.5},
                                       {"start": 40.25, "end": 41.0, "duration": 0.75}]


def good_measurements(**over):
    m = {"has_video": True, "has_audio": True, "has_captions": True, "width": 1080, "height": 1920, "fps": 24.0,
         "duration": 44.02, "integrated_lufs": -14.3, "true_peak_dbfs": -1.9, "black_seconds": 0.0,
         "black_intervals": []}
    m.update(over)
    return m


def test_evaluate_passes_a_good_video():
    r = evaluate("x.mp4", good_measurements(), 44.0, QCThresholds())
    assert r.passed and not r.warnings


@pytest.mark.parametrize("over, fragment", [
    ({"width": 1920, "height": 1080}, "resolution"),
    ({"fps": 30.0}, "frame rate"),
    ({"duration": 41.0}, "duration"),
    ({"has_audio": False}, "no audio"),
    ({"integrated_lufs": -70.0}, "silent"),
    ({"integrated_lufs": -20.0}, "outside"),
    ({"true_peak_dbfs": 0.2}, "true peak"),
    ({"black_seconds": 6.0, "black_intervals": [{"start": 0, "end": 6, "duration": 6}]}, "black"),
])
def test_evaluate_catches_each_problem(over, fragment):
    r = evaluate("x.mp4", good_measurements(**over), 44.0, QCThresholds())
    assert not r.passed and any(fragment in e for e in r.errors), r.errors


def test_evaluate_fails_drafts_and_non_mp4():
    r = evaluate("x.mp4", good_measurements(), 44.0, QCThresholds(),
                 sidecar={"draft": True, "placeholder_clips": ["C01"], "skipped_audio": ["a.wav"]})
    assert not r.passed and "placeholders" in r.errors[0]
    assert not evaluate("x.mov", good_measurements(), 44.0, QCThresholds()).passed


def test_evaluate_animatic_skips_audio_checks_but_still_warns():
    r = evaluate("a.mp4", good_measurements(integrated_lufs=-70.0), 44.0, QCThresholds(), animatic=True)
    assert r.passed and any("never publishable" in w for w in r.warnings)


def test_check_video_reports_missing_file(tmp_path):
    r = check_video(tmp_path / "missing.mp4", 44.0)
    assert not r.passed and "does not exist" in r.errors[0]


def test_cli_init_assembly_writes_once(tmp_repo, capsys):
    script = str(tmp_repo / "episodes/episode-003-five-apples.json")
    out = tmp_repo / "episodes/assembly/episode-003-five-apples-assembly.json"
    out.unlink(missing_ok=True)  # the repo copy may already hold a committed manifest
    assert main(["init-assembly", script]) == 0
    m = json.loads(out.read_text(encoding="utf-8"))
    assert m["episode_id"] == "PV-003" and m["script"] == "episodes/episode-003-five-apples.json"
    assert main(["init-assembly", script]) == 1  # refuses to overwrite edits
    assert main(["init-assembly", script, "--force"]) == 0


def test_cli_prompt_pack_one_clip_per_shot_matches_manifest(tmp_repo, ep3):
    script = str(tmp_repo / "episodes/episode-003-five-apples.json")
    (tmp_repo / "episodes/assembly/episode-003-five-apples-assembly.json").unlink(missing_ok=True)
    assert main(["prompt-pack", script]) == 0
    pack = (tmp_repo / "episodes/prompt-packs/episode-003-five-apples-prompts.md").read_text(encoding="utf-8")
    man = json.loads((tmp_repo / "episodes/assembly/episode-003-five-apples-assembly.json").read_text(encoding="utf-8"))
    n_shots = sum(1 for _ in iter_shots(ep3))
    assert len(man["clips"]) == n_shots and all(len(c["shot_ids"]) == 1 for c in man["clips"])
    for c in man["clips"]:
        assert f"`{c['file'].rsplit('/', 1)[-1]}`" in pack
    assert pack.count("```") >= 2 * n_shots and "9:16" in pack and "Negative prompt" in pack
    assert (tmp_repo / "media/PV-003/clips").is_dir()
    # a manifest with a different clip layout is never silently replaced
    assert main(["prompt-pack", script, "--max-clip", "8"]) == 1
    assert main(["prompt-pack", script, "--max-clip", "8", "--force"]) == 0


# ---------- real rendering (needs ffmpeg) ----------

def _media(tmp_path, ep3, bible, locations):
    sb = build_storyboard(ep3, bible, locations)
    m = init_assembly_manifest(ep3, sb, "episodes/episode-003-five-apples.json")
    for i, c in enumerate(m["clips"]):
        f = tmp_path / f"{c['clip_id']}.mp4"
        size = ["120x120", "160x90", "180x320"][i % 3]  # mismatched shapes are fitted, never stretched
        run_ffmpeg(["-f", "lavfi", "-i", f"testsrc2=s={size}:r=25:d={c['duration'] - (0.3 if i == 0 else 0)}",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", str(f)])
        c["file"] = str(f)
    tone = tmp_path / "tone.wav"
    run_ffmpeg(["-f", "lavfi", "-i", "sine=f=440:d=1", "-af", "volume=0.5", str(tone)])
    for v in m["voice"]:
        v["file"] = str(tone)
    m["music"]["file"] = str(tone)
    return m


@needs_ffmpeg
def test_animatic_renders_with_exact_timing_and_captions(tmp_path, ep3, bible):
    out = tmp_path / "animatic.mp4"
    res = build_animatic(ep3, bible, out, SMALL)
    assert res["shots"] == sum(1 for _ in iter_shots(ep3))
    info = probe(out)
    kinds = sorted(s["codec_type"] for s in info["streams"])
    assert kinds == ["audio", "subtitle", "video"]
    assert float(info["format"]["duration"]) == pytest.approx(44.0, abs=0.2)
    assert (out.with_suffix(".srt")).is_file()
    assert not list(tmp_path.glob("_work-*"))  # work files cleaned up
    rep = check_video(out, 44.0, animatic=True, thresholds=QCThresholds.for_format(SMALL))
    assert rep.passed, rep.format()


@needs_ffmpeg
def test_assemble_produces_a_video_that_passes_technical_qc(tmp_path, ep3, bible, locations):
    m = _media(tmp_path, ep3, bible, locations)
    res = assemble(m, tmp_path, ep3, bible, SMALL, output=tmp_path / "final.mp4")
    assert not res["draft"] and res["voice_lines"] == len(m["voice"]) and res["music"]
    for key in ("output", "captions", "thumbnail"):
        assert (tmp_path / res[key]).is_file()
    assert load_sidecar(tmp_path / "final.mp4")["draft"] is False
    rep = check_video(res["output"], 44.0, thresholds=QCThresholds.for_format(SMALL))
    assert rep.passed, rep.format()
    assert abs(rep.measurements["integrated_lufs"] + 14) <= 2


@needs_ffmpeg
def test_assemble_can_burn_captions_into_a_separate_file(tmp_path, ep3, bible, locations):
    m = _media(tmp_path, ep3, bible, locations)
    res = assemble(m, tmp_path, ep3, bible, SMALL, output=tmp_path / "final.mp4", burn_captions=True)
    assert res["output"].endswith("final-captioned.mp4") and res["burned_captions"]
    assert check_video(res["output"], 44.0, thresholds=QCThresholds.for_format(SMALL)).passed


def test_filtergraph_burns_captions_only_when_asked(tmp_path):
    srt = tmp_path / "c.srt"
    with_caps, _, _ = build_filtergraph([2.0], [], 2.0, SMALL, None, 1, burn_srt=srt)
    without, _, _ = build_filtergraph([2.0], [], 2.0, SMALL, None, 1)
    assert "subtitles=filename=" in with_caps and "force_style=" in with_caps
    assert "subtitles" not in without


@needs_ffmpeg
def test_assemble_refuses_missing_media_unless_drafting(tmp_path, ep3, bible, locations):
    m = _media(tmp_path, ep3, bible, locations)
    m["clips"][1]["file"] = str(tmp_path / "missing.mp4")
    m["voice"][0]["file"] = None
    with pytest.raises(AssemblyError) as exc:
        assemble(m, tmp_path, ep3, bible, SMALL, output=tmp_path / "x-final.mp4")
    assert "missing.mp4" in str(exc.value)
    res = assemble(m, tmp_path, ep3, bible, SMALL, allow_placeholders=True, output=tmp_path / "x-final.mp4")
    assert res["draft"] and res["output"].endswith("x-draft.mp4") and res["placeholder_clips"] == [m["clips"][1]["clip_id"]]
    rep = check_video(res["output"], 44.0, thresholds=QCThresholds.for_format(SMALL))
    assert not rep.passed and "placeholders" in rep.errors[0]
