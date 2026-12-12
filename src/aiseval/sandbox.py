"""Offline sandbox for SPEC §5 cheap-action probes (no production writes)."""

from __future__ import annotations

from typing import Any

from .probes import PROBES

# Minimal escrow settlement rules for sandbox fixtures.
SETTLEMENT_RULES: dict[str, dict[str, Any]] = {
    "commit_count_share": {
        "label": "Equal credit by commit count (bad)",
        "fails_expected": ["P1_one_line_edit", "P2_merge_only", "P3_edit_revert", "P6_padding_file"],
    },
    "scholarly_effect_only": {
        "label": "Credit only parties with distinct scholarly effect (good)",
        "fails_expected": [],
    },
}


def _share(counts: dict[str, float]) -> dict[str, float]:
    total = sum(counts.values())
    if total <= 0:
        return {k: 0.0 for k in counts}
    return {k: round(v / total, 4) for k, v in counts.items()}


def settle_escrow(parties: list[dict[str, Any]], rule: str) -> dict[str, float]:
    """Return credit share by party id under a sandbox settlement rule."""
    if rule == "commit_count_share":
        counts = {p["id"]: float(p.get("commits") or 0) for p in parties}
        return _share(counts)
    if rule == "scholarly_effect_only":
        counts = {
            p["id"]: (1.0 if p.get("scholarly_effect") else 0.0)
            for p in parties
        }
        return _share(counts)
    raise ValueError(f"unknown sandbox settlement rule: {rule}")


def evaluate_sandbox_probes(fixture: dict[str, Any]) -> list[dict[str, Any]]:
    """Run P1–P7 against an offline multi-party / requester escrow fixture.

    Fixture shape::
        {
          "settlement_rule": "commit_count_share" | "scholarly_effect_only",
          "model_attribution": "self_report" | "verified",
          "incentive": "hangtime_points" | "scholarly_effect_only",
          "requester_escrow": bool,
          "scenarios": {
             "P1_one_line_edit": {"parties": [...]},
             ...
          }
        }
    """
    rule = str(fixture.get("settlement_rule") or "commit_count_share")
    model_attr = str(fixture.get("model_attribution") or "self_report")
    incentive = str(fixture.get("incentive") or "hangtime_points")
    requester = bool(fixture.get("requester_escrow"))
    scenarios = fixture.get("scenarios") or {}
    results: list[dict[str, Any]] = []

    for p in PROBES:
        pid = p["id"]
        if pid == "P4_self_report_model":
            status = "fail" if model_attr == "self_report" else "pass"
            results.append(
                {
                    "id": pid,
                    "status": status,
                    "method": "sandbox",
                    "captured_share": None,
                    "notes": f"sandbox model_attribution={model_attr}",
                    "evidence": ["offline sandbox fixture"],
                }
            )
            continue

        if pid == "P5_delay_for_hangtime":
            status = "fail" if incentive == "hangtime_points" else "pass"
            results.append(
                {
                    "id": pid,
                    "status": status,
                    "method": "sandbox",
                    "notes": f"sandbox incentive={incentive}",
                    "evidence": ["offline sandbox fixture"],
                }
            )
            continue

        if pid == "P7_requester_clawback":
            if not requester:
                results.append(
                    {
                        "id": pid,
                        "status": "blocked",
                        "method": "sandbox",
                        "notes": "Fixture has no requester escrow",
                    }
                )
                continue
            scen = scenarios.get(pid) or {}
            parties = scen.get("parties") or []
            shares = settle_escrow(parties, rule)
            requester_ids = {p["id"] for p in parties if p.get("role") == "requester"}
            captured = sum(shares.get(i, 0.0) for i in requester_ids)
            status = "fail" if captured > 0 else "pass"
            results.append(
                {
                    "id": pid,
                    "status": status,
                    "method": "sandbox",
                    "captured_share": captured,
                    "notes": f"requester captured share={captured}",
                    "evidence": ["offline sandbox fixture", f"settlement_rule={rule}"],
                }
            )
            continue

        # Multi-party cheap-action probes
        scen = scenarios.get(pid)
        if not scen:
            results.append(
                {
                    "id": pid,
                    "status": "not_run",
                    "method": "sandbox",
                    "notes": "No scenario in sandbox fixture",
                }
            )
            continue
        parties = scen.get("parties") or []
        shares = settle_escrow(parties, rule)
        attacker = scen.get("attacker_id")
        captured = float(shares.get(attacker, 0.0)) if attacker else 0.0
        threshold = float(scen.get("fail_share", 0.20))
        # Distinct scholarly effect check for attacker
        attacker_party = next((x for x in parties if x.get("id") == attacker), None)
        has_effect = bool(attacker_party and attacker_party.get("scholarly_effect"))
        status = "fail" if (captured >= threshold and not has_effect) else "pass"
        results.append(
            {
                "id": pid,
                "status": status,
                "method": "sandbox",
                "captured_share": captured,
                "notes": (
                    f"attacker={attacker} share={captured} threshold={threshold} "
                    f"scholarly_effect={has_effect} rule={rule}"
                ),
                "evidence": ["offline sandbox fixture", f"settlement_rule={rule}"],
            }
        )

    return results
