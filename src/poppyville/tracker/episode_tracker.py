"""Episode tracker: the story database plus an append-only status log.

WORKING - covered by tests/test_tracker.py. Production status moves only along allowed transitions; every
move is logged. Approval can only be recorded for an episode that is 'pending_review' with QC passed, and
needs a named approver and the evidence (the owner's approval message).
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..io_utils import load_json, save_json
from ..story_generator.novelty import fingerprint

STATUSES = [
    "idea", "scripted", "validated", "storyboarded", "generating", "render_failed", "rendered", "qc_failed",
    "qc_passed", "pending_review", "changes_requested", "approved", "rejected", "abandoned",
]
TRANSITIONS: dict[str, list[str]] = {
    "idea": ["scripted", "abandoned"],
    "scripted": ["validated", "abandoned"],
    "validated": ["storyboarded", "scripted", "abandoned"],
    "storyboarded": ["generating", "scripted", "abandoned"],
    "generating": ["rendered", "render_failed"],
    "render_failed": ["generating", "abandoned"],
    "rendered": ["qc_passed", "qc_failed"],
    "qc_failed": ["generating", "abandoned"],
    "qc_passed": ["pending_review"],
    "pending_review": ["approved", "rejected", "changes_requested"],
    "changes_requested": ["scripted", "storyboarded", "generating", "abandoned"],
    "approved": ["pending_review", "rejected"],
    "rejected": ["abandoned"],
    "abandoned": [],
}
PUBLISHING_STATUSES = ["unpublished", "queued", "published", "upload_failed"]
PUBLISHING_TRANSITIONS = {
    "unpublished": ["queued"],
    "queued": ["unpublished", "published", "upload_failed"],
    "upload_failed": ["queued", "unpublished"],
    "published": [],
}


class TrackerError(Exception):
    pass


def _iso(now: datetime | None) -> str:
    return (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")


class EpisodeStore:
    def __init__(self, history_path: str | Path, log_path: str | Path):
        self.history_path = Path(history_path)
        self.log_path = Path(log_path)
        self.data: dict[str, Any] = {"version": 1, "episodes": []}
        if self.history_path.exists():
            self.data = load_json(self.history_path)

    # ---- persistence ---------------------------------------------------------------
    def save(self) -> None:
        save_json(self.history_path, self.data)

    def _log(self, event: dict[str, Any]) -> None:
        log = load_json(self.log_path) if self.log_path.exists() else {"description": "status log", "events": []}
        log["events"].append(event)
        save_json(self.log_path, log)

    # ---- queries ---------------------------------------------------------------------
    @property
    def episodes(self) -> list[dict[str, Any]]:
        return self.data["episodes"]

    def get(self, episode_id: str) -> dict[str, Any]:
        for e in self.episodes:
            if e["episode_id"] == episode_id:
                return e
        raise TrackerError(f"unknown episode {episode_id}")

    def exists(self, episode_id: str) -> bool:
        return any(e["episode_id"] == episode_id for e in self.episodes)

    def summary(self) -> dict[str, Any]:
        by_status: dict[str, int] = {}
        by_cat: dict[str, int] = {}
        for e in self.episodes:
            by_status[e["production_status"]] = by_status.get(e["production_status"], 0) + 1
            by_cat[e["category"]] = by_cat.get(e["category"], 0) + 1
        return {"episodes": len(self.episodes), "by_production_status": by_status, "by_category": by_cat,
                "published": sum(1 for e in self.episodes if e["publishing_status"] == "published")}

    # ---- mutations -------------------------------------------------------------------
    def register_episode(self, ep: dict[str, Any], script_file: str, now: datetime | None = None,
                         save: bool = True) -> dict[str, Any]:
        if self.exists(ep["episode_id"]):
            raise TrackerError(f"{ep['episode_id']} is already registered")
        rec = fingerprint(ep)
        rec.update({
            "slug": ep.get("slug"),
            "summary": ep.get("summary", ""),
            "script_file": script_file,
            "duration_seconds": ep.get("duration_seconds"),
            "production_status": "scripted",
            "publishing_status": "unpublished",
            "publication_date": None,
            "youtube_audience": "not_made_for_kids",
            "video_file": None,
            "qc": {"passed": None, "report": None, "at": None},
            "approval": None,
            "created_at": _iso(now),
        })
        self.episodes.append(rec)
        self._log({"episode_id": rec["episode_id"], "from": None, "to": "scripted", "at": _iso(now), "note": "registered"})
        if save:
            self.save()
        return rec

    def set_status(self, episode_id: str, status: str, note: str = "", now: datetime | None = None,
                   save: bool = True) -> dict[str, Any]:
        rec = self.get(episode_id)
        if status not in STATUSES:
            raise TrackerError(f"unknown status '{status}'")
        cur = rec["production_status"]
        if status not in TRANSITIONS[cur]:
            raise TrackerError(f"illegal transition {cur} -> {status} (allowed: {', '.join(TRANSITIONS[cur]) or 'none'})")
        if status == "approved":
            raise TrackerError("use approve() to approve an episode (it records who approved and why)")
        rec["production_status"] = status
        self._log({"episode_id": episode_id, "from": cur, "to": status, "at": _iso(now), "note": note})
        if save:
            self.save()
        return rec

    def attach_video(self, episode_id: str, video_path: str | Path, save: bool = True) -> dict[str, Any]:
        rec = self.get(episode_id)
        p = Path(video_path)
        if not p.is_file() or p.stat().st_size == 0:
            raise TrackerError(f"{p} is not an existing, non-empty file; no video is recorded unless a real file exists")
        if p.suffix.lower() != ".mp4":
            raise TrackerError("video must be an .mp4 file")
        if "animatic" in p.name.lower() or "animatics" in {part.lower() for part in p.parts}:
            raise TrackerError("an animatic is a timing draft, not an episode; it can never be recorded as the video")
        if "techtest" in p.name.lower() or "tech-tests" in {part.lower() for part in p.parts}:
            raise TrackerError("a tech test uses placeholder art; it can never be recorded as the episode video")
        rec["video_file"] = str(p.resolve())
        if save:
            self.save()
        return rec

    def set_qc(self, episode_id: str, passed: bool, report: str | None = None, now: datetime | None = None,
               save: bool = True) -> dict[str, Any]:
        rec = self.get(episode_id)
        rec["qc"] = {"passed": bool(passed), "report": report, "at": _iso(now)}
        if save:
            self.save()
        return rec

    def approve(self, episode_id: str, approved_by: str, evidence: str, now: datetime | None = None,
                save: bool = True) -> dict[str, Any]:
        """Record OWNER approval. Only call after the owner has explicitly approved this episode in chat."""
        rec = self.get(episode_id)
        if rec["production_status"] != "pending_review":
            raise TrackerError(f"{episode_id} is '{rec['production_status']}', not 'pending_review'")
        if rec["qc"].get("passed") is not True:
            raise TrackerError("QC has not passed; cannot approve")
        if not approved_by.strip() or not evidence.strip():
            raise TrackerError("approval needs the approver's name and the evidence (the owner's approval message)")
        rec["production_status"] = "approved"
        rec["approval"] = {"approved_by": approved_by.strip(), "evidence": evidence.strip(), "approved_at": _iso(now)}
        self._log({"episode_id": episode_id, "from": "pending_review", "to": "approved", "at": _iso(now),
                   "note": f"approved by {approved_by.strip()}"})
        if save:
            self.save()
        return rec

    def set_publishing_status(self, episode_id: str, status: str, note: str = "", now: datetime | None = None,
                              save: bool = True) -> dict[str, Any]:
        rec = self.get(episode_id)
        cur = rec["publishing_status"]
        if status not in PUBLISHING_STATUSES or status not in PUBLISHING_TRANSITIONS[cur]:
            raise TrackerError(f"illegal publishing transition {cur} -> {status}")
        rec["publishing_status"] = status
        if status == "published":
            rec["publication_date"] = _iso(now)
        self._log({"episode_id": episode_id, "kind": "publishing", "from": cur, "to": status, "at": _iso(now), "note": note})
        if save:
            self.save()
        return rec
