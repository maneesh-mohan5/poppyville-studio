import json

import pytest

from poppyville.cli import main


def run(*argv):
    return main(list(argv))


def test_validate_all_pilots(tmp_repo, capsys):
    assert run("validate", "--all") == 0
    out = capsys.readouterr().out
    assert out.count("PASS") == len(list((tmp_repo / "episodes").glob("episode-*.json")))


def test_validate_fails_on_a_broken_script(tmp_repo, capsys):
    p = tmp_repo / "episodes/episode-001-breakfast-mixup.json"
    ep = json.loads(p.read_text())
    ep["scenes"][1]["shots"][1]["dialogue"][0]["line"] = "That is stupid!"
    p.write_text(json.dumps(ep))
    assert run("validate", str(p)) == 1
    assert "E_BANNED_WORD" in capsys.readouterr().out


def test_register_then_storyboard_moves_status_forward(tmp_repo, capsys):
    assert run("register", "--all") == 0
    hist = json.loads((tmp_repo / "stories/episode-history.json").read_text())["episodes"]
    ids = [h["episode_id"] for h in hist]
    on_disk = sorted(json.loads(f.read_text(encoding="utf-8"))["episode_id"]
                     for f in (tmp_repo / "episodes").glob("episode-*.json"))
    # every script on disk is registered exactly once, however many scripts the repo holds
    assert sorted(ids) == on_disk and len(set(ids)) == len(ids)
    assert {"PV-001", "PV-002", "PV-003"} <= set(ids)
    assert {h["production_status"] for h in hist} == {"validated"}
    assert run("storyboard", str(tmp_repo / "episodes/episode-001-breakfast-mixup.json")) == 0
    assert (tmp_repo / "episodes/storyboards/episode-001-breakfast-mixup-storyboard.json").is_file()
    assert (tmp_repo / "episodes/storyboards/episode-001-breakfast-mixup-storyboard.md").is_file()
    run("status")
    assert "storyboarded" in capsys.readouterr().out
    log = json.loads((tmp_repo / "records/episode_log.json").read_text())["events"]
    assert [e["to"] for e in log if e["episode_id"] == "PV-001"] == ["scripted", "validated", "storyboarded"]


def test_register_is_idempotent(tmp_repo, capsys):
    run("register", "--all")
    assert run("register", "--all") == 0  # already-registered episodes are skipped, not an error
    n = len(list((tmp_repo / "episodes").glob("episode-*.json")))
    assert capsys.readouterr().out.count("already registered") == n
    hist = json.loads((tmp_repo / "stories/episode-history.json").read_text())["episodes"]
    assert len(hist) == n


def test_register_refuses_invalid_script(tmp_repo):
    p = tmp_repo / "episodes/episode-002-muddy-garden.json"
    ep = json.loads(p.read_text())
    ep["aspect_ratio"] = "16:9"
    p.write_text(json.dumps(ep))
    assert run("register", str(p)) == 1
    assert json.loads((tmp_repo / "stories/episode-history.json").read_text())["episodes"] == []


def test_storyboard_refuses_invalid_script(tmp_repo, capsys):
    p = tmp_repo / "episodes/episode-001-breakfast-mixup.json"
    ep = json.loads(p.read_text())
    ep["location"] = "moon_base"
    p.write_text(json.dumps(ep))
    assert run("storyboard", str(p)) == 1
    assert "not generated" in capsys.readouterr().out


def test_render_script_writes_markdown_and_srt(tmp_repo):
    p = tmp_repo / "episodes/episode-003-five-apples.json"
    assert run("render-script", str(p), "--srt") == 0
    assert (tmp_repo / "episodes/episode-003-five-apples.md").read_text().startswith("#")
    assert "-->" in (tmp_repo / "episodes/episode-003-five-apples.srt").read_text()


def test_cost_estimate_prints_scenarios_and_a_no_spend_notice(tmp_repo, capsys):
    p = tmp_repo / "episodes/episode-001-breakfast-mixup.json"
    assert run("estimate-cost", str(p)) == 0
    out = capsys.readouterr().out
    assert "kling-3.0-omni-1080p" in out and "No spend has occurred" in out


def test_plan_writes_plan_file(tmp_repo):
    run("register", "--all")
    assert run("plan", "--n", "9", "--write") == 0
    plan = json.loads((tmp_repo / "stories/weekly-content-plan.json").read_text())
    numbers = [json.loads(f.read_text(encoding="utf-8"))["number"]
               for f in (tmp_repo / "episodes").glob("episode-*.json")]
    # the plan starts right after the highest script number, however many scripts exist
    assert len(plan["slots"]) == 9 and plan["slots"][0]["episode_number"] == max(numbers) + 1


def test_check_publish_blocks_a_draft_and_default_controls_are_paused(tmp_repo, capsys):
    run("register", "--all")
    assert run("check-publish", "PV-001") == 0
    out = capsys.readouterr().out
    assert "BLOCKED:" in out and "master pause is ON" in out and "no real, non-empty .mp4" in out


def test_approve_cli_refuses_without_qc_and_review_state(tmp_repo, capsys):
    run("register", "--all")
    assert run("approve", "PV-001", "--approved-by", "Owner", "--evidence", "I said yes") == 1
    assert "cannot approve" in capsys.readouterr().out


def test_approve_cli_requires_named_approver_and_evidence(tmp_repo):
    with pytest.raises(SystemExit):
        run("approve", "PV-001")
