import copy

from poppyville.quality_control import validate_episode
from poppyville.story_generator import check_novelty, fingerprint, plan_next_slots


def intro_from(ep, n=0):
    e = copy.deepcopy(ep)
    e.update(category="series_introduction", episode_id=f"PV-00{n}", number=n, jokes=[f"unique intro joke {n}"],
             main_conflict=f"unique intro conflict {n}", educational_topic=None, educational_claims=[])
    return e


def test_series_introduction_is_a_valid_category(ep1, bible, locations, rules):
    assert "E_CATEGORY" not in validate_episode(intro_from(ep1), bible, locations, rules).codes()


def test_only_one_series_introduction_is_allowed(ep1, rules):
    first = fingerprint(intro_from(ep1, 0))
    second = intro_from(ep1, 9)
    assert "E_SPECIAL_LIMIT" in check_novelty(second, [first], rules).codes()
    assert "E_SPECIAL_LIMIT" not in check_novelty(intro_from(ep1, 0), [first], rules).codes()  # itself


def test_planner_never_schedules_the_introduction(rules):
    slots = plan_next_slots([], rules, 60)
    assert all(s["category"] != "series_introduction" for s in slots)
