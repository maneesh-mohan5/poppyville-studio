"""General-audience mode: content-mode routing, explainer/quiz script checks and research dossier checks.
Also proves the children's show validation is unchanged."""
import copy
import json

import pytest

from poppyville import config
from poppyville.cli import main
from poppyville.general import validate_research
from poppyville.modes import GENERAL, KIDS, load_modes, mode_of, validate_script
from poppyville.quality_control import validate_episode

from conftest import ROOT


def codes(rep):
    return {i.code for i in rep.issues}


def research():
    src = {"url": "https://example.org/zips", "publisher": "Example Science Museum", "date": "2024-01-01",
           "accessed": "2026-12-09", "evidence": "Short summary of the source.", "reliability": "museum"}
    return {"video_id": "GX-TEST",
            "claims": [{"id": "c1", "claim": "Zip teeth lock together.", "confidence": "established", "sources": [src]},
                       {"id": "c2", "claim": "The slider wedges teeth apart.", "confidence": "established",
                        "sources": [src]}]}


def beat(i, role, start, end, claims=(), **kw):
    b = {"id": f"b{i}", "role": role, "start": start, "end": end,
         "narration": "A short clear line of narration here.", "visual": "Close-up of the object.",
         "camera": "push_in", "claims": list(claims)}
    b.update(kw)
    return b


def explainer():
    return {"content_mode": GENERAL, "video_id": "GX-TEST", "format": "how_it_works", "title": "How a zip works",
            "audience": "general", "made_for_kids_review": "required", "status": "draft", "aspect": "9:16",
            "duration_seconds": 30, "fps": 30, "research_file": "explainers/GX-TEST/research.json",
            "music_mood": "curious",
            "beats": [beat(1, "hook", 0, 4), beat(2, "object", 4, 10, ["c1"]), beat(3, "mechanism", 10, 18, ["c2"]),
                      beat(4, "proof", 18, 25, ["c1"]), beat(5, "takeaway", 25, 30)]}


def quiz():
    s = explainer()
    s.update(format="quiz", title="Quick quiz", quiz={"question": "What locks a zip?", "answer": "the slider",
                                                       "thinking_seconds": 5})
    s["beats"] = [beat(1, "question", 0, 6), beat(2, "countdown", 6, 12, on_screen_text="5 4 3 2 1"),
                  beat(3, "answer", 12, 20, ["c2"], narration="It is the slider that wedges the teeth."),
                  beat(4, "explanation", 20, 30, ["c1"])]
    return s


def check(s, r="default"):
    return validate_script(s, ROOT, research() if r == "default" else r)


# ------------------------------------------------------------------ children's mode stays exactly the same
def test_kids_scripts_get_exactly_the_old_checks(pilot_files, bible, locations, rules):
    for f in pilot_files:
        ep = config.load_episode(f)
        assert mode_of(ep, load_modes(ROOT)) == KIDS
        assert validate_script(copy.deepcopy(ep), ROOT).issues == validate_episode(ep, bible, locations, rules).issues


def test_existing_validate_command_still_passes_the_pilots(tmp_repo, capsys):
    assert main(["validate", "--all"]) == 0


def test_unknown_mode_is_rejected():
    assert "E_MODE_UNKNOWN" in codes(validate_script({"content_mode": "cooking"}, ROOT))


def test_modes_config_has_both_modes():
    m = load_modes(ROOT)
    assert {KIDS, GENERAL} <= set(m["modes"])
    assert m["modes"][GENERAL]["network_providers_enabled"] is False


# ------------------------------------------------------------------ explainer scripts
def test_a_good_explainer_passes():
    rep = check(explainer())
    assert rep.ok, rep.format()


def test_a_good_quiz_passes():
    rep = check(quiz())
    assert rep.ok, rep.format()


@pytest.mark.parametrize("field,value,code", [
    ("audience", "kids", "E_AUDIENCE"),
    ("made_for_kids_review", "no", "E_MFK_REVIEW"),
    ("format", "vlog", "E_FORMAT"),
    ("status", "approved", "E_STATUS"),
    ("aspect", "4:3", "E_ASPECT"),
])
def test_header_rules(field, value, code):
    s = explainer()
    s[field] = value
    assert code in codes(check(s))


def test_missing_and_misordered_blueprint_roles():
    s = explainer()
    s["beats"][3]["role"] = "extra"            # no proof beat
    assert "E_ROLE_ORDER" in codes(check(s))
    s = explainer()
    s["beats"][1]["role"], s["beats"][2]["role"] = "mechanism", "object"
    assert "E_ROLE_ORDER" in codes(check(s))


def test_extra_beats_in_between_are_fine():
    s = explainer()
    s["beats"].insert(3, beat(9, "recap", 18, 20))
    s["beats"][4]["start"] = 20
    assert check(s).ok


def test_timing_gaps_and_totals():
    s = explainer()
    s["beats"][2]["start"] = 11
    assert "E_BEAT_GAP" in codes(check(s))
    s = explainer()
    s["duration_seconds"] = 35
    assert "E_BEAT_TOTAL" in codes(check(s))
    s = explainer()
    s["duration_seconds"] = 20
    assert "E_DURATION_RANGE" in codes(check(s))


def test_narration_that_is_too_fast():
    s = explainer()
    s["beats"][0]["narration"] = "word " * 120
    assert "E_NARRATION_FAST" in codes(check(s))


def test_every_beat_needs_a_visual():
    s = explainer()
    s["beats"][2]["visual"] = ""
    assert "E_BEAT_VISUAL" in codes(check(s))


def test_childrens_cast_is_not_used_unless_the_owner_allows():
    s = explainer()
    s["beats"][0]["narration"] = "Sophie asks how a zip works."
    assert "E_KIDS_CAST" in codes(check(s))
    s["owner_allows_kids_cast"] = True
    assert "E_KIDS_CAST" not in codes(check(s))


def test_ordinary_words_are_not_mistaken_for_cast_names():
    s = explainer()
    s["beats"][0]["narration"] = "At max speed the slider closes the teeth."
    assert "E_KIDS_CAST" not in codes(check(s))


def test_dramatized_scene_must_be_labelled():
    s = explainer()
    s["beats"][0]["dramatized"] = True
    assert "E_DRAMATIZED_LABEL" in codes(check(s))
    s["beats"][0]["labelled_illustrative"] = True
    assert "E_DRAMATIZED_LABEL" not in codes(check(s))


# ------------------------------------------------------------------ sources
def test_claims_must_be_sourced():
    s = explainer()
    for b in s["beats"]:
        b["claims"] = []
    assert "E_NO_CLAIMS" in codes(check(s))
    assert "E_RESEARCH_MISSING" in codes(check(explainer(), None))
    s = explainer()
    s["beats"][1]["claims"] = ["c9"]
    assert "E_CLAIM_UNKNOWN" in codes(check(s))


def test_research_dossier_rules():
    r = research()
    r["claims"][0]["sources"] = []
    r["claims"][1]["confidence"] = "disputed"
    rep = validate_research(r)
    assert "E_CLAIM_NO_SOURCE" in codes(rep) and "W_CLAIM_NOT_ESTABLISHED" in codes(rep)
    r = research()
    r["claims"][0]["sources"][0].update(url="example.org", accessed="9 Dec", evidence="x" * 400, publisher="")
    assert {"E_SOURCE_URL", "E_SOURCE_ACCESSED", "E_SOURCE_EVIDENCE_LONG", "E_SOURCE_PUBLISHER"} <= codes(
        validate_research(r))
    r = research()
    r["claims"][1]["id"] = "c1"
    assert "E_CLAIM_DUP" in codes(validate_research(r))


# ------------------------------------------------------------------ quizzes
def test_quiz_needs_thinking_time_and_a_sourced_answer():
    s = quiz()
    s["quiz"]["thinking_seconds"] = 2
    assert "E_QUIZ_THINK" in codes(check(s))
    s = quiz()
    s["quiz"]["thinking_seconds"] = 8
    assert "E_QUIZ_COUNTDOWN" in codes(check(s))
    s = quiz()
    s["beats"][2]["claims"] = []
    assert "E_QUIZ_ANSWER_SOURCE" in codes(check(s))


# ------------------------------------------------------------------ command line
def test_validate_explainer_command(tmp_repo, capsys):
    d = tmp_repo / "explainers/GX-TEST"
    d.mkdir(parents=True)
    (d / "script.json").write_text(json.dumps(explainer()))
    (d / "research.json").write_text(json.dumps(research()))
    assert main(["validate-explainer"]) == 0
    assert "PASS" in capsys.readouterr().out
    bad = explainer()
    bad["audience"] = "kids"
    (d / "script.json").write_text(json.dumps(bad))
    assert main(["validate-explainer", str(d / "script.json")]) == 1
    assert "E_AUDIENCE" in capsys.readouterr().out


def test_accented_names_count_as_one_word():
    from poppyville.general.explainer import _words
    assert _words("Patented by László Bíró in 1938, it's tiny.") == 8


def test_the_ballpoint_pen_prototype_script_passes():
    d = ROOT / "explainers/GX-0001-ballpoint-pen"
    rep = validate_script(json.loads((d / "script.json").read_text(encoding="utf-8")), ROOT,
                          json.loads((d / "research.json").read_text(encoding="utf-8")))
    assert rep.ok, rep.format()


# --- narrator casting (owner rule: Voice A by default, delivery suits the video) ---

def _mode():
    return load_modes(ROOT)["modes"]["general_explainer"]


def test_narrator_defaults_to_voice_a_and_format_mood():
    from poppyville.general import cast_narrator
    s = {"format": "quiz", "beats": [{"id": "q1"}, {"id": "q2", "tone": "suspense"}]}
    c = cast_narrator(s, _mode())
    assert c["voice"] == "af_heart" and c["mood"] == "excited"
    assert c["beats"][0]["speed"] > 1.0 and c["beats"][1]["speed"] < 1.0


def test_narrator_script_can_pick_another_approved_voice():
    from poppyville.general import cast_narrator
    c = cast_narrator({"format": "true_story", "narrator": {"voice": "bm_george"}, "beats": []}, _mode())
    assert c["voice"] == "bm_george" and c["lang"] == "en-gb" and c["mood"] == "serious"


def test_unknown_narrator_voice_or_tone_is_an_error():
    from poppyville.general.narrator import check_narrator
    from poppyville.quality_control import Report
    rep = Report("x")
    check_narrator({"narrator": {"voice": "someone_famous", "mood": "angry"}, "beats": [{"tone": "shouty"}]}, _mode(), rep)
    codes = [i.code for i in rep.issues]
    assert codes.count("E_NARRATOR_MOOD") == 2 and "E_NARRATOR_VOICE" in codes
