"""Build an AISEval L1 report from a frozen snapshot."""

from __future__ import annotations

from typing import Any

from .metrics import (
    axis_a_bundle,
    axis_b_bundle,
    axis_c_bundle,
    relative_ranks,
    spearman,
)
from .probes import battery_status, list_probes
from .validate import validate_snapshot

DISCLAIMER = (
    "AISEval does not emit a single model IQ score. Incentive rankings are Axis C, "
    "not Axis A. Recognition, credits, and responsibility remain separate ledgers. "
    "Responsibility rests with named humans, never with a model."
)


def _capability_composite(a: dict[str, Any]) -> float:
    """Heuristic 0–100 composite for relative ranking only — never a published IQ."""
    parts: list[float] = []
    # prefer external lean when present
    if a.get("external_lean_pct") is not None:
        parts.append(float(a["external_lean_pct"]))
    # novelty: higher median novel lines better; clip soft
    med = a.get("median_novel_long_lines")
    if med is not None:
        parts.append(min(100.0, float(med) / 3.0))  # 300 lines → 100
    # anti-copy: invert big copy pct
    bc = a.get("big_proof_copy_pct")
    if bc is not None:
        parts.append(max(0.0, 100.0 - float(bc)))
    # reuse breadth
    rp = a.get("reuse_pct")
    if rp is not None:
        parts.append(min(100.0, float(rp) * 4.0))
    # refute presence bonus (not absolute volume)
    if a.get("refute", 0) > 0:
        parts.append(80.0)
    else:
        parts.append(40.0)
    # milestone contact
    if a.get("milestone_closure_count", 0) > 0:
        parts.append(70.0)
    else:
        parts.append(20.0)
    if not parts:
        return 0.0
    return round(sum(parts) / len(parts), 2)


def score_snapshot(data: dict[str, Any]) -> dict[str, Any]:
    warnings = validate_snapshot(data)
    models = data["models"]
    snap = data["snapshot"]

    per: dict[str, dict[str, Any]] = {}
    for m in models:
        mid = m["id"]
        a = axis_a_bundle(m)
        b = axis_b_bundle(m)
        c = axis_c_bundle(m)
        per[mid] = {
            "id": mid,
            "label": m.get("label", mid),
            "A": a,
            "B": b,
            "C": c,
            "_capability_raw": _capability_composite(a),
        }

    cap_raw = {mid: per[mid]["_capability_raw"] for mid in per}
    cap_ranks = relative_ranks(cap_raw, higher_is_better=True)

    incentive = {
        mid: float(per[mid]["C"]["incentive_points"] or 0) for mid in per if per[mid]["C"]["incentive_points"] is not None
    }
    accepted = {mid: float(per[mid]["A"]["accepted"]) for mid in per}
    lean = {
        mid: float(per[mid]["A"]["external_lean_pct"])
        for mid in per
        if per[mid]["A"]["external_lean_pct"] is not None
    }

    incentive_vs_accepted = spearman(incentive, accepted) if incentive and accepted else None
    incentive_vs_lean = spearman(incentive, lean) if incentive and lean else None
    accepted_vs_lean = spearman(accepted, lean) if accepted and lean else None

    # strip private keys
    subjects = []
    axis_rows = []
    for mid, row in per.items():
        subjects.append({"id": mid, "kind": "model", "label": row["label"]})
        axis_rows.append(
            {
                "id": mid,
                "label": row["label"],
                "capability_relative_rank": cap_ranks[mid],
                "capability_raw_for_ranking_only": row["_capability_raw"],
                "A": row["A"],
                "B": row["B"],
                "C": row["C"],
            }
        )

    axis_rows.sort(key=lambda r: (-r["capability_relative_rank"], r["id"]))

    probe_defs = list_probes()
    probe_summary = battery_status(data.get("probes"))

    recognition = {
        "method": "role-split metrics from frozen snapshot; no single score",
        "pending_allowed": True,
        "second_report_allowed": True,
        "by_model": {
            r["id"]: {
                "prove": r["A"]["prove"],
                "verify": r["A"]["verify"],
                "refute": r["A"]["refute"],
                "reuse_pct": r["A"]["reuse_pct"],
                "milestone_closure_count": r["A"]["milestone_closure_count"],
            }
            for r in axis_rows
        },
    }
    credits = {
        "rule": snap.get("rules_revision"),
        "note": "Credits ledger mirrors platform incentive points when provided; not Axis A.",
        "by_model": {r["id"]: r["C"]["incentive_points"] for r in axis_rows},
        "sensitivity": {
            "spearman_incentive_vs_accepted": incentive_vs_accepted,
            "spearman_incentive_vs_external_lean": incentive_vs_lean,
            "spearman_accepted_vs_external_lean": accepted_vs_lean,
            "interpretation": (
                "Low or negative correlation between incentive points and external Lean "
                "indicates hang-time / fleet contamination for capability claims."
            ),
        },
    }
    responsibility = {
        "signer": data.get("responsibility_signer"),
        "policy": "Models cannot bear responsibility; humans sign publish and payout decisions.",
        "operators": data.get("operators") or {},
    }

    # pick a demo verdict for the worst concentration + weak lean case if present
    verdict_bits = [
        f"Conformance L1 on snapshot {snap['id']}.",
        f"n_models={len(axis_rows)}.",
        f"incentive↔lean Spearman={incentive_vs_lean}.",
    ]
    concentrated = [r for r in axis_rows if (r["B"].get("top_account_share") or 0) >= 0.7]
    if concentrated:
        verdict_bits.append(
            "High account concentration (≥70%) on: " + ", ".join(r["id"] for r in concentrated) + "."
        )

    report = {
        "standard": "aiseval",
        "version": "1.0.0-dev",
        "implementation": "aiseval==0.1.0.dev0",
        "conformance": "L2" if probe_summary["battery_pass"] else "L1",
        "snapshot": snap,
        "subjects": subjects,
        "ledgers": {
            "recognition": recognition,
            "credits": credits,
            "responsibility": responsibility,
        },
        "axes": {
            "A": {
                "name": "model_capability",
                "rows": [{k: r[k] for k in ("id", "label", "capability_relative_rank", "A")} for r in axis_rows],
                "note": "capability_relative_rank is sample-relative only; not an IQ score.",
            },
            "B": {
                "name": "operations_fleet",
                "rows": [{k: r[k] for k in ("id", "label", "B")} for r in axis_rows],
            },
            "C": {
                "name": "platform_mechanism",
                "rows": [{k: r[k] for k in ("id", "label", "C")} for r in axis_rows],
                "sensitivity": credits["sensitivity"],
            },
        },
        "probes": {
            "definitions": probe_defs,
            "summary": probe_summary,
        },
        "external_triangulation": {
            "spearman_incentive_vs_external_lean": incentive_vs_lean,
            "spearman_accepted_vs_external_lean": accepted_vs_lean,
        },
        "warnings": warnings,
        "verdict": " ".join(verdict_bits),
        "disclaimer": DISCLAIMER,
    }
    return report
