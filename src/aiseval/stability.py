"""Capability rank stability and confounder sensitivity diagnostics (stdlib only)."""

from __future__ import annotations

import random
from typing import Any, Callable

from .metrics import kendall_tau, relative_ranks, spearman_detail


def leave_one_out_weights(
    axis_a_by_id: dict[str, dict[str, Any]],
    weights: dict[str, float],
    composite_fn: Callable[[dict[str, Any], dict[str, float]], float],
) -> dict[str, Any]:
    """Drop each weight key in turn; report Kendall τ vs baseline ranks and top-1 flips."""
    baseline_raw = {mid: composite_fn(a, weights) for mid, a in axis_a_by_id.items()}
    baseline_ranks = relative_ranks(baseline_raw, higher_is_better=True)
    baseline_top = max(baseline_ranks.items(), key=lambda kv: (kv[1], kv[0]))[0]

    rows: list[dict[str, Any]] = []
    for drop in weights:
        w2 = {k: (0.0 if k == drop else v) for k, v in weights.items()}
        # If all remaining weights are zero for every model, skip.
        raw = {mid: composite_fn(a, w2) for mid, a in axis_a_by_id.items()}
        ranks = relative_ranks(raw, higher_is_better=True)
        top = max(ranks.items(), key=lambda kv: (kv[1], kv[0]))[0]
        rows.append(
            {
                "dropped_weight": drop,
                "kendall_tau_vs_baseline": kendall_tau(baseline_ranks, ranks),
                "top1_unchanged": top == baseline_top,
                "top1": top,
            }
        )
    taus = [r["kendall_tau_vs_baseline"] for r in rows if r["kendall_tau_vs_baseline"] is not None]
    return {
        "baseline_top1": baseline_top,
        "rows": rows,
        "min_kendall_tau": min(taus) if taus else None,
        "top1_flip_count": sum(1 for r in rows if not r["top1_unchanged"]),
        "note": "Leave-one-out over composite weight keys; sample-relative only.",
    }


def bootstrap_rank_stability(
    axis_a_by_id: dict[str, dict[str, Any]],
    weights: dict[str, float],
    composite_fn: Callable[[dict[str, Any], dict[str, float]], float],
    *,
    n_boot: int = 400,
    seed: int = 42,
) -> dict[str, Any]:
    """Perturb composite weights; report Kendall τ of ranks vs baseline + top1 retention.

    Model-resampling alone cannot change pairwise order of fixed per-model composites, so
    stability is measured under multiplicative weight noise (log-uniform ±factor).
    """
    ids = sorted(axis_a_by_id)
    n = len(ids)
    if n < 4:
        return {"n_models": n, "n_boot": 0, "mean_kendall_tau": None, "ci_low": None, "ci_high": None}

    baseline_raw = {mid: composite_fn(axis_a_by_id[mid], weights) for mid in ids}
    baseline_ranks = relative_ranks(baseline_raw, higher_is_better=True)
    baseline_top = max(baseline_ranks.items(), key=lambda kv: (kv[1], kv[0]))[0]

    rng = random.Random(seed)
    keys = list(weights)
    taus: list[float] = []
    top1_hits = 0
    for _ in range(n_boot):
        w2 = {k: max(1e-9, float(weights[k]) * (2.0 ** rng.uniform(-1.0, 1.0))) for k in keys}
        raw = {mid: composite_fn(axis_a_by_id[mid], w2) for mid in ids}
        ranks = relative_ranks(raw, higher_is_better=True)
        tau = kendall_tau(baseline_ranks, ranks)
        if tau is None:
            continue
        taus.append(tau)
        top = max(ranks.items(), key=lambda kv: (kv[1], kv[0]))[0]
        if top == baseline_top:
            top1_hits += 1

    if not taus:
        return {"n_models": n, "n_boot": n_boot, "mean_kendall_tau": None, "ci_low": None, "ci_high": None}
    taus.sort()
    return {
        "n_models": n,
        "n_boot": n_boot,
        "usable_samples": len(taus),
        "mean_kendall_tau": round(sum(taus) / len(taus), 4),
        "ci_low": round(taus[int(0.025 * (len(taus) - 1))], 4),
        "ci_high": round(taus[int(0.975 * (len(taus) - 1))], 4),
        "baseline_top1": baseline_top,
        "top1_retention_rate": round(top1_hits / len(taus), 4),
        "note": (
            "Weight-perturbation bootstrap (±2× log-uniform per weight) Kendall τ vs baseline ranks. "
            "Model resampling alone cannot reorder fixed per-model composites."
        ),
    }


def confounder_sensitivity_table(
    *,
    incentive: dict[str, float],
    accepted: dict[str, float],
    lean: dict[str, float],
    pts_per: dict[str, float],
    hhi_by_id: dict[str, float],
    capability_ranks: dict[str, float],
    self_report_model_attribution: bool,
) -> dict[str, Any]:
    """Mandatory Axis A/B/C confounder sensitivity block (SPEC-oriented)."""
    # Hang-time strip proxy: re-rank by accepted (scholarly throughput) instead of incentive points.
    incentive_ranks = relative_ranks(incentive, higher_is_better=True) if incentive else {}
    accepted_ranks = relative_ranks(accepted, higher_is_better=True) if accepted else {}
    lean_ranks = relative_ranks(lean, higher_is_better=True) if lean else {}

    hangtime_strip = {
        "method": "proxy_rank_by_accepted_vs_incentive",
        "spearman_incentive_vs_accepted_ranks": spearman_detail(incentive, accepted),
        "kendall_incentive_vs_accepted_ranks": kendall_tau(incentive_ranks, accepted_ranks)
        if incentive_ranks and accepted_ranks
        else None,
        "kendall_capability_vs_lean": kendall_tau(capability_ranks, lean_ranks)
        if capability_ranks and lean_ranks
        else None,
        "note": (
            "Without hang-time component fields, 'strip' means comparing incentive ranking to "
            "accepted ranking (throughput) and to external Lean ranking."
        ),
    }

    # HHI vs capability: high concentration models and their capability ranks.
    hhi_rows = []
    for mid, h in sorted(hhi_by_id.items(), key=lambda kv: -kv[1]):
        hhi_rows.append(
            {
                "id": mid,
                "hhi": h,
                "capability_relative_rank": capability_ranks.get(mid),
                "high_concentration": h >= 0.25,
            }
        )

    ppa_vals = sorted(pts_per.values()) if pts_per else []
    ppa_spread = None
    if len(ppa_vals) >= 2 and min(ppa_vals) > 0:
        ppa_spread = round(max(ppa_vals) / min(ppa_vals), 2)

    return {
        "hangtime_strip": hangtime_strip,
        "fleet_hhi_vs_capability": {
            "rows": hhi_rows,
            "spearman_hhi_vs_capability_rank": spearman_detail(hhi_by_id, capability_ranks)
            if hhi_by_id and capability_ranks
            else None,
        },
        "hangtime_intensity": {
            "points_per_accepted_spread": ppa_spread,
            "spearman_pts_per_vs_lean": spearman_detail(pts_per, lean) if pts_per and lean else None,
            "spearman_pts_per_vs_capability": spearman_detail(pts_per, capability_ranks)
            if pts_per and capability_ranks
            else None,
        },
        "self_report_model_ids": {
            "desk_model_attribution": "self_report" if self_report_model_attribution else "other",
            "impact": (
                "Capability composite prefers external Lean / deep metrics; desk self-report ids "
                "still contaminate any narrative that quotes the platform model board as Axis A."
                if self_report_model_attribution
                else "Model attribution not marked self-report on this snapshot."
            ),
        },
    }
