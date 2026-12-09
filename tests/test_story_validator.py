"""Script validator, originality check, topic picker and Markdown renderer for the narrated format."""
import pytest

from poppyville.quality_control import validate_episode
from poppyville.script_writer import render_markdown
from poppyville.story_generator import check_novelty, fingerprint
from poppyville.story_generator.topics import free_topics


def codes(ep, bible, locations, rules):
    return validate_episode(ep, bible, locations, rules).codes()


def test_sample_story_passes_cleanly(story, bible, locations, rules):
    rep = validate_episode(story, bible, locations, rules)
    assert rep.ok and not rep.warnings, rep.format()


@pytest.mark.parametrize("field", ["sources", "fact_claims", "hook_line", "story_cast", "structure"])
def test_required_fields(story, bible, locations, rules, field):
    del story[field]
    assert "E_MISSING_FIELD" in codes(story, bible, locations, rules)


def test_every_number_said_must_be_sourced(story, bible, locations, rules):
    story["scenes"][4]["shots"][0]["dialogue"][0]["line"] = "Some 900,000 copies are printed in the first two months."
    rep = validate_episode(story, bible, locations, rules)
    assert any(i.code == "E_UNSOURCED_NUMBER" and "900000" in i.message for i in rep.issues)


def test_numbers_on_screen_are_checked_too(story, bible, locations, rules):
    story["scenes"][4]["shots"][2]["on_screen_text"] = ["1962"]
    assert "E_UNSOURCED_NUMBER" in codes(story, bible, locations, rules)


def test_claims_need_known_sources_and_two_publishers(story, bible, locations, rules):
    story["fact_claims"][0]["source_ids"] = ["S9"]
    assert "E_CLAIM" in codes(story, bible, locations, rules)
    story["sources"] = story["sources"][:1]
    assert "E_SOURCES_FEW" in codes(story, bible, locations, rules)


def test_source_needs_a_real_address(story, bible, locations, rules):
    story["sources"][0]["url"] = "London Museum website"
    assert "E_SOURCE" in codes(story, bible, locations, rules)


def test_hook_must_be_fast_and_say_something(story, bible, locations, rules):
    story["scenes"][0]["shots"][0]["dialogue"] = []
    story["scenes"][0]["shots"][0].pop("on_screen_text")
    assert "E_HOOK" in codes(story, bible, locations, rules)


def test_beats_must_be_in_order(story, bible, locations, rules):
    story["scenes"][1]["beat"], story["scenes"][2]["beat"] = "stakes", "setup"
    assert "E_STRUCTURE" in codes(story, bible, locations, rules)


def test_button_only_at_the_end(story, bible, locations, rules):
    story["scenes"][4]["beat"] = "button"
    assert "E_STRUCTURE" in codes(story, bible, locations, rules)


def test_narrator_is_a_voice_only(story, bible, locations, rules):
    story["scenes"][1]["shots"][0]["characters"].append("narrator")
    assert "E_OFFSCREEN_ON_SCREEN" in codes(story, bible, locations, rules)


def test_living_person_cannot_be_the_doubter(story, bible, locations, rules):
    story["story_cast"]["rival"].update(real_person=True, living=True, plays="a named living critic")
    c = codes(story, bible, locations, rules)
    assert "E_LIVING_RIVAL" in c and "W_LIVING_PERSON" in c


def test_real_person_needs_living_flag(story, bible, locations, rules):
    del story["story_cast"]["lead"]["living"]
    assert "E_REAL_PERSON" in codes(story, bible, locations, rules)


def test_every_on_screen_role_needs_a_story_cast_entry(story, bible, locations, rules):
    del story["story_cast"]["crowd"]
    assert "E_STORY_CAST" in codes(story, bible, locations, rules)


def test_narration_speed_limits(story, bible, locations, rules):
    story["scenes"][0]["shots"][0]["dialogue"][0]["line"] = ("This map was rejected as too radical by the people "
                                                              "who ran the trains back then")
    assert "E_DIALOGUE_SPEED" in codes(story, bible, locations, rules)


def test_long_format_is_not_enabled_yet(story, bible, locations, rules):
    story["format"], story["aspect_ratio"] = "long", "16:9"
    assert "E_FORMAT_DISABLED" in codes(story, bible, locations, rules)


def test_danger_words_need_safety_notes(story, bible, locations, rules):
    story["scenes"][1]["shots"][1]["action"] += " A small fire starts in the bin."
    assert "E_SAFETY_NOTES" in codes(story, bible, locations, rules)
    story["safety_notes"] = ["The fire is put out at once; nothing to copy."]
    c = codes(story, bible, locations, rules)
    assert "E_SAFETY_NOTES" not in c and "W_SAFETY_REVIEW" in c


def test_sensitive_and_absolute_words_are_flagged(story, bible, locations, rules):
    story["scenes"][5]["shots"][0]["dialogue"][0]["line"] = "Nobody could invest in a better map."
    c = codes(story, bible, locations, rules)
    assert {"W_SENSITIVE_TOPIC", "W_ABSOLUTE"} <= c


def test_quiz_and_puzzle_structures_are_known(story, bible, locations, rules):
    for s in ("quiz_guess", "find_it"):
        story["structure"] = s
        assert "E_STRUCTURE_TYPE" not in codes(story, bible, locations, rules)


# ---- originality ---------------------------------------------------------------------------------------------------
def test_same_topic_or_hook_again_is_refused(story, ep1, rules):
    history = [fingerprint(ep1)]
    story["number"] = 2
    c = check_novelty(story, history, rules).codes()
    assert {"E_REPEAT_TOPIC", "E_REPEAT_HOOK"} <= c


def test_structure_cooldown_forces_variety(story, ep1, rules):
    old = fingerprint(ep1)
    old.update(topic="Something else entirely", hook_line="A different opening", payoff="Another ending")
    story["number"] = 2
    assert "E_REPEAT_STRUCTURE" in check_novelty(story, [old], rules).codes()
    old["structure"] = "myth_busted"
    assert check_novelty(story, [old], rules).ok


# ---- topics and rendering ------------------------------------------------------------------------------------------
def test_free_topics_respect_history_and_rotate(rules):
    bank = [{"id": f"T{i}", "category": c, "structure": s, "topic": t, "status": "open"} for i, (c, s, t) in enumerate([
        ("science", "myth_busted", "Lightning and the same place twice"),
        ("science", "myth_busted", "Goldfish memory"),
        ("space", "quiz_guess", "Hammer and feather on the Moon"),
        ("history", "unlikely_origin", "Why ships say SOS"),
    ])]
    history = [{"number": 1, "topic": "Why ships say SOS today", "structure": "unlikely_origin", "category": "history"}]
    picks = free_topics(bank, history, rules, 3)
    assert "T3" not in [p["id"] for p in picks]
    assert all(a["structure"] != b["structure"] for a, b in zip(picks, picks[1:]))


def test_markdown_lists_claims_sources_and_no_viewer_facing_ids(story, bible, locations, rules):
    md = render_markdown(story, bible, locations, rules["category_labels"])
    assert md.startswith("# The Tube map")
    assert "## Fact claims" in md and "https://www.londonmuseum.org.uk" in md
    assert "plays Harry Beck" in md and "Episode" not in md.splitlines()[0]
