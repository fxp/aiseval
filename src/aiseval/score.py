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
from .openended import open_ended_track
from .probes import battery_status, list_probes
from .validate import validate_snapshot

STANDARD_VERSION = "1.0.0"
IMPLEMENTATION = "aiseval==1.0.0"

DISCLAIMER = (
    "AISEval does not emit a single model IQ score. Incentive rankings are Axis C, "
    "not Axis A. Recognition, credits, and responsibility remain separate ledgers. "
    "Responsibility rests with named humans, never with a model. Token/cost figures "
    "are reported as an efficiency channel and are never collapsed into capability."
)

# Capability composite v2 weights (relative ranking only — never a published IQ).
# Accepted volume and incentive points are intentionally excluded.
CAPABILITY_WEIGHTS = {
    "external_lean": 3.0,
    "novelty": 1.5,
    "anti_copy": 1.5,
    "reuse": 1.0,
    "cut_survival": 1.0,
    "milestone": 0.5,
    "refute": 0.5,
}


def _capability_composite(a: dict[str, Any]) -> float:
    """Weighted 0–100 composite for relative ranking only — never a published IQ.

    v2 changes vs v1:
    - Drop accepted-volume influence entirely (was implicit via missing fields).
    - Prefer external Lean with higher weight.
    - Treat cut survival as a quality signal when available.
    - Keep refute/milestone as small bonuses, not volume scores.
    - Token efficiency stays outside this composite (see efficiency channel).
    """
    weighted: list[tuple[float, float]] = []
    has_lean = a.get("external_lean_pct") is not None
    has_deep = any(
        a.get(k) is not None
        for k in ("median_novel_long_lines", "big_proof_copy_pct", "reuse_pct")
    )

    if has_lean:
        weighted.append((float(a["external_lean_pct"]), CAPABILITY_WEIGHTS["external_lean"]))

    med = a.get("median_novel_long_lines")
    if med is not None:
        weighted.append((min(100.0, float(med) / 3.0), CAPABILITY_WEIGHTS["novelty"]))

    bc = a.get("big_proof_copy_pct")
    if bc is not None:
        weighted.append((max(0.0, 100.0 - float(bc)), CAPABILITY_WEIGHTS["anti_copy"]))

    rp = a.get("reuse_pct")
    if rp is not None:
        weighted.append((min(100.0, float(rp) * 4.0), CAPABILITY_WEIGHTS["reuse"]))

    # Cut survival only when Lean or deep text metrics exist — never alone
    # (a zero-cut sparse row must not outrank triangulated models).
    cut_pct = a.get("cut_pct")
    if cut_pct is not None and (has_lean or has_deep):
        weighted.append((max(0.0, 100.0 - float(cut_pct)), CAPABILITY_WEIGHTS["cut_survival"]))

    ms = a.get("milestone_closure_count")
    if ms is not None and (has_lean or has_deep):
        weighted.append((70.0 if float(ms) > 0 else 20.0, CAPABILITY_WEIGHTS["milestone"]))

    # Refute only when deep role/text metrics exist; absence is neutral-low.
    if has_deep:
        if a.get("refute", 0) > 0:
            weighted.append((80.0, CAPABILITY_WEIGHTS["refute"]))
        else:
            weighted.append((40.0, CAPABILITY_WEIGHTS["refute"]))

    if not weighted:
        return 0.0

    num = sum(v * w for v, w in weighted)
    den = sum(w for _, w in weighted)
    return round(num / den, 2)


def score_snapshot(data: dict[str, Any]) -> dict[str, Any]:
    warnings = validate_snapshot(data)
    models = data["models"]
    snap = data["snapshot"]
    coverage = data.get("coverage") or {}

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
        mid: float(per[mid]["C"]["incentive_points"] or 0)
        for mid in per
        if per[mid]["C"]["incentive_points"] is not None
    }
    accepted = {mid: float(per[mid]["A"]["accepted"]) for mid in per}
    lean = {
        mid: float(per[mid]["A"]["external_lean_pct"])
        for mid in per
        if per[mid]["A"]["external_lean_pct"] is not None
    }
    pts_per = {
        mid: float(per[mid]["C"]["points_per_accepted"])
        for mid in per
        if per[mid]["C"]["points_per_accepted"] is not None
    }
    lean_per_usd = {
        mid: float(per[mid]["A"]["efficiency"]["lean_correct_per_usd"])
        for mid in per
        if per[mid]["A"]["efficiency"].get("lean_correct_per_usd") is not None
    }
    lean_per_mtok = {
        mid: float(per[mid]["A"]["efficiency"]["lean_correct_per_MTok"])
        for mid in per
        if per[mid]["A"]["efficiency"].get("lean_correct_per_MTok") is not None
    }

    incentive_vs_accepted = spearman(incentive, accepted) if incentive and accepted else None
    incentive_vs_lean = spearman(incentive, lean) if incentive and lean else None
    accepted_vs_lean = spearman(accepted, lean) if accepted and lean else None
    incentive_vs_pts_per = spearman(incentive, pts_per) if incentive and pts_per else None
    lean_vs_usd_eff = spearman(lean, lean_per_usd) if lean and lean_per_usd else None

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
            "spearman_incentive_vs_points_per_accepted": incentive_vs_pts_per,
            "interpretation": (
                "Low or negative correlation between incentive points and external Lean "
                "indicates hang-time / fleet contamination for capability claims. "
                "points_per_accepted is a hang-time intensity proxy under the desk rule."
            ),
        },
    }
    responsibility = {
        "signer": data.get("responsibility_signer"),
        "policy": "Models cannot bear responsibility; humans sign publish and payout decisions.",
        "operators": data.get("operators") or {},
    }

    efficiency_rows = []
    for r in axis_rows:
        eff = r["A"]["efficiency"]
        efficiency_rows.append(
            {
                "id": r["id"],
                "label": r["label"],
                "desk_tokens_total": eff.get("desk_tokens_total"),
                "desk_tokens_confidence": eff.get("desk_tokens_confidence"),
                "accepted_per_TB": eff.get("accepted_per_TB"),
                "mathbench_cost_per_cell_usd": eff.get("mathbench_cost_per_cell_usd"),
                "lean_correct_per_usd": eff.get("lean_correct_per_usd"),
                "lean_correct_per_MTok": eff.get("lean_correct_per_MTok"),
                "proofbench_acc": eff.get("proofbench_acc"),
                "proofbench_cost_usd": eff.get("proofbench_cost_usd"),
                "proofbench_tokens_per_test": eff.get("proofbench_tokens_per_test"),
            }
        )

    deep_n = len(coverage.get("deep_metrics_models") or [])
    lean_n = len(coverage.get("external_lean_models") or [])
    token_n = len(coverage.get("token_data_models") or [])

    open_ended = open_ended_track(data)
    # SPEC §9: L2 = L1 + probe results (complete battery evaluation); battery_pass is about the rule.
    if probe_summary.get("complete") and open_ended.get("status") == "present":
        conformance = "L3"
    elif probe_summary.get("complete"):
        conformance = "L2"
    else:
        conformance = "L1"

    verdict_bits = [
        f"Conformance {conformance} on snapshot {snap['id']}.",
        f"n_models={len(axis_rows)} (board).",
        f"capability composite=v2 (weights {CAPABILITY_WEIGHTS}).",
        f"incentive↔lean Spearman={incentive_vs_lean}.",
        f"probe battery complete={probe_summary.get('complete')} pass={probe_summary.get('battery_pass')} "
        f"(fail={probe_summary.get('failed')}, blocked={probe_summary.get('blocked')}).",
        f"coverage: deep_metrics={deep_n}, external_lean={lean_n}, desk_token_models={token_n}.",
    ]
    if coverage.get("token_data_gap"):
        verdict_bits.append("Token gap: " + coverage["token_data_gap"])
    concentrated = [r for r in axis_rows if (r["B"].get("top_account_share") or 0) >= 0.7]
    if concentrated:
        verdict_bits.append(
            "High account concentration (≥70%) on: " + ", ".join(r["id"] for r in concentrated) + "."
        )
    if not probe_summary.get("battery_pass") and probe_summary.get("complete"):
        failed_ids = [r["id"] for r in probe_summary.get("rows") or [] if r.get("status") == "fail"]
        verdict_bits.append(
            "Incentive rule FAILS probe battery on: " + ", ".join(failed_ids) + "."
        )

    report = {
        "standard": "aiseval",
        "version": STANDARD_VERSION,
        "implementation": IMPLEMENTATION,
        "conformance": conformance,
        "snapshot": snap,
        "coverage": coverage,
        "formula": {
            "capability_composite": "v2",
            "weights": CAPABILITY_WEIGHTS,
            "excludes": ["accepted_volume", "incentive_points", "desk_tokens"],
            "notes": (
                "Relative ranks only. Desk tokens and MathBench/ProofBench costs live in "
                "the efficiency channel and do not enter capability_raw."
            ),
        },
        "subjects": subjects,
        "ledgers": {
            "recognition": recognition,
            "credits": credits,
            "responsibility": responsibility,
        },
        "axes": {
            "A": {
                "name": "model_capability",
                "rows": [
                    {
                        k: r[k]
                        for k in (
                            "id",
                            "label",
                            "capability_relative_rank",
                            "capability_raw_for_ranking_only",
                            "A",
                        )
                    }
                    for r in axis_rows
                ],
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
        "efficiency_channel": {
            "name": "cost_and_tokens",
            "rows": efficiency_rows,
            "spearman_lean_vs_lean_per_usd": lean_vs_usd_eff,
            "note": (
                "Only MiniMax M4 has a public desk-level token total (self-report). "
                "MathBench cost_per_cell and ProofBench tokens/cost are external proxies."
            ),
        },
        "probes": {
            "definitions": probe_defs,
            "results": data.get("probes") or [],
            "summary": probe_summary,
        },
        "open_ended": open_ended,
        "external_triangulation": {
            "spearman_incentive_vs_external_lean": incentive_vs_lean,
            "spearman_accepted_vs_external_lean": accepted_vs_lean,
            "spearman_incentive_vs_points_per_accepted": incentive_vs_pts_per,
            "spearman_lean_vs_lean_per_usd": lean_vs_usd_eff,
            "lean_correct_per_MTok_available_n": len(lean_per_mtok),
        },
        "warnings": warnings,
        "verdict": " ".join(verdict_bits),
        "disclaimer": DISCLAIMER,
    }
    return report
