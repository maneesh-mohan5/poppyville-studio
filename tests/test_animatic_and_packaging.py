import shutil

import pytest

from poppyville.editing.animatic import probe_duration, render_animatic, shot_cards
from poppyville.packaging import STYLES, build_style_sheet, check_title
from poppyville.tracker import EpisodeStore, TrackerError

NAMES = ["Oliver", "Emma", "Sophie", "Leo", "Max", "Charlie", "Daisy"]


# ---- animatic --------------------------------------------------------------------------------
def test_shot_cards_cover_every_shot_with_exact_timing(ep3, bible):
    cards = shot_cards(ep3, bible)
    assert len(cards) == 14 and cards[0]["start"] == 0
    assert sum(c["duration"] for c in cards) == pytest.approx(ep3["duration_seconds"])
    assert all(c["header"].startswith(c["shot_id"]) for c in cards)


def test_production_notes_are_stripped_from_on_screen_text(ep3, bible):
    first = shot_cards(ep3, bible)[0]
    assert "(" not in first["on_screen"] and first["on_screen"].split() == ["1", "2", "3", "4", "5"]


def test_card_colour_follows_the_speaker(ep1, bible):
    card = next(c for c in shot_cards(ep1, bible) if 'Oliver: "' in c["dialogue"])
    assert card["lead_colour"] == "#1F7A7A"  # Oliver's teal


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
def test_good_kids_title_passes():
    rep = check_title("Sophie Counts Five Apples", "Where's number 5?", NAMES)
    assert rep.ok and not rep.warnings


@pytest.mark.parametrize("title,code", [
    ("You won't believe what Charlie did", "E_CLICKBAIT"),
    ("Charlie prank gone wrong", "E_CLICKBAIT"),
    ("Subscribe for more Charlie", "E_CLICKBAIT"),
    ("CHARLIE is HERE", "E_SHOUTING"),
    ("Where is Charlie??", "E_PUNCTUATION"),
    ("Charlie 🐶🐾", "E_EMOJI"),
    ("x" * 61, "E_TITLE_LONG"),
    ("", "E_TITLE_EMPTY"),
])
def test_clickbait_and_hype_are_errors(title, code):
    assert code in check_title(title, "", NAMES).codes()


def test_clickbait_words_match_whole_words_only():
    assert "E_CLICKBAIT" not in check_title("Sophie's Freedom Kite", "", NAMES).codes()  # 'free' inside 'freedom'


def test_thumbnail_rules():
    assert "E_THUMB_WORDS" in check_title("Charlie's Muddy Day", "one two three four", NAMES).codes()
    assert "W_THUMB_REPEATS" in check_title("Charlie's Muddy Day", "Muddy Charlie", NAMES).codes()


def test_mobile_length_and_character_warnings():
    codes = check_title("A very long but otherwise friendly title for kids", "", NAMES).codes()
    assert {"W_TITLE_MOBILE", "W_NO_CHARACTER"} <= codes


# ---- style sheet -----------------------------------------------------------------------------
def test_style_sheet_keeps_character_fixed_and_flags_owner_decision(bible):
    md = build_style_sheet(bible, "sophie")
    tag = bible["characters"]["sophie"]["prompt_tag"]
    usable = [s for s in STYLES if s[3] != "avoid"]
    assert md.count(tag) == len(usable)
    assert "Owner decision needed" in md and "Toy bricks" in md
    assert "## 10. Toy bricks" not in md  # brand-adjacent style is listed as avoid, with no prompt


@pytest.mark.parametrize("title", ["Episode 4: Charlie's Bath", "Max's Big Day Part 2", "Season 1 Apples", "Sophie #3"])
def test_sitcom_format_rejects_episode_labels(title):
    assert "E_EPISODE_LANGUAGE" in check_title(title, "", NAMES).codes()


def test_long_on_screen_text_is_wrapped_to_fit(ep3, bible):
    ep3["scenes"][-1]["shots"][-1]["on_screen_text"] = ["Poppyville", "Every Day Has a Little Story!"]
    last = shot_cards(ep3, bible)[-1]
    assert "Every Day Has" in last["on_screen"]
    assert all(len(line) <= 16 for line in last["on_screen"].splitlines())
