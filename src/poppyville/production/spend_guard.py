"""Spending guard (WORKING): nothing that could cost money runs unless the owner's switches allow it.

ElevenLabs: before every use, the account is checked through its read-only subscription endpoint. Use is refused
when the plan is not the free tier (so a paid plan is never drawn on by accident), when credits would run low, when
overage is possible, or when the audio is meant for a published video (the free plan has no commercial licence).
The decision and its reasons are written to records/spend-guard-log.json so every check is auditable.
"""
from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

SUBSCRIPTION_URL = "https://api.elevenlabs.io/v1/user/subscription"
Fetch = Callable[[], dict[str, Any]]


class SpendBlocked(RuntimeError):
    pass


@dataclass
class GuardResult:
    allowed: bool
    service: str
    purpose: str
    reasons: list[str] = field(default_factory=list)
    credits_left: int | None = None

    def raise_if_blocked(self) -> None:
        if not self.allowed:
            raise SpendBlocked(f"{self.service} blocked for {self.purpose}: " + "; ".join(self.reasons))


def load_policy(root: Path) -> dict[str, Any]:
    p = root / "config" / "paid-services.json"
    if not p.is_file():  # missing policy = most restrictive
        return {"allow_paid_plans": False, "elevenlabs": {"enabled_for": [], "require_tier": "free"}}
    return json.loads(p.read_text(encoding="utf-8"))


def elevenlabs_fetch(api_key: str | None = None, timeout: int = 20) -> dict[str, Any]:
    key = api_key or os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise SpendBlocked("ELEVENLABS_API_KEY is not set (put it in .env on your laptop; never commit it)")
    req = urllib.request.Request(SUBSCRIPTION_URL, headers={"xi-api-key": key, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:  # read-only; costs nothing
        return json.loads(r.read().decode())


def check_elevenlabs(policy: dict[str, Any], purpose: str, chars_needed: int, fetch: Fetch) -> GuardResult:
    cfg = policy.get("elevenlabs", {})
    res = GuardResult(False, "elevenlabs", purpose)
    if purpose not in cfg.get("enabled_for", []):
        res.reasons.append(f"policy allows ElevenLabs only for: {', '.join(cfg.get('enabled_for', [])) or 'nothing'}")
    if purpose == "publish" and not cfg.get("commercial_licence_confirmed"):
        res.reasons.append("no commercial licence: free-plan audio cannot be used in a published or monetised video")
    try:
        sub = fetch()
    except Exception as exc:  # noqa: BLE001 - any failure to verify = do not spend
        res.reasons.append(f"could not verify the account: {exc}")
        return res
    tier = str(sub.get("tier", "unknown")).lower()
    if tier != cfg.get("require_tier", "free") and not policy.get("allow_paid_plans", False):
        res.reasons.append(f"account tier is '{tier}', not free; paid plans are switched off by the owner")
    left = int(sub.get("character_limit", 0)) - int(sub.get("character_count", 0))
    res.credits_left = left
    if left - chars_needed < int(cfg.get("min_credits_left", 1000)):
        res.reasons.append(f"only {left} credits left; this needs {chars_needed} and {cfg.get('min_credits_left', 1000)} are kept in reserve")
    if sub.get("can_extend_character_limit") and int(sub.get("max_character_limit_extension") or 0) > 0:
        res.reasons.append("account can go into paid overage; switch overage off in ElevenLabs first")
    res.allowed = not res.reasons
    return res


def log_decision(root: Path, res: GuardResult) -> None:
    p = root / "records" / "spend-guard-log.json"
    data = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"events": []}
    data["events"].append({"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "service": res.service,
                           "purpose": res.purpose, "allowed": res.allowed, "reasons": res.reasons,
                           "credits_left": res.credits_left})
    data["events"] = data["events"][-500:]
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2), encoding="utf-8")
