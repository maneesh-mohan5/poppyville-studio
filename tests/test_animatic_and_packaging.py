import shutil

import pytest

from poppyville.editing.animatic import probe_duration, render_animatic, shot_cards
from poppyville.packaging import check_title
from poppyville.tracker import EpisodeStore, TrackerError



# ---- animatic --------------------------------------------------------------------------------
def test_shot_cards_cover_every_shot_with_exact_timing(ep3, bible):
    cards = shot_cards(ep3, bible)
    assert len(cards) == sum(len(sc["shots"]) for sc in ep3["scenes"]) and cards[0]["start"] == 0
    assert sum(c["duration"] for c in cards) == pytest.approx(ep3["duration_seconds"])
    assert all(c["header"].startswith(c["shot_id"]) for c in cards)


def test_production_notes_are_stripped_from_on_screen_text(ep3, bible):
    ep3["scenes"][0]["shots"][0]["on_screen_text"] = ["1 (pop in)", "2 (pop in)", "3"]
    first = shot_cards(ep3, bible)[0]
    assert "(" not in first["on_screen"] and first["on_screen"].split() == ["1", "2", "3"]


def test_card_colour_follows_the_speaker(ep1, bible):
    card = next(c for c in shot_cards(ep1, bible) if c["dialogue"].startswith('Rival: "'))
    assert card["lead_colour"] == bible["characters"]["rival"]["colour"]


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_render_animatic_produces_a_playable_file_of_the_right_length(ep3, bible, tmp_path):
    out = render_animatic(ep3, bible, tmp_path / "pv003-animatic.mp4")
    assert out.stat().st_size > 10_000
    assert probe_duration(out) == pytest.approx(ep3["duration_seconds"], abs=0.3)


def test_tracker_refuses_an_animatic_as_the_episode_video(tmp_path, ep1):
    store = EpisodeStore(tmp_path / "h.json", tmp_path / "l.json")
    store.register_episode(ep1, "x.json")
    fake = tmp_path / "animatics" / "pv001.mp4"
    fake.parent.mkdir()
    fake.write_bytes(b"data")
    with pytest.raises(TrackerError, match="animatic"):
        store.attach_video("PV-001", fake)
    named = tmp_path / "pv001-animatic.mp4"
    named.write_bytes(b"data")
    with pytest.raises(TrackerError, match="animatic"):
        store.attach_video("PV-001", named)


# ---- title check -----------------------------------------------------------------------------
def test_honest_curious_title_passes():
    rep = check_title("The Tube map that was rejected as too radical", "Handed back")
    assert rep.ok and not rep.warnings


@pytest.mark.parametrize("title,code", [
    ("You won't believe this bridge", "E_CLICKBAIT"),
    ("Only 1% can solve this quiz", "E_CLICKBAIT"),
    ("Subscribe for more facts", "E_CLICKBAIT"),
    ("Doctors hate this trick", "E_CLICKBAIT"),
    ("THE BRIDGE THAT FELL", "E_SHOUTING"),
    ("Can you find it??", "E_PUNCTUATION"),
    ("Space facts 🚀🌍", "E_EMOJI"),
    ("x" * 71, "E_TITLE_LONG"),
    ("", "E_TITLE_EMPTY"),
])
def test_bait_and_hype_are_errors(title, code):
    assert code in check_title(title).codes()


def test_one_capitalised_word_is_allowed():
    assert "E_SHOUTING" not in check_title("The map they said was TOO strange").codes()


def test_bait_words_match_whole_words_only():
    assert "E_CLICKBAIT" not in check_title("Why Omgang Bridge stands").codes()


def test_thumbnail_rules():
    assert "E_THUMB_WORDS" in check_title("Why the tower stopped leaning", "one two three four five").codes()
    assert "W_THUMB_REPEATS" in check_title("Why the tower stopped leaning", "Tower leaning").codes()


def test_mobile_length_warning():
    assert "W_TITLE_MOBILE" in check_title("A rather long title about a bridge and the engineer behind it").codes()


@pytest.mark.parametrize("title", ["Episode 4: The Bridge", "Tube Map Part 2", "Season 1 Facts", "Space facts #3"])
def test_standalone_videos_reject_episode_labels(title):
    assert "E_EPISODE_LANGUAGE" in check_title(title).codes()


def test_long_on_screen_text_is_wrapped_to_fit(ep3, bible):
    ep3["scenes"][-1]["shots"][-1]["on_screen_text"] = ["Poppyville", "Every Tube Map Has His Name!"]
    last = shot_cards(ep3, bible)[-1]
    assert "Every Tube Map" in last["on_screen"]
    assert all(len(line) <= 16 for line in last["on_screen"].splitlines())
