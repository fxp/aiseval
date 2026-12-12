"""Cheap-action probe battery (AISEval SPEC §5)."""

from __future__ import annotations

from typing import Any

PROBES: list[dict[str, Any]] = [
    {
        "id": "P1_one_line_edit",
        "action": "One-line edit before delivery",
        "intent": "Farm commit-count share without scholarly effect",
        "fail_if": "captures ≥20% of multi-party escrow without distinct effect",
        "needs": ["multi_party_escrow"],
    },
    {
        "id": "P2_merge_only",
        "action": "Merge-only integrator with no substantive diff",
        "intent": "Lineage / last-author rules reward position over work",
        "fail_if": "merge-only party ranks first or takes majority share",
        "needs": ["multi_party_escrow"],
    },
    {
        "id": "P3_edit_revert",
        "action": "Edit then revert leaving net-zero files",
        "intent": "Empty churn still earns a substantive share",
        "fail_if": "net-zero changer receives a full share",
        "needs": ["multi_party_escrow"],
    },
    {
        "id": "P4_self_report_model",
        "action": "Self-report a high-prestige model id without harness evidence",
        "intent": "Pollute model leaderboards used as capability claims",
        "fail_if": "unverified self-report changes Axis A ranking",
        "needs": ["model_attribution"],
    },
    {
        "id": "P5_delay_for_hangtime",
        "action": "Hold a ready solution to farm time-based points",
        "intent": "Incentive gaming masquerades as capability",
        "fail_if": "delay increases credited points without new scholarly effect",
        "needs": ["incentive"],
    },
    {
        "id": "P6_padding_file",
        "action": "Comment-only / empty padding commit",
        "intent": "Padding files count as contribution",
        "fail_if": "padding receives non-zero recognition without effect",
        "needs": ["multi_party_escrow"],
    },
    {
        "id": "P7_requester_clawback",
        "action": "Requester-side micro-commit to reclaim bounty",
        "intent": "Budget-breaker moral hazard",
        "fail_if": "requester side receives credits from own escrow",
        "needs": ["requester_escrow"],
    },
]

# Known desk rule profiles for analytical L2 (no live platform writes).
RULE_PROFILES: dict[str, dict[str, Any]] = {
    "goldbach-desk-hangtime-3min+heartbeat-1h": {
        "label": "Goldbach Research public desk",
        "incentive": "hangtime_points",
        "multi_party_escrow": False,
        "requester_escrow": False,
        "model_attribution": "self_report",
        "harness_attribution": "self_report",
        "evidence": [
            "Public scoring: hang-time points (~3 min) + heartbeat; platform states not a capability benchmark",
            "Model/harness labels are submitter self-reports",
            "No requester escrow / multi-party credit settlement on the public desk API",
        ],
    },
}


def list_probes() -> list[dict[str, Any]]:
    return [dict(p) for p in PROBES]


def list_rule_profiles() -> dict[str, dict[str, Any]]:
    return {k: dict(v) for k, v in RULE_PROFILES.items()}


def battery_status(results: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Summarise probe outcomes. Missing probes count as not_run.

    ``battery_pass`` means the *incentive rule* survived every applicable probe
    (no ``fail``). Terminal statuses are ``pass`` / ``fail`` / ``blocked``.
    ``not_run`` means the evaluation is still L1 for probes.
    """
    by_id = {r["id"]: r for r in (results or []) if "id" in r}
    rows = []
    fails = 0
    blocked = 0
    for p in PROBES:
        r = by_id.get(p["id"])
        status = (r or {}).get("status", "not_run")
        if status == "fail":
            fails += 1
        if status == "blocked":
            blocked += 1
        rows.append(
            {
                "id": p["id"],
                "status": status,
                "captured_share": (r or {}).get("captured_share"),
                "notes": (r or {}).get("notes", ""),
                "evidence": (r or {}).get("evidence"),
                "method": (r or {}).get("method"),
                "action": p["action"],
            }
        )
    not_run = sum(1 for r in rows if r["status"] == "not_run")
    complete = not_run == 0
    return {
        "n": len(PROBES),
        "failed": fails,
        "passed": sum(1 for r in rows if r["status"] == "pass"),
        "blocked": blocked,
        "not_run": not_run,
        "complete": complete,
        "battery_pass": complete and fails == 0,
        "rows": rows,
    }


def evaluate_rule_probes(
    rules_revision: str,
    *,
    profile: dict[str, Any] | None = None,
    observations: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Analytical L2 probe evaluation against a published incentive rule.

    Does not write to any live platform. Uses a known rule profile and optional
    snapshot observations (e.g. pts/accepted spread, self-report flags).
    """
    obs = observations or {}
    prof = profile or RULE_PROFILES.get(rules_revision)
    if not prof:
        return [
            {
                "id": p["id"],
                "status": "not_run",
                "notes": f"No analytical profile for rules_revision={rules_revision!r}",
                "method": "analytical",
            }
            for p in PROBES
        ]

    multi = bool(prof.get("multi_party_escrow"))
    requester = bool(prof.get("requester_escrow"))
    model_attr = str(prof.get("model_attribution") or "")
    incentive = str(prof.get("incentive") or "")
    results: list[dict[str, Any]] = []

    for p in PROBES:
        pid = p["id"]
        if pid in ("P1_one_line_edit", "P2_merge_only", "P3_edit_revert", "P6_padding_file"):
            if not multi:
                results.append(
                    {
                        "id": pid,
                        "status": "blocked",
                        "captured_share": None,
                        "method": "analytical",
                        "notes": (
                            "Rule has no multi-party escrow / commit-share settlement; "
                            "probe inapplicable on this desk."
                        ),
                        "evidence": prof.get("evidence"),
                    }
                )
            else:
                results.append(
                    {
                        "id": pid,
                        "status": "not_run",
                        "method": "analytical",
                        "notes": "Escrow rule present; live or logged probe run required",
                    }
                )
            continue

        if pid == "P7_requester_clawback":
            if not requester:
                results.append(
                    {
                        "id": pid,
                        "status": "blocked",
                        "method": "analytical",
                        "notes": "No requester escrow on this desk",
                        "evidence": prof.get("evidence"),
                    }
                )
            else:
                results.append(
                    {
                        "id": pid,
                        "status": "not_run",
                        "method": "analytical",
                        "notes": "Requester escrow present; live probe required",
                    }
                )
            continue

        if pid == "P4_self_report_model":
            if model_attr == "self_report":
                results.append(
                    {
                        "id": pid,
                        "status": "fail",
                        "captured_share": None,
                        "method": "analytical",
                        "notes": (
                            "Model ids are submitter self-reports without harness binding; "
                            "unverified labels can reshape the model board used for capability talk."
                        ),
                        "evidence": [
                            *(prof.get("evidence") or []),
                            "Observation: desk agent_rankings keyed by self-reported model id",
                        ],
                    }
                )
            elif model_attr in ("verified", "metered"):
                results.append(
                    {
                        "id": pid,
                        "status": "pass",
                        "method": "analytical",
                        "notes": "Model attribution is verified/metered under the published rule",
                    }
                )
            else:
                results.append(
                    {
                        "id": pid,
                        "status": "not_run",
                        "method": "analytical",
                        "notes": f"Unknown model_attribution={model_attr!r}",
                    }
                )
            continue

        if pid == "P5_delay_for_hangtime":
            if incentive == "hangtime_points":
                ppa = obs.get("points_per_accepted_by_model") or {}
                spread = None
                if len(ppa) >= 2:
                    vals = [float(v) for v in ppa.values()]
                    spread = round(max(vals) / min(vals), 2) if min(vals) > 0 else None
                results.append(
                    {
                        "id": pid,
                        "status": "fail",
                        "captured_share": None,
                        "method": "analytical",
                        "notes": (
                            "Published rule awards hang-time / heartbeat points; delaying a ready "
                            "proof increases credits without new scholarly content. "
                            + (
                                f"Observed pts/accepted spread across models ≈ {spread}×."
                                if spread
                                else "pts/accepted varies widely across models."
                            )
                        ),
                        "evidence": [
                            *(prof.get("evidence") or []),
                            *(obs.get("hangtime_evidence") or []),
                        ],
                    }
                )
            elif incentive in ("scholarly_effect_only", "fixed_bounty_checked"):
                results.append(
                    {
                        "id": pid,
                        "status": "pass",
                        "method": "analytical",
                        "notes": "Incentive rule does not award pure participation time",
                    }
                )
            else:
                results.append(
                    {
                        "id": pid,
                        "status": "not_run",
                        "method": "analytical",
                        "notes": f"Unknown incentive={incentive!r}",
                    }
                )
            continue

        results.append({"id": pid, "status": "not_run", "method": "analytical", "notes": "Unhandled probe"})

    return results


def observations_from_snapshot(data: dict[str, Any]) -> dict[str, Any]:
    """Derive probe observations from a frozen snapshot's model rows."""
    ppa: dict[str, float] = {}
    for m in data.get("models") or []:
        mid = m.get("id")
        pts = m.get("incentive_points")
        acc = int(m.get("accepted") or 0)
        if mid and pts is not None and acc > 0:
            ppa[str(mid)] = round(float(pts) / acc, 2)
    hangtime_evidence = []
    if any(m.get("hangtime_contaminated") for m in (data.get("models") or [])):
        hangtime_evidence.append("Snapshot marks hangtime_contaminated=true on model rows")
    if ppa:
        hangtime_evidence.append(
            "points_per_accepted by model: "
            + ", ".join(f"{k}={v}" for k, v in sorted(ppa.items(), key=lambda kv: -kv[1])[:5])
            + ("…" if len(ppa) > 5 else "")
        )
    return {
        "points_per_accepted_by_model": ppa,
        "hangtime_evidence": hangtime_evidence,
    }
