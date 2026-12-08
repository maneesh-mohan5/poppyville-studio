import copy

import pytest

from poppyville.quality_control import validate_episode


def run(ep, bible, locations, rules):
    return validate_episode(ep, bible, locations, rules)


@pytest.mark.parametrize("fx", ["ep1", "ep2", "ep3"])
def test_pilots_have_no_errors(fx, request, bible, locations, rules):
    rep = run(request.getfixturevalue(fx), bible, locations, rules)
    assert rep.ok, rep.format()


def first_shot(ep):
    return ep["scenes"][1]["shots"][1]  # a shot with dialogue (Sophie in ep1)


def test_missing_required_field(ep1, bible, locations, rules):
    del ep1["story_objective"]
    assert "E_MISSING_FIELD" in run(ep1, bible, locations, rules).codes()


def test_educational_topic_requires_claims(ep2, bible, locations, rules):
    ep2["educational_claims"] = []
    assert "E_EDU_CLAIMS" in run(ep2, bible, locations, rules).codes()


def test_duration_out_of_range(ep1, bible, locations, rules):
    ep1["duration_seconds"] = 90
    codes = run(ep1, bible, locations, rules).codes()
    assert "E_DURATION_RANGE" in codes and "E_TIMING" in codes


def test_wrong_aspect_ratio(ep1, bible, locations, rules):
    ep1["aspect_ratio"] = "16:9"
    assert "E_ASPECT" in run(ep1, bible, locations, rules).codes()


def test_timing_gap_between_shots(ep1, bible, locations, rules):
    ep1["scenes"][1]["shots"][1]["start"] += 0.5
    assert "E_TIMING" in run(ep1, bible, locations, rules).codes()


def test_hook_too_long(ep1, bible, locations, rules):
    ep1["scenes"][0]["end"] = 5.0
    ep1["scenes"][0]["shots"][0]["end"] = 5.0
    ep1["scenes"][1]["start"] = 5.0
    ep1["scenes"][1]["shots"][0]["start"] = 5.0
    assert "E_HOOK" in run(ep1, bible, locations, rules).codes()


def test_shot_too_long(ep1, bible, locations, rules):
    ep1["scenes"][2]["shots"][0]["end"] = 17.0  # 10 -> 17 s
    assert "E_SHOT_LONG" in run(ep1, bible, locations, rules).codes()


def test_missing_beat_and_order(ep1, bible, locations, rules):
    ep1["scenes"][3]["beat"] = "payoff"
    codes = run(ep1, bible, locations, rules).codes()
    assert "E_STRUCTURE" in codes


def test_unknown_character_and_cast_mismatch(ep1, bible, locations, rules):
    ep1["scenes"][1]["shots"][1]["characters"] = ["sophie", "ghostly_friend"]
    codes = run(ep1, bible, locations, rules).codes()
    assert "E_CHARACTER_UNKNOWN" in codes
    ep = copy.deepcopy(ep1)
    ep["characters"].remove("daisy")
    assert "E_CAST_MISMATCH" in run(ep, bible, locations, rules).codes()


def test_unknown_location(ep1, bible, locations, rules):
    ep1["location"] = "moon_base"
    assert "E_LOCATION_UNKNOWN" in run(ep1, bible, locations, rules).codes()


def test_avi_dialogue_limit(ep1, bible, locations, rules):
    for sc in ep1["scenes"]:
        for sh in sc["shots"]:
            for d in sh["dialogue"]:
                if d["character"] == "max":
                    d["line"] = "I would like some more bananas please"
                    rep = run(ep1, bible, locations, rules)
                    assert "E_TODDLER_COMPLEXITY" in rep.codes()
                    return
    pytest.fail("no Max line found")


def test_animals_never_speak(ep1, bible, locations, rules):
    ep1["scenes"][0]["shots"][0]["dialogue"] = [{"character": "charlie", "line": "Woof", "delivery": "bark"}]
    assert "E_ANIMAL_SPEECH" in run(ep1, bible, locations, rules).codes()


def test_dialogue_too_fast(ep1, bible, locations, rules):
    sh = ep1["scenes"][1]["shots"][1]
    sh["dialogue"] = [{"character": "sophie", "line": "one two three four five six seven eight", "delivery": "fast"}] * 2
    codes = run(ep1, bible, locations, rules).codes()
    assert {"E_DIALOGUE_SPEED"} & codes


def test_banned_word_detected(ep1, bible, locations, rules):
    ep1["scenes"][1]["shots"][1]["dialogue"][0]["line"] = "That is stupid!"
    assert "E_BANNED_WORD" in run(ep1, bible, locations, rules).codes()


def test_banned_word_uses_word_boundaries(ep1, bible, locations, rules):
    ep1["scenes"][1]["shots"][1]["dialogue"][0]["line"] = "Diet pancakes, please!"  # contains 'die' inside 'diet'
    assert "E_BANNED_WORD" not in run(ep1, bible, locations, rules).codes()


def test_fantasy_rejected(ep1, bible, locations, rules):
    ep1["scenes"][2]["shots"][0]["action"] += " A magic fairy appears."
    assert "E_FANTASY" in run(ep1, bible, locations, rules).codes()


def test_hazards_need_safety_notes(ep1, bible, locations, rules):
    ep1["safety_notes"] = []
    assert "E_SAFETY_NOTES" in run(ep1, bible, locations, rules).codes()


def test_hazard_with_notes_is_flagged_for_human_review(ep1, bible, locations, rules):
    rep = run(ep1, bible, locations, rules)
    assert "W_SAFETY_REVIEW" in rep.codes() and rep.ok


def test_prompt_tokens_must_be_known(ep1, bible, locations, rules):
    ep1["scenes"][1]["shots"][1]["animation_prompt"] += " @nobody waves."
    assert "E_PROMPT_TOKEN" in run(ep1, bible, locations, rules).codes()


def test_music_required(ep1, bible, locations, rules):
    ep1["music"] = {"overall": "", "cues": []}
    assert "E_MUSIC" in run(ep1, bible, locations, rules).codes() or "E_MISSING_FIELD" in run(ep1, bible, locations, rules).codes()


def test_duplicate_shot_ids(ep1, bible, locations, rules):
    ep1["scenes"][1]["shots"][1]["shot_id"] = ep1["scenes"][1]["shots"][0]["shot_id"]
    assert "E_DUP_ID" in run(ep1, bible, locations, rules).codes()


def test_unknown_category(ep1, bible, locations, rules):
    ep1["category"] = "gaming_videos"
    assert "E_CATEGORY" in run(ep1, bible, locations, rules).codes()


def test_empty_scenes_returns_early(ep1, bible, locations, rules):
    ep1["scenes"] = []
    assert not run(ep1, bible, locations, rules).ok


def test_safety_review_warning_names_the_shots_and_words(ep1, bible, locations, rules):
    rep = run(ep1, bible, locations, rules)
    msg = next(i.message for i in rep.warnings if i.code == "W_SAFETY_REVIEW")
    assert ":" in msg and "001-" in msg  # e.g. '001-05:stove' tells the reviewer exactly where to look
