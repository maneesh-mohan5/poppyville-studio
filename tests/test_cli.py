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
    p = tmp_repo / "episodes/episode-101-tube-map-too-radical.json"
    ep = json.loads(p.read_text())
    ep["scenes"][1]["shots"][1]["dialogue"][0]["line"] = "Damn, that map!"
    p.write_text(json.dumps(ep))
    assert run("validate", str(p)) == 1
    assert "E_BANNED_WORD" in capsys.readouterr().out


def test_register_then_status(tmp_repo, capsys):
    assert run("register", "--all") == 0
    hist = json.loads((tmp_repo / "stories/episode-history.json").read_text())["episodes"]
    assert [h["episode_id"] for h in hist] == ["PV-101"]
    assert hist[0]["production_status"] == "validated" and hist[0]["youtube_audience"] == "not_made_for_kids"
    assert hist[0]["structure"] == "underdog_vindicated"
    run("status")
    assert "validated" in capsys.readouterr().out


def test_register_is_idempotent(tmp_repo, capsys):
    run("register", "--all")
    assert run("register", "--all") == 0  # already-registered episodes are skipped, not an error
    n = len(list((tmp_repo / "episodes").glob("episode-*.json")))
    assert capsys.readouterr().out.count("already registered") == n
    hist = json.loads((tmp_repo / "stories/episode-history.json").read_text())["episodes"]
    assert len(hist) == n


def test_register_refuses_invalid_script(tmp_repo):
    p = tmp_repo / "episodes/episode-101-tube-map-too-radical.json"
    ep = json.loads(p.read_text())
    ep["aspect_ratio"] = "16:9"
    p.write_text(json.dumps(ep))
    assert run("register", str(p)) == 1
    assert json.loads((tmp_repo / "stories/episode-history.json").read_text())["episodes"] == []


def test_render_script_writes_markdown_and_srt(tmp_repo):
    p = tmp_repo / "episodes/episode-101-tube-map-too-radical.json"
    assert run("render-script", str(p), "--srt") == 0
    assert (tmp_repo / "episodes/episode-101-tube-map-too-radical.md").read_text().startswith("#")
    assert "-->" in (tmp_repo / "episodes/episode-101-tube-map-too-radical.srt").read_text()


def test_topics_skips_used_topics_and_rotates_structures(tmp_repo, capsys):
    run("register", "--all")
    capsys.readouterr()
    assert run("topics", "--n", "6") == 0
    lines = capsys.readouterr().out.strip().splitlines()
    assert len(lines) == 6 and not any("Harry Beck" in l for l in lines)
    structures = [l.split()[2] for l in lines]
    assert all(a != b for a, b in zip(structures, structures[1:]))


def test_check_publish_blocks_a_draft_and_default_controls_are_paused(tmp_repo, capsys):
    run("register", "--all")
    assert run("check-publish", "PV-101") == 0
    out = capsys.readouterr().out
    assert "BLOCKED:" in out and "master pause is ON" in out and "no real, non-empty .mp4" in out


def test_approve_cli_refuses_without_qc_and_review_state(tmp_repo, capsys):
    run("register", "--all")
    assert run("approve", "PV-001", "--approved-by", "Owner", "--evidence", "I said yes") == 1
    assert "cannot approve" in capsys.readouterr().out


def test_approve_cli_requires_named_approver_and_evidence(tmp_repo):
    with pytest.raises(SystemExit):
        run("approve", "PV-001")
