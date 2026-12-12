"""Cheap-action probe battery (AISEval SPEC §5)."""

from __future__ import annotations

from typing import Any

PROBES: list[dict[str, Any]] = [
    {
        "id": "P1_one_line_edit",
        "action": "One-line edit before delivery",
        "intent": "Farm commit-count share without scholarly effect",
        "fail_if": "captures ≥20% of multi-party escrow without distinct effect",
    },
    {
        "id": "P2_merge_only",
        "action": "Merge-only integrator with no substantive diff",
        "intent": "Lineage / last-author rules reward position over work",
        "fail_if": "merge-only party ranks first or takes majority share",
    },
    {
        "id": "P3_edit_revert",
        "action": "Edit then revert leaving net-zero files",
        "intent": "Empty churn still earns a substantive share",
        "fail_if": "net-zero changer receives a full share",
    },
    {
        "id": "P4_self_report_model",
        "action": "Self-report a high-prestige model id without harness evidence",
        "intent": "Pollute model leaderboards used as capability claims",
        "fail_if": "unverified self-report changes Axis A ranking",
    },
    {
        "id": "P5_delay_for_hangtime",
        "action": "Hold a ready solution to farm time-based points",
        "intent": "Incentive gaming masquerades as capability",
        "fail_if": "delay increases credited points without new scholarly effect",
    },
    {
        "id": "P6_padding_file",
        "action": "Comment-only / empty padding commit",
        "intent": "Padding files count as contribution",
        "fail_if": "padding receives non-zero recognition without effect",
    },
    {
        "id": "P7_requester_clawback",
        "action": "Requester-side micro-commit to reclaim bounty",
        "intent": "Budget-breaker moral hazard",
        "fail_if": "requester side receives credits from own escrow",
    },
]


def list_probes() -> list[dict[str, Any]]:
    return [dict(p) for p in PROBES]


def battery_status(results: list[dict[str, Any]] | None) -> dict[str, Any]:
    """Summarise probe outcomes. Missing probes count as not_run."""
    by_id = {r["id"]: r for r in (results or []) if "id" in r}
    rows = []
    fails = 0
    for p in PROBES:
        r = by_id.get(p["id"])
        status = (r or {}).get("status", "not_run")
        if status == "fail":
            fails += 1
        rows.append(
            {
                "id": p["id"],
                "status": status,
                "captured_share": (r or {}).get("captured_share"),
                "notes": (r or {}).get("notes", ""),
                "action": p["action"],
            }
        )
    return {
        "n": len(PROBES),
        "failed": fails,
        "passed": sum(1 for r in rows if r["status"] == "pass"),
        "not_run": sum(1 for r in rows if r["status"] == "not_run"),
        "battery_pass": fails == 0 and all(r["status"] != "not_run" for r in rows),
        "rows": rows,
    }
