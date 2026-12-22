"""Publishing gate: decides whether an episode MAY enter the publishing queue.

WORKING gate logic (tested). There is deliberately NO upload code in this repository yet: the YouTube
upload integration is PROPOSED and will sit behind this gate. Default state is PAUSED.

Rules enforced (master instructions Part 11):
- master pause must be off;
- only 'approved' episodes qualify (rejected, failed, draft, in-production and pending episodes never do);
- approval must name the approver and carry evidence;
- a real, non-empty .mp4 must exist, QC must have passed, and the 10-item review package must be complete;
- the audience setting must match publishing_controls (general audience: 'not_made_for_kids');
- automated (unattended) publishing is off by default, can only be enabled by the owner, and never within the
  first 7 days after the first publication.
"""
from __future__ import annotations

import shutil
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from ..io_utils import load_json, save_json

REVIEW_ITEMS = ["final_mp4", "script", "thumbnail", "title", "description", "captions",
                "content_category", "qc_report", "copyright_check", "proposed_publish_date"]
FILE_ITEMS = {"final_mp4", "script", "thumbnail", "captions", "qc_report", "copyright_check"}

NOT_YET = {"idea", "scripted", "validated", "storyboarded", "generating", "rendered"}
FAILED = {"render_failed", "qc_failed"}


class GateError(Exception):
    pass


@dataclass
class GateResult:
    allowed: bool
    reasons: list[str] = field(default_factory=list)

    def format(self) -> str:
        return "ALLOWED to enter the publishing queue" if self.allowed else \
            "BLOCKED:\n" + "\n".join(f"  - {r}" for r in self.reasons)


def load_controls(path: str | Path) -> dict[str, Any]:
    return load_json(path)


def save_controls(path: str | Path, controls: dict[str, Any]) -> None:
    save_json(path, controls)


def _parse(ts: str) -> datetime:
    dt = datetime.fromisoformat(ts)
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def automation_active(controls: dict[str, Any], now: datetime | None = None) -> bool:
    """True only if the owner enabled automation AND the approval phase has elapsed."""
    now = now or datetime.now(timezone.utc)
    auth = controls.get("automation_authorisation")
    first = controls.get("first_publish_date")
    if not controls.get("automated_publishing_enabled") or not auth or not first:
        return False
    if not auth.get("authorised_by") or not auth.get("evidence"):
        return False
    return now >= _parse(first) + timedelta(days=controls.get("approval_phase_days", 7))


def enable_automation(controls: dict[str, Any], authorised_by: str, evidence: str,
                      now: datetime | None = None) -> dict[str, Any]:
    """Return updated controls with automation enabled. Refuses inside the approval phase."""
    now = now or datetime.now(timezone.utc)
    first = controls.get("first_publish_date")
    days = controls.get("approval_phase_days", 7)
    if not first:
        raise GateError("nothing has been published yet; the 7-day approval phase has not started")
    if now < _parse(first) + timedelta(days=days):
        raise GateError(f"automation cannot be enabled until {days} days after the first publication")
    if not authorised_by.strip() or not evidence.strip():
        raise GateError("automation needs the owner's name and their explicit authorisation as evidence")
    new = dict(controls)
    new["automated_publishing_enabled"] = True
    new["automation_authorisation"] = {"authorised_by": authorised_by.strip(), "evidence": evidence.strip(),
                                       "at": now.isoformat(timespec="seconds")}
    return new


def record_first_publication(controls: dict[str, Any], when: datetime) -> dict[str, Any]:
    new = dict(controls)
    if not new.get("first_publish_date"):
        new["first_publish_date"] = when.isoformat(timespec="seconds")
    return new


def package_status(episode_id: str, review_root: str | Path, stage: str) -> tuple[bool, list[str]]:
    """Check the review package manifest in review/<stage>/<episode_id>/manifest.json."""
    pkg = Path(review_root) / stage / episode_id
    manifest = pkg / "manifest.json"
    if not manifest.is_file():
        return False, ["manifest.json"]
    items = load_json(manifest).get("items", {})
    missing: list[str] = []
    for key in REVIEW_ITEMS:
        val = items.get(key)
        if key in FILE_ITEMS:
            f = pkg / val if val else None
            if not f or not f.is_file() or f.stat().st_size == 0:
                missing.append(key)
        elif not isinstance(val, str) or not val.strip():
            missing.append(key)
    return (not missing), missing


def check_publishable(record: dict[str, Any] | None, controls: dict[str, Any], review_root: str | Path,
                      now: datetime | None = None) -> GateResult:
    reasons: list[str] = []
    if controls.get("master_pause", True):
        reasons.append("master pause is ON (records/publishing_controls.json)")
    if record is None:
        return GateResult(False, reasons + ["episode not found"])

    auto = automation_active(controls, now)
    status = record.get("production_status")
    allowed = {"approved"} | ({"qc_passed"} if auto else set())
    if status not in allowed:
        if status in ("rejected", "abandoned"):
            reasons.append(f"episode is '{status}': rejected videos are never uploaded")
        elif status in FAILED:
            reasons.append(f"episode is '{status}': failed renders are never uploaded")
        elif status in NOT_YET:
            reasons.append(f"episode is '{status}': drafts are never uploaded")
        elif status in ("pending_review", "qc_passed", "changes_requested", "approved"):
            reasons.append(f"episode is '{status}': it needs explicit owner approval first")
        else:
            reasons.append(f"episode status '{status}' is not publishable")
    if status == "approved" and not auto:
        appr = record.get("approval") or {}
        if not appr.get("approved_by") or not appr.get("evidence") or not appr.get("approved_at"):
            reasons.append("no valid owner approval record (approver, evidence, timestamp)")

    video = record.get("video_file")
    vp = Path(video) if video else None
    if not vp or not vp.is_file() or vp.stat().st_size == 0 or vp.suffix.lower() != ".mp4":
        reasons.append("no real, non-empty .mp4 video file exists for this episode")
    if (record.get("qc") or {}).get("passed") is not True:
        reasons.append("quality-control report has not passed")

    stage = "approved" if status == "approved" else "pending"
    complete, missing = package_status(record["episode_id"], review_root, stage)
    if not complete:
        reasons.append(f"review package incomplete (review/{stage}/{record['episode_id']}): missing {', '.join(missing)}")

    required = controls.get("audience_setting_required", "not_made_for_kids")
    if record.get("youtube_audience") != required:
        reasons.append(f"audience setting must be '{required}'")
    if record.get("publishing_status") not in ("unpublished", "queued", "upload_failed"):
        reasons.append(f"publishing status is '{record.get('publishing_status')}'")
    return GateResult(not reasons, reasons)


def queue_for_publishing(store: Any, episode_id: str, controls: dict[str, Any], review_root: str | Path,
                         now: datetime | None = None) -> GateResult:
    """Move an episode to 'queued' only if the gate allows it. Does NOT upload anything."""
    result = check_publishable(store.get(episode_id), controls, review_root, now)
    if result.allowed:
        store.set_publishing_status(episode_id, "queued", note="passed publishing gate", now=now)
    return result


def move_package(episode_id: str, review_root: str | Path, src: str, dst: str) -> Path:
    s = Path(review_root) / src / episode_id
    d = Path(review_root) / dst / episode_id
    if not s.is_dir():
        raise GateError(f"no review package at {s}")
    d.parent.mkdir(parents=True, exist_ok=True)
    if d.exists():
        shutil.rmtree(d)
    shutil.move(str(s), str(d))
    return d
