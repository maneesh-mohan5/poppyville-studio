import json
import math
import shutil
import subprocess
import wave
from pathlib import Path

import pytest

from poppyville.production import BLOCKED, produce
from poppyville.production.audio import sfx_track
from poppyville.production.foley import FoleyError, add_sound, find, needed
from poppyville.production.spend_guard import SpendBlocked, check_elevenlabs, load_policy
from poppyville.production.voices import VoiceUnavailable, audition, elevenlabs_synth

ROOT = Path(__file__).resolve().parents[1]
FREE = {"tier": "free", "character_count": 0, "character_limit": 10000, "can_extend_character_limit": False}
needs_ff = pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")


def policy():
    return load_policy(ROOT)


# ---- spending guard -------------------------------------------------------------------------------------------------
def test_default_policy_is_zero_spend():
    p = policy()
    assert p["allow_paid_plans"] is False and p["heygen_cloud_render"] is False
    assert p["elevenlabs"]["commercial_licence_confirmed"] is False and p["elevenlabs"]["enabled_for"] == ["audition"]


def test_free_account_allowed_for_audition():
    res = check_elevenlabs(policy(), "audition", 200, lambda: FREE)
    assert res.allowed and res.credits_left == 10000


def test_publishing_with_free_plan_is_refused():
    res = check_elevenlabs(policy(), "publish", 200, lambda: FREE)
    assert not res.allowed and any("commercial licence" in r for r in res.reasons)


def test_paid_tier_is_never_drawn_on():
    res = check_elevenlabs(policy(), "audition", 200, lambda: {**FREE, "tier": "starter"})
    assert not res.allowed and any("not free" in r for r in res.reasons)


def test_low_credits_and_overage_are_refused():
    low = check_elevenlabs(policy(), "audition", 500, lambda: {**FREE, "character_count": 9200})
    assert not low.allowed and any("credits left" in r for r in low.reasons)
    over = check_elevenlabs(policy(), "audition", 10, lambda: {**FREE, "can_extend_character_limit": True,
                                                                "max_character_limit_extension": 5000})
    assert not over.allowed and any("overage" in r for r in over.reasons)


def test_unverifiable_account_is_refused():
    def boom():
        raise OSError("network down")
    res = check_elevenlabs(policy(), "audition", 10, boom)
    assert not res.allowed and any("could not verify" in r for r in res.reasons)


def test_missing_policy_file_is_most_restrictive(tmp_path):
    res = check_elevenlabs(load_policy(tmp_path), "audition", 10, lambda: FREE)
    assert not res.allowed


def test_elevenlabs_synth_checks_guard_before_every_call(tmp_path):
    (tmp_path / "config").mkdir()
    shutil.copy(ROOT / "config/paid-services.json", tmp_path / "config")
    calls = []
    synth = elevenlabs_synth(tmp_path, fetch=lambda: {**FREE, "tier": "creator"}, post=lambda u, b: calls.append(u) or b"")
    with pytest.raises(SpendBlocked):
        synth("Hello", {"voice": "x", "elevenlabs_voice_id": "abc"})
    assert calls == []  # nothing was sent to ElevenLabs
    log = json.loads((tmp_path / "records/spend-guard-log.json").read_text())
    assert log["events"][-1]["allowed"] is False


def test_elevenlabs_synth_returns_audio_when_allowed(tmp_path):
    (tmp_path / "config").mkdir()
    shutil.copy(ROOT / "config/paid-services.json", tmp_path / "config")
    pcm = b"\x00\x10" * 2400
    synth = elevenlabs_synth(tmp_path, fetch=lambda: FREE, post=lambda u, b: pcm)
    samples, rate = synth("Hello", {"voice": "x", "elevenlabs_voice_id": "abc"})
    assert rate == 24000 and len(samples) == 2400


def test_audition_refuses_unknown_roles_and_writes_files(tmp_path):
    root = tmp_path
    (root / "config").mkdir()
    shutil.copy(ROOT / "config/voices.json", root / "config")
    with pytest.raises(VoiceUnavailable):
        audition(root, "ghost", ["Boo"], tmp_path / "out", synth=lambda t, c: ([0.0], 24000))
    files = audition(root, "narrator", ["Hello there"], tmp_path / "out", engine="elevenlabs",
                     synth=lambda t, c: ([0.1 * math.sin(i / 10) for i in range(2400)], 24000))
    assert files[0].is_file() and "narrator-elevenlabs-01" in files[0].name


def test_production_refuses_elevenlabs_voices_for_real_videos(tmp_path):
    root = tmp_path / "repo"
    for d in ("bible", "stories", "config", "episodes"):
        shutil.copytree(ROOT / d, root / d, ignore=shutil.ignore_patterns("*.md", "*.srt", "storyboards"))
    vm = json.loads((root / "config/voices.json").read_text())
    vm["engine"] = "elevenlabs (audition)"
    (root / "config/voices.json").write_text(json.dumps(vm))
    res = produce(root / "episodes/episode-101-tube-map-too-radical.json", root)
    assert res["status"] == BLOCKED and "Kokoro" in res["reason"]


# ---- foley ---------------------------------------------------------------------------------------------------------
def _tone(path: Path, rate=44100, channels=2):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b"\x00\x20" * (channels * rate // 4))


def test_only_cc0_or_owner_recorded_sounds_are_accepted(tmp_path):
    src = tmp_path / "woof.wav"
    _tone(src)
    for bad in ("CC-BY", "unknown", "royalty-free"):
        with pytest.raises(FoleyError):
            add_sound(tmp_path, src, ["woof"], bad, "https://example.org")
    with pytest.raises(FoleyError):
        add_sound(tmp_path, src, ["woof"], "CC0", "no url")


@needs_ff
def test_foley_is_converted_recorded_and_used_in_the_sfx_track(tmp_path, ep2):
    src = tmp_path / "dog.wav"
    _tone(src)
    e = add_sound(tmp_path, src, ["crowd", "murmur"], "CC0", "https://freesound.org/s/1/", "someone")
    m = json.loads((tmp_path / "assets/audio/foley/manifest.json").read_text())
    assert m["sounds"][0]["licence"] == "CC0" and m["sounds"][0]["sha256"] == e["sha256"]
    assert find(tmp_path, "crowd murmur") is not None and find(tmp_path, "rain patter") is None
    sfx = sfx_track(ep2, tmp_path / "sfx.wav", root=tmp_path)
    used = [p for p in sfx["placed"] if p.get("foley")]
    assert used and used[0]["licence"] == "CC0"
    assert all("crowd" not in x["sfx"] for x in sfx["needs_foley"])


@needs_ff
def test_tampered_foley_file_is_not_used(tmp_path):
    src = tmp_path / "dog.wav"
    _tone(src)
    e = add_sound(tmp_path, src, ["woof"], "owner-recorded", "recorded by owner")
    (tmp_path / "assets/audio/foley" / e["file"]).write_bytes(b"changed")
    assert find(tmp_path, "woof") is None


def test_foley_check_lists_needed_sounds(ep1, tmp_path):
    res = needed(tmp_path, [ep1])
    assert "crowd murmur" in res["missing"] and not res["covered"]


def test_installers_exist_and_never_buy_anything():
    ps1 = (ROOT / "scripts/setup-windows.ps1").read_text()
    assert "eSpeak-NG.eSpeak-NG" in ps1 and "doctor.py" in ps1 and "kokoro" in ps1
    for f in ("scripts/setup-windows.ps1", "scripts/setup-mac.sh"):
        text = (ROOT / f).read_text().lower()
        assert "elevenlabs_api_key=" not in text and "subscription" not in text
