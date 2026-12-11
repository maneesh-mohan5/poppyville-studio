"""Shorts builder: timing, captions, lip-sync curve and audio mix, using a stand-in voice (no Kokoro needed)."""
import json
import shutil

import numpy as np
import pytest

from conftest import ROOT

pytest.importorskip("soundfile")
from poppyville.general.shorts import RATE, build_short, music_bed, sfx  # noqa: E402

pytestmark = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg needed for loudness normalisation")


def fake_synth(text, voice, speed, lang):
    dur = 0.25 * len(text.split()) / speed
    t = np.arange(int(dur * RATE)) / RATE
    return (0.5 * np.sin(2 * np.pi * 220 * t)).astype(np.float32), RATE


SPEC = {"id": "T-1", "music": {"mood": "mystery"},
        "cast": {"N": {"voice": "af_heart"}, "B": {"voice": "am_puck", "speed": 1.2}},
        "scenes": [{"id": "a", "lines": [{"who": "N", "text": "One two three four."}], "sfx": [{"name": "pop", "at": 0.1}]},
                   {"id": "b", "lines": [{"who": "B", "text": "Hi!", "tone": "shout"}], "min": 2.0}]}


def test_build_short_timeline_and_mix(tmp_path):
    tl = build_short(SPEC, tmp_path, synth=fake_synth)
    assert (tmp_path / "mix.wav").exists() and (tmp_path / "timeline.json").exists()
    a, b = tl["scenes"]
    assert a["end"] == b["start"] and b["end"] - b["start"] >= 2.0
    words = a["lines"][0]["words"]
    assert [w["w"] for w in words] == ["One", "two", "three", "four."]
    assert words[0]["s"] < words[-1]["e"] <= a["lines"][0]["end"] + 1e-6
    assert len(tl["mouth"]) == tl["frames"] and max(tl["mouth"]) > 0.5
    assert json.loads((tmp_path / "timeline.json").read_text())["id"] == "T-1"


def test_every_sound_effect_and_mood_renders():
    rng = np.random.default_rng(0)
    for name in ["whoosh", "whoosh_down", "crack", "thud", "dig", "clink", "shimmer", "coins", "pop", "boing", "riser",
                 "hit", "alarm", "ding", "cash", "tick", "glitch", "swoosh_up"]:
        x = sfx(name, rng)
        assert len(x) > 0 and np.isfinite(x).all()
    for mood in ["mystery", "dreamy", "upbeat", "tense", "curious"]:
        m = music_bed(mood, 3.0)
        assert len(m) == 3 * RATE and np.abs(m).max() <= 1.0001


def test_unknown_sound_effect_is_an_error():
    with pytest.raises(ValueError):
        sfx("explosion_of_doom", np.random.default_rng(0))


def test_all_short_specs_reference_known_cast_and_effects():
    for p in sorted((ROOT / "shorts").glob("*/short.json")):
        spec = json.loads(p.read_text(encoding="utf-8"))
        for sc in spec["scenes"]:
            for ln in sc.get("lines", []):
                assert ln["who"] in spec["cast"], (p, ln)
            for fx in sc.get("sfx", []):
                sfx(fx["name"], np.random.default_rng(0))
        if not spec.get("fiction"):
            assert (ROOT / spec["research_file"]).exists(), p
