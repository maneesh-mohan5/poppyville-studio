import json

import pytest

from poppyville.animation.spec import load_catalog, normalize_animation_spec, validate_animation_spec


@pytest.fixture
def episode():
    return {
        "episode_id": "PV-999",
        "characters": ["Sophie", "Leo", "Charlie"],
        "shots": [{
            "shot_id": "S01",
            "duration_seconds": 5,
            "characters": ["Sophie", "Charlie"],
            "animation": {
                "actions": [
                    {"character": "Sophie", "action": "point", "expression": "excited", "start": 0.5, "end": 1.2},
                    {"character": "Charlie", "action": "sniff", "expression": "curious", "start": 1.5, "end": 2.2},
                    {"prop": "apple_5", "action": "roll", "start": 2.2, "end": 3.0}
                ],
                "camera": {"move": "follow_action"},
                "mood": "silly",
                "transition": "cut"
            }
        }]
    }


def test_valid_animation_spec_passes(episode):
    assert validate_animation_spec(episode) == []


def test_canonical_nested_scene_shots_are_validated():
    episode = {
        "characters": ["Sophie"],
        "scenes": [{
            "start": 0,
            "end": 4,
            "shots": [{
                "shot_id": "001-01",
                "start": 0,
                "end": 4,
                "characters": ["Sophie"],
                "animation": {
                    "actions": [{"character": "Sophie", "action": "wave", "start": 0.5, "end": 1.5}],
                    "camera": {"move": "push_in"}
                }
            }]
        }]
    }
    assert validate_animation_spec(episode) == []


def test_nested_event_cannot_exceed_shot_duration():
    episode = {
        "scenes": [{"shots": [{
            "start": 2, "end": 5, "characters": ["Sophie"],
            "animation": {"actions": [{"character": "Sophie", "action": "jump", "start": 0, "end": 4}]}
        }]}]
    }
    assert any("beyond shot duration" in issue.message for issue in validate_animation_spec(episode))


def test_legacy_episode_without_animation_remains_valid():
    assert validate_animation_spec({"shots": [{"shot_id": "S01"}]}) == []


def test_unknown_action_is_rejected(episode):
    episode["shots"][0]["animation"]["actions"][0]["action"] = "teleport"
    assert any("unknown action" in issue.message for issue in validate_animation_spec(episode))


def test_character_must_be_in_shot_cast(episode):
    episode["shots"][0]["animation"]["actions"][0]["character"] = "Oliver"
    assert any("not in this shot's cast" in issue.message for issue in validate_animation_spec(episode))


def test_event_cannot_exceed_shot_duration(episode):
    episode["shots"][0]["animation"]["actions"][0]["end"] = 8
    assert any("beyond shot duration" in issue.message for issue in validate_animation_spec(episode))


def test_end_must_follow_start(episode):
    episode["shots"][0]["animation"]["actions"][0].update({"start": 2, "end": 1})
    assert any("end must be greater" in issue.message for issue in validate_animation_spec(episode))


def test_normalizer_adds_defaults(episode):
    normalized = normalize_animation_spec(episode)
    assert normalized["shots"][0]["animation"]["camera"]["move"] == "follow_action"
    assert normalized["shots"][0]["animation"]["beats"] == []


def test_normalizer_adds_defaults_to_nested_scene_shots():
    episode = {"scenes": [{"shots": [{"start": 0, "end": 2}]}]}
    normalized = normalize_animation_spec(episode)
    animation = normalized["scenes"][0]["shots"][0]["animation"]
    assert animation["camera"]["move"] == "static"
    assert animation["mood"] == "warm_playful"


def test_unknown_mood_is_rejected(episode):
    episode["shots"][0]["animation"]["mood"] = "chaotic"
    assert any("unknown mood" in issue.message for issue in validate_animation_spec(episode))


def test_normalizer_fails_closed(episode):
    episode["shots"][0]["animation"]["camera"]["move"] = "shake_everywhere"
    with pytest.raises(ValueError):
        normalize_animation_spec(episode)
