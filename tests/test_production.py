import json
import math
import shutil
import sys
import textwrap
from pathlib import Path

import pytest

from poppyville.production import BLOCKED, READY, TECH, produce
from poppyville.production.audio import music_bed, sfx_track, tempo_from
from poppyville.production.compose import build_project
from poppyville.production.qc import finalize, media_qc
from poppyville.production.voices import synthesize_dialogue
from poppyville.tracker import EpisodeStore, TrackerError

ROOT = Path(__file__).resolve().parents[1]
FF = shutil.which("ffmpeg") and shutil.which("ffprobe")
needs_ff = pytest.mark.skipif(not FF, reason="ffmpeg not installed")
VOICE_MAP = json.loads((ROOT / "config/voices.json").read_text())


def fake_synth(text, cfg):
    n = int(24000 * 0.25 * len(text.split()))
    return [0.3 * math.sin(2 * math.pi * 220 * i / 24000) for i in range(n)], 24000


def slow_synth(text, cfg):
    return [0.1] * (24000 * 9), 24000  # 9 s: longer than any caption window


@pytest.fixture()
def fake_renderer(tmp_path):
    """Stand-in for HyperFrames: writes a 1080x1920 24 fps clip of the composition's length, with a quiet tone."""
    script = tmp_path / "fake_render.py"
    script.write_text(textwrap.dedent("""
        import json, subprocess, sys
        args = sys.argv[1:]
        out = args[args.index("-o") + 1]
        meta = json.load(open(args[-1] + "/pv-build.json"))
        d = meta["duration"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=#FFF4E0:s=1080x1920:r=24:d={d}",
                        "-f", "lavfi", "-i", f"sine=frequency=330:sample_rate=48000:duration={d}",
                        "-af", "volume=0.05", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-shortest", out], check=True)
    """))
    return [sys.executable, str(script)]


def tmp_root(tmp_path, with_art=False):
    root = tmp_path / "repo"
    for d in ("bible", "stories", "config", "episodes"):
        shutil.copytree(ROOT / d, root / d, ignore=shutil.ignore_patterns("*.md", "*.srt", "storyboards"))
    if with_art:
        for cid in ("lead", "rival", "expert", "sidekick", "crowd"):
            p = root / "assets/characters" / cid / "puppet.svg"
            p.parent.mkdir(parents=True)
            p.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 20"><rect width="10" height="20"/></svg>')
    return root


# ---- audio ---------------------------------------------------------------------------------------------------------
def test_music_is_deterministic_and_original(ep3, tmp_path):
    a = music_bed(ep3, tmp_path / "a.wav")
    b = music_bed(ep3, tmp_path / "b.wav")
    assert a["sha256"] == b["sha256"] and a["bpm"] == 96 and "procedural" in a["source"]


def test_tempo_parsing_is_clamped():
    assert tempo_from({"overall": "about 98 BPM"}) == 98
    assert tempo_from({"overall": "300 BPM madness"}) == 140
    assert tempo_from({}) == 100


def test_real_world_sounds_are_not_faked(ep1, tmp_path):
    sfx = sfx_track(ep1, tmp_path / "sfx.wav")
    foley = {x["sfx"] for x in sfx["needs_foley"]}
    assert {"crowd murmur", "footsteps", "rain patter", "train arrival", "printing press"} <= foley
    assert all(not any(w in p["sfx"].lower() for w in ("crowd", "rain", "train")) for p in sfx["placed"])


# ---- voices --------------------------------------------------------------------------------------------------------
def test_one_voice_file_per_line_at_caption_time(ep3, tmp_path):
    m = synthesize_dialogue(ep3, VOICE_MAP, tmp_path, synth=fake_synth)
    n_lines = sum(len(sh["dialogue"]) for sc in ep3["scenes"] for sh in sc["shots"])
    assert len(m["lines"]) == n_lines and not m["problems"]
    assert all(Path(x["file"]).is_file() for x in m["lines"])
    assert m["lines"][0]["at"] < m["lines"][-1]["at"]


def test_never_speak_and_unknown_roles_are_reported(ep3, tmp_path):
    vm = {**VOICE_MAP, "never_speak": ["crowd"]}
    m = synthesize_dialogue(ep3, vm, tmp_path, synth=fake_synth)
    assert any("crowd must never speak" in p for p in m["problems"])
    ep3["scenes"][0]["shots"][0]["dialogue"] = [{"character": "ghost", "line": "Hello"}]
    m = synthesize_dialogue(ep3, VOICE_MAP, tmp_path / "b", synth=fake_synth)
    assert any("no voice assigned to 'ghost'" in p for p in m["problems"])


def test_a_story_can_override_a_role_voice(ep3, tmp_path):
    ep3["story_cast"]["lead"]["voice"] = "af_bella"
    m = synthesize_dialogue(ep3, VOICE_MAP, tmp_path, synth=fake_synth)
    assert {x["voice"] for x in m["lines"] if x["character"] == "lead"} == {"af_bella"}
    assert {x["voice"] for x in m["lines"] if x["character"] == "narrator"} == {VOICE_MAP["characters"]["narrator"]["voice"]}


def test_overlong_lines_are_reported(ep3, tmp_path):
    m = synthesize_dialogue(ep3, VOICE_MAP, tmp_path, synth=slow_synth)
    assert any("past its caption window" in p for p in m["problems"])


# ---- composition ---------------------------------------------------------------------------------------------------
def test_placeholder_composition_is_marked_tech_test(ep3, bible, locations, tmp_path):
    meta = build_project(ep3, bible, locations, tmp_root(tmp_path), tmp_path / "hf")
    assert meta["status"] == "tech_test_placeholder_art" and meta["scenes"] == sum(len(sc["shots"]) for sc in ep3["scenes"])
    scene = (tmp_path / "hf/compositions/s2A.html").read_text()
    assert "PLACEHOLDER" in scene and "TECH TEST" in scene and "Math.random" not in scene
    index = (tmp_path / "hf/index.html").read_text()
    assert 'data-duration="60.000"' in index and "gsap" in index
    assert bible["characters"]["lead"]["colour"] in scene


def test_approved_art_is_used_when_present(ep3, bible, locations, tmp_path):
    meta = build_project(ep3, bible, locations, tmp_root(tmp_path, with_art=True), tmp_path / "hf")
    assert meta["approved_character_art"] is True
    assert "PLACEHOLDER" not in (tmp_path / "hf/compositions/s2A.html").read_text()


# ---- QC and runner -------------------------------------------------------------------------------------------------
@needs_ff
def test_qc_catches_quiet_audio_and_finalize_fixes_it(ep3, tmp_path, fake_renderer):
    import subprocess
    raw = tmp_path / "raw.mp4"
    (tmp_path / "proj").mkdir()
    (tmp_path / "proj/pv-build.json").write_text(json.dumps({"duration": 60.0}))
    subprocess.run([*fake_renderer, "render", "-o", str(raw), str(tmp_path / "proj")], check=True)
    assert not media_qc(raw, ep3)["passed"]  # far too quiet
    final = finalize(raw, tmp_path / "final.mp4", 60.0)
    rep = media_qc(final, ep3)
    assert rep["passed"], rep["checks"]


def test_qc_on_missing_file(ep3, tmp_path):
    assert media_qc(tmp_path / "nope.mp4", ep3)["passed"] is False


def test_real_run_without_voices_is_blocked(tmp_path, fake_renderer):
    root = tmp_root(tmp_path, with_art=True)
    res = produce(root / "episodes/episode-101-tube-map-too-radical.json", root, renderer=fake_renderer)
    assert res["status"] == BLOCKED and "voices" in res["reason"]
    assert res["uploaded"] is False and res["approved"] is False


def test_real_run_without_approved_art_is_blocked(tmp_path, fake_renderer):
    root = tmp_root(tmp_path)
    res = produce(root / "episodes/episode-101-tube-map-too-radical.json", root, synth=fake_synth, renderer=fake_renderer)
    assert res["status"] == BLOCKED and "character art" in res["reason"]


def test_invalid_script_is_blocked_before_any_media(tmp_path, fake_renderer):
    root = tmp_root(tmp_path, with_art=True)
    p = root / "episodes/episode-101-tube-map-too-radical.json"
    ep = json.loads(p.read_text())
    ep["aspect_ratio"] = "16:9"
    p.write_text(json.dumps(ep))
    res = produce(p, root, synth=fake_synth, renderer=fake_renderer)
    assert res["status"] == BLOCKED and res["stages"][-1]["stage"] == "script"


@needs_ff
def test_tech_test_runs_end_to_end_but_is_never_an_episode(tmp_path, fake_renderer):
    root = tmp_root(tmp_path)
    res = produce(root / "episodes/episode-101-tube-map-too-radical.json", root, tech_test=True, renderer=fake_renderer)
    assert res["status"] == TECH and Path(res["final_mp4"]).is_file() and "techtest" in res["final_mp4"]
    store = EpisodeStore(tmp_path / "h.json", tmp_path / "l.json")
    store.register_episode(json.loads((root / "episodes/episode-101-tube-map-too-radical.json").read_text()), "x.json")
    with pytest.raises(TrackerError, match="tech test"):
        store.attach_video("PV-101", res["final_mp4"])


@needs_ff
def test_full_run_with_art_and_voices_is_ready_for_review_only(tmp_path, fake_renderer):
    root = tmp_root(tmp_path, with_art=True)
    res = produce(root / "episodes/episode-101-tube-map-too-radical.json", root, synth=fake_synth, renderer=fake_renderer)
    assert res["status"] == READY, res
    assert res["uploaded"] is False and res["approved"] is False
    report = json.loads((Path(res["work_dir"]) / "run-report.json").read_text())
    assert report["status"] == READY and (Path(res["work_dir"]) / "qc-report.json").is_file()


def test_failed_render_is_blocked(tmp_path):
    root = tmp_root(tmp_path, with_art=True)
    res = produce(root / "episodes/episode-101-tube-map-too-radical.json", root, synth=fake_synth,
                  renderer=[sys.executable, "-c", "import sys; sys.exit(3)"])
    assert res["status"] == BLOCKED and res["reason"] == "render failed"


# ---- captions never drop words -------------------------------------------------------------------------------------
def test_long_narration_becomes_several_caption_cards_without_losing_words(ep3):
    from poppyville.editing import build_captions
    caps = build_captions(ep3)
    spoken = [l["line"] for sc in ep3["scenes"] for sh in sc["shots"] for l in sh["dialogue"]]
    rebuilt = {}
    for c in caps:
        rebuilt.setdefault(c["line_no"], []).append(" ".join(c["text"].split()))
        assert c["end"] > c["start"] and c["text"].count("\n") <= 1
    assert [" ".join(v) for _, v in sorted(rebuilt.items())] == spoken
    assert any(c["part"] > 0 for c in caps)  # the sample has lines long enough to need a second card
    starts = [c["start"] for c in caps]
    assert starts == sorted(starts)


def test_voice_speaks_each_full_line_once(ep3, tmp_path):
    m = synthesize_dialogue(ep3, VOICE_MAP, tmp_path, synth=fake_synth)
    spoken = [l["line"] for sc in ep3["scenes"] for sh in sc["shots"] for l in sh["dialogue"]]
    assert [x["line"] for x in m["lines"]] == spoken
