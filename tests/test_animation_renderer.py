from poppyville.production.compose import _acting_js


def test_character_action_generates_motion_timeline():
    js = _acting_js(
        "s001_01", ["Sophie"], [], 4.0, False,
        {"actions": [{"character": "Sophie", "action": "jump", "start": 1, "end": 2}],
         "camera": {"move": "push_in"}}
    )
    assert 'tl.to("#s001_01-Sophie"' in js
    assert "y" in js
    assert 'tl.to("#s001_01-cam"' in js


def test_prop_roll_generates_prop_timeline():
    js = _acting_js(
        "s001_02", ["Charlie"], [], 4.0, False,
        {"actions": [{"prop": "apple_1", "action": "roll", "start": .5, "end": 2.5}],
         "camera": {"move": "follow_action"}}
    )
    assert 's001_02-prop-0' in js
    assert "rotation:360" in js


def test_expression_generates_eye_reaction():
    js = _acting_js(
        "s001_03", ["Leo"], [], 3.0, False,
        {"actions": [{"character": "Leo", "action": "gasp", "expression": "surprised",
                      "start": .4, "end": 1.2}]}
    )
    assert "pv-eye" in js
    assert "scaleY:2.00" in js


def test_legacy_shot_still_gets_idle_entrance():
    js = _acting_js("s001_04", ["Emma"], [], 3.0, False)
    assert 'tl.fromTo("#s001_04-Emma"' in js
