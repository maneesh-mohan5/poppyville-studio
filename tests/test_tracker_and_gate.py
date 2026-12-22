import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from poppyville.publishing import (GateError, check_publishable, enable_automation, init_review_package,
                                   load_controls, package_status, queue_for_publishing, record_first_publication)
from poppyville.publishing.gate import automation_active, move_package
from poppyville.tracker import EpisodeStore, TrackerError

NOW = datetime(2026, 12, 20, 9, 0, tzinfo=timezone.utc)


@pytest.fixture()
def store(tmp_path, ep1):
    s = EpisodeStore(tmp_path / "history.json", tmp_path / "log.json")
    s.register_episode(ep1, "episodes/ep1.json", now=NOW)
    return s


def walk(store, eid, *statuses):
    for st in statuses:
        store.set_status(eid, st, now=NOW)


def to_pending_review(store, tmp_path, eid="PV-001"):
    walk(store, eid, "validated", "storyboarded", "generating", "rendered")
    video = tmp_path / "final.mp4"
    video.write_bytes(b"\x00\x00\x00 ftypmp42 fake-but-nonempty")
    store.attach_video(eid, video)
    store.set_qc(eid, True, report="qc.txt", now=NOW)
    walk(store, eid, "qc_passed", "pending_review")
    return video


def build_package(review_root, eid, stage, items_missing=()):
    pkg = review_root / stage / eid
    pkg.mkdir(parents=True, exist_ok=True)
    items = {"final_mp4": "final.mp4", "script": "script.md", "thumbnail": "thumb.png", "title": "The Breakfast Mix-Up",
             "description": "A funny family breakfast.", "captions": "captions.srt", "content_category": "Family comedy",
             "qc_report": "qc.txt", "copyright_check": "copyright.txt", "proposed_publish_date": "2026-12-22"}
    for k, v in items.items():
        if k in items_missing:
            items[k] = ""
        elif k in {"final_mp4", "script", "thumbnail", "captions", "qc_report", "copyright_check"}:
            (pkg / v).write_bytes(b"x")
    (pkg / "manifest.json").write_text(json.dumps({"episode_id": eid, "items": items}))
    return pkg


def controls(**kw):
    c = {"master_pause": False, "automated_publishing_enabled": False, "approval_phase_days": 7,
         "first_publish_date": None, "automation_authorisation": None, "audience_setting_required": "not_made_for_kids"}
    c.update(kw)
    return c


# ---- tracker --------------------------------------------------------------------------------
def test_register_creates_unpublished_general_audience_record(store):
    rec = store.get("PV-001")
    assert rec["production_status"] == "scripted" and rec["publishing_status"] == "unpublished"
    assert rec["youtube_audience"] == "not_made_for_kids" and rec["video_file"] is None and rec["approval"] is None
    assert store.summary()["published"] == 0


def test_duplicate_registration_refused(store, ep1):
    with pytest.raises(TrackerError):
        store.register_episode(ep1, "x.json")


def test_illegal_transitions_are_refused(store):
    with pytest.raises(TrackerError):
        store.set_status("PV-001", "rendered")  # cannot skip generation
    with pytest.raises(TrackerError):
        store.set_status("PV-001", "nonsense")


def test_cannot_set_approved_via_set_status(store, tmp_path):
    to_pending_review(store, tmp_path)
    with pytest.raises(TrackerError, match="approve"):
        store.set_status("PV-001", "approved")


def test_transitions_are_logged_and_persisted(store, tmp_path):
    walk(store, "PV-001", "validated", "storyboarded")
    log = json.loads((tmp_path / "log.json").read_text())["events"]
    assert [e["to"] for e in log] == ["scripted", "validated", "storyboarded"]
    reopened = EpisodeStore(tmp_path / "history.json", tmp_path / "log.json")
    assert reopened.get("PV-001")["production_status"] == "storyboarded"


def test_video_must_be_a_real_nonempty_mp4(store, tmp_path):
    with pytest.raises(TrackerError):
        store.attach_video("PV-001", tmp_path / "missing.mp4")
    empty = tmp_path / "empty.mp4"
    empty.write_bytes(b"")
    with pytest.raises(TrackerError):
        store.attach_video("PV-001", empty)
    wrong = tmp_path / "clip.mov"
    wrong.write_bytes(b"data")
    with pytest.raises(TrackerError):
        store.attach_video("PV-001", wrong)
    assert store.get("PV-001")["video_file"] is None


def test_approve_requires_pending_review_passed_qc_and_evidence(store, tmp_path):
    with pytest.raises(TrackerError, match="pending_review"):
        store.approve("PV-001", "Owner", "looks great", now=NOW)
    to_pending_review(store, tmp_path)
    with pytest.raises(TrackerError):
        store.approve("PV-001", "", "ok", now=NOW)
    with pytest.raises(TrackerError):
        store.approve("PV-001", "Owner", "  ", now=NOW)
    store.approve("PV-001", "Owner", "Approved in chat: 'yes, post PV-001'", now=NOW)
    rec = store.get("PV-001")
    assert rec["production_status"] == "approved" and rec["approval"]["approved_by"] == "Owner"
    assert rec["approval"]["approved_at"]


def test_approve_blocked_if_qc_failed(store, tmp_path):
    to_pending_review(store, tmp_path)
    store.get("PV-001")["qc"]["passed"] = False
    with pytest.raises(TrackerError, match="QC"):
        store.approve("PV-001", "Owner", "ok", now=NOW)


def test_publishing_status_transitions(store):
    with pytest.raises(TrackerError):
        store.set_publishing_status("PV-001", "published")  # must be queued first
    store.set_publishing_status("PV-001", "queued", now=NOW)
    store.set_publishing_status("PV-001", "upload_failed", now=NOW)
    store.set_publishing_status("PV-001", "queued", now=NOW)
    store.set_publishing_status("PV-001", "published", now=NOW)
    with pytest.raises(TrackerError):
        store.set_publishing_status("PV-001", "unpublished")


# ---- publishing gate ------------------------------------------------------------------------
def approved_episode(store, tmp_path):
    to_pending_review(store, tmp_path)
    build_package(tmp_path / "review", "PV-001", "pending")
    store.approve("PV-001", "Owner", "Approved in chat", now=NOW)
    move_package("PV-001", tmp_path / "review", "pending", "approved")
    return tmp_path / "review"


def test_happy_path_passes_gate_and_queues(store, tmp_path):
    root = approved_episode(store, tmp_path)
    res = queue_for_publishing(store, "PV-001", controls(), root, NOW)
    assert res.allowed, res.format()
    assert store.get("PV-001")["publishing_status"] == "queued"


def test_default_controls_file_is_paused_and_not_automated():
    c = load_controls(Path(__file__).resolve().parents[1] / "records/publishing_controls.json")
    assert c["master_pause"] is True and c["automated_publishing_enabled"] is False
    assert c["audience_setting_required"] == "not_made_for_kids" and c["first_publish_date"] is None


def test_master_pause_blocks_everything(store, tmp_path):
    root = approved_episode(store, tmp_path)
    res = queue_for_publishing(store, "PV-001", controls(master_pause=True), root, NOW)
    assert not res.allowed and any("master pause" in r for r in res.reasons)
    assert store.get("PV-001")["publishing_status"] == "unpublished"


@pytest.mark.parametrize("status_path,needle", [
    ((), "drafts"),
    (("validated", "storyboarded", "generating", "render_failed"), "failed"),
    (("validated", "storyboarded", "generating", "rendered", "qc_failed"), "failed"),
])
def test_drafts_and_failed_renders_never_publish(store, tmp_path, status_path, needle):
    walk(store, "PV-001", *status_path)
    res = check_publishable(store.get("PV-001"), controls(), tmp_path / "review", NOW)
    assert not res.allowed and any(needle in r for r in res.reasons)


def test_rejected_videos_never_publish(store, tmp_path):
    to_pending_review(store, tmp_path)
    build_package(tmp_path / "review", "PV-001", "pending")
    store.set_status("PV-001", "rejected", now=NOW)
    res = check_publishable(store.get("PV-001"), controls(), tmp_path / "review", NOW)
    assert not res.allowed and any("rejected" in r for r in res.reasons)


def test_pending_review_needs_owner_approval(store, tmp_path):
    to_pending_review(store, tmp_path)
    build_package(tmp_path / "review", "PV-001", "pending")
    res = check_publishable(store.get("PV-001"), controls(), tmp_path / "review", NOW)
    assert not res.allowed and any("approval" in r for r in res.reasons)


def test_approval_without_evidence_is_not_enough(store, tmp_path):
    root = approved_episode(store, tmp_path)
    store.get("PV-001")["approval"]["evidence"] = ""
    res = check_publishable(store.get("PV-001"), controls(), root, NOW)
    assert not res.allowed and any("approval record" in r for r in res.reasons)


def test_missing_or_empty_video_blocks(store, tmp_path):
    root = approved_episode(store, tmp_path)
    store.get("PV-001")["video_file"] = str(tmp_path / "gone.mp4")
    res = check_publishable(store.get("PV-001"), controls(), root, NOW)
    assert not res.allowed and any(".mp4" in r for r in res.reasons)
    store.get("PV-001")["video_file"] = None
    assert not check_publishable(store.get("PV-001"), controls(), root, NOW).allowed


def test_failed_qc_blocks(store, tmp_path):
    root = approved_episode(store, tmp_path)
    store.get("PV-001")["qc"]["passed"] = False
    res = check_publishable(store.get("PV-001"), controls(), root, NOW)
    assert any("quality-control" in r for r in res.reasons)


@pytest.mark.parametrize("item", ["final_mp4", "script", "thumbnail", "title", "description", "captions",
                                  "content_category", "qc_report", "copyright_check", "proposed_publish_date"])
def test_every_one_of_the_ten_review_items_is_required(tmp_path, item):
    build_package(tmp_path, "PV-001", "approved", items_missing=(item,))
    ok, missing = package_status("PV-001", tmp_path, "approved")
    assert not ok and missing == [item]


def test_package_with_empty_file_is_incomplete(tmp_path):
    pkg = build_package(tmp_path, "PV-001", "approved")
    (pkg / "thumb.png").write_bytes(b"")
    assert package_status("PV-001", tmp_path, "approved") == (False, ["thumbnail"])


def test_no_package_at_all(tmp_path):
    assert package_status("PV-404", tmp_path, "pending") == (False, ["manifest.json"])


def test_audience_must_match_the_controls(store, tmp_path):
    root = approved_episode(store, tmp_path)
    store.get("PV-001")["youtube_audience"] = "made_for_kids"
    res = check_publishable(store.get("PV-001"), controls(), root, NOW)
    assert any("must be 'not_made_for_kids'" in r for r in res.reasons)


def test_unknown_episode(tmp_path):
    assert not check_publishable(None, controls(), tmp_path, NOW).allowed


def test_already_published_episode_is_not_queued_again(store, tmp_path):
    root = approved_episode(store, tmp_path)
    queue_for_publishing(store, "PV-001", controls(), root, NOW)
    store.set_publishing_status("PV-001", "published", now=NOW)
    assert not check_publishable(store.get("PV-001"), controls(), root, NOW).allowed


# ---- automation lock ------------------------------------------------------------------------
def test_automation_cannot_be_enabled_before_first_publication():
    with pytest.raises(GateError, match="nothing has been published"):
        enable_automation(controls(), "Owner", "yes automate", NOW)


def test_automation_cannot_be_enabled_inside_seven_days():
    c = record_first_publication(controls(), NOW)
    with pytest.raises(GateError, match="7 days"):
        enable_automation(c, "Owner", "yes automate", NOW + timedelta(days=6, hours=23))


def test_automation_needs_owner_name_and_evidence():
    c = record_first_publication(controls(), NOW)
    with pytest.raises(GateError):
        enable_automation(c, "", "yes", NOW + timedelta(days=8))
    with pytest.raises(GateError):
        enable_automation(c, "Owner", " ", NOW + timedelta(days=8))


def test_automation_after_phase_with_authorisation(store, tmp_path):
    c = record_first_publication(controls(), NOW)
    later = NOW + timedelta(days=8)
    c = enable_automation(c, "Owner", "Owner: 'turn on automation'", later)
    assert automation_active(c, later)
    assert not automation_active(c, NOW + timedelta(days=3))  # still inside phase if clock were earlier


def test_flag_alone_never_activates_automation():
    c = controls(automated_publishing_enabled=True, first_publish_date=(NOW - timedelta(days=30)).isoformat())
    assert not automation_active(c, NOW)  # no owner authorisation record
    assert not automation_active(controls(), NOW)


def test_automation_still_requires_passed_qc_package_and_audience(store, tmp_path):
    to_pending_review(store, tmp_path)  # qc_passed -> pending_review (no approval)
    build_package(tmp_path / "review", "PV-001", "pending")
    c = record_first_publication(controls(), NOW - timedelta(days=30))
    c = enable_automation(c, "Owner", "automate", NOW)
    rec = store.get("PV-001")
    rec["production_status"] = "qc_passed"
    assert check_publishable(rec, c, tmp_path / "review", NOW).allowed
    rec["qc"]["passed"] = False
    assert not check_publishable(rec, c, tmp_path / "review", NOW).allowed
    rec["qc"]["passed"] = True
    rec["production_status"] = "rejected"
    assert not check_publishable(rec, c, tmp_path / "review", NOW).allowed


def test_init_review_package_is_incomplete_until_real_assets_exist(ep1, bible, locations, rules, tmp_path):
    pkg = init_review_package(ep1, bible, locations, rules["category_labels"], tmp_path)
    assert (pkg / "script.md").is_file() and (pkg / "captions.srt").is_file() and (pkg / "manifest.json").is_file()
    ok, missing = package_status("PV-001", tmp_path, "pending")
    assert not ok and {"final_mp4", "thumbnail", "qc_report", "copyright_check"} <= set(missing)
