"""Build an AISEval L1+ report from a frozen snapshot."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .estimates import (
    board_commit_model_concordance,
    estimate_attribution_from_sample,
    estimate_commit_model_from_sample,
    estimate_desk_tokens_and_usd,
    estimate_harness_from_sample,
    proxy_pairwise_from_capability,
)
from .metrics import (
    axis_a_bundle,
    axis_b_bundle,
    axis_c_bundle,
    relative_ranks,
    spearman_detail,
)
from .openended import open_ended_track
from .probes import RULE_PROFILES, battery_status, list_probes
from .stability import bootstrap_rank_stability, confounder_sensitivity_table, leave_one_out_weights
from .validate import validate_snapshot

STANDARD_VERSION = "1.1.0"
IMPLEMENTATION = "aiseval==1.1.0"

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


def _capability_composite(a: dict[str, Any], weights: dict[str, float] | None = None) -> float:
    """Weighted 0–100 composite for relative ranking only — never a published IQ.

    v2 changes vs v1:
    - Drop accepted-volume influence entirely (was implicit via missing fields).
    - Prefer external Lean with higher weight.
    - Treat cut survival as a quality signal when available.
    - Keep refute/milestone as small bonuses, not volume scores.
    - Token efficiency stays outside this composite (see efficiency channel).
    """
    w = weights or CAPABILITY_WEIGHTS
    weighted: list[tuple[float, float]] = []
    has_lean = a.get("external_lean_pct") is not None
    has_deep = any(
        a.get(k) is not None
        for k in ("median_novel_long_lines", "big_proof_copy_pct", "reuse_pct")
    )

    if has_lean and w.get("external_lean", 0) > 0:
        weighted.append((float(a["external_lean_pct"]), w["external_lean"]))

    med = a.get("median_novel_long_lines")
    if med is not None and w.get("novelty", 0) > 0:
        weighted.append((min(100.0, float(med) / 3.0), w["novelty"]))

    bc = a.get("big_proof_copy_pct")
    if bc is not None and w.get("anti_copy", 0) > 0:
        weighted.append((max(0.0, 100.0 - float(bc)), w["anti_copy"]))

    rp = a.get("reuse_pct")
    if rp is not None and w.get("reuse", 0) > 0:
        weighted.append((min(100.0, float(rp) * 4.0), w["reuse"]))

    # Cut survival only when Lean or deep text metrics exist — never alone
    # (a zero-cut sparse row must not outrank triangulated models).
    cut_pct = a.get("cut_pct")
    if cut_pct is not None and (has_lean or has_deep) and w.get("cut_survival", 0) > 0:
        weighted.append((max(0.0, 100.0 - float(cut_pct)), w["cut_survival"]))

    ms = a.get("milestone_closure_count")
    if ms is not None and (has_lean or has_deep) and w.get("milestone", 0) > 0:
        weighted.append((70.0 if float(ms) > 0 else 20.0, w["milestone"]))

    # Refute only when deep role/text metrics exist; absence is neutral-low.
    if has_deep and w.get("refute", 0) > 0:
        if a.get("refute", 0) > 0:
            weighted.append((80.0, w["refute"]))
        else:
            weighted.append((40.0, w["refute"]))

    if not weighted:
        return 0.0

    num = sum(v * wt for v, wt in weighted)
    den = sum(wt for _, wt in weighted)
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
            "_capability_raw": _capability_composite(a, CAPABILITY_WEIGHTS),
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
    hhi_by_id = {
        mid: float(per[mid]["B"]["hhi"])
        for mid in per
        if per[mid]["B"].get("hhi") is not None
    }

    incentive_vs_accepted_d = spearman_detail(incentive, accepted) if incentive and accepted else None
    incentive_vs_lean_d = spearman_detail(incentive, lean) if incentive and lean else None
    accepted_vs_lean_d = spearman_detail(accepted, lean) if accepted and lean else None
    incentive_vs_pts_per_d = spearman_detail(incentive, pts_per) if incentive and pts_per else None
    lean_vs_usd_eff_d = spearman_detail(lean, lean_per_usd) if lean and lean_per_usd else None
    incentive_vs_accepted = None if incentive_vs_accepted_d is None else incentive_vs_accepted_d["rho"]
    incentive_vs_lean = None if incentive_vs_lean_d is None else incentive_vs_lean_d["rho"]
    accepted_vs_lean = None if accepted_vs_lean_d is None else accepted_vs_lean_d["rho"]
    incentive_vs_pts_per = None if incentive_vs_pts_per_d is None else incentive_vs_pts_per_d["rho"]
    lean_vs_usd_eff = None if lean_vs_usd_eff_d is None else lean_vs_usd_eff_d["rho"]

    axis_a_by_id = {mid: per[mid]["A"] for mid in per}
    loo = leave_one_out_weights(axis_a_by_id, CAPABILITY_WEIGHTS, _capability_composite)
    boot = bootstrap_rank_stability(axis_a_by_id, CAPABILITY_WEIGHTS, _capability_composite)
    rules_rev = snap.get("rules_revision") or ""
    prof = RULE_PROFILES.get(rules_rev) or {}
    self_report = str(prof.get("model_attribution") or "self_report") == "self_report"
    confounders = confounder_sensitivity_table(
        incentive=incentive,
        accepted=accepted,
        lean=lean,
        pts_per=pts_per,
        hhi_by_id=hhi_by_id,
        capability_ranks=cap_ranks,
        self_report_model_attribution=self_report,
    )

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
            "spearman_incentive_vs_accepted_detail": incentive_vs_accepted_d,
            "spearman_incentive_vs_external_lean_detail": incentive_vs_lean_d,
            "spearman_accepted_vs_external_lean_detail": accepted_vs_lean_d,
            "spearman_incentive_vs_points_per_accepted_detail": incentive_vs_pts_per_d,
            "interpretation": (
                "Low or negative correlation between incentive points and external Lean "
                "indicates hang-time / fleet contamination for capability claims. "
                "points_per_accepted is a hang-time intensity proxy under the desk rule. "
                "Detail objects include bootstrap percentile CIs when n≥4."
            ),
        },
    }
    responsibility = {
        "signer": data.get("responsibility_signer"),
        "policy": "Models cannot bear responsibility; humans sign publish and payout decisions.",
        "operators": data.get("operators") or {},
    }

    token_usd_est = estimate_desk_tokens_and_usd(models)
    est_by_id = {row["id"]: row for row in token_usd_est.get("rows") or []}

    attr_sample = data.get("public_attribution_sample")
    if attr_sample is None:
        sample_path = Path(__file__).resolve().parents[2] / "examples" / "public_attribution_sample.json"
        if sample_path.is_file():
            attr_sample = json.loads(sample_path.read_text(encoding="utf-8"))
    attribution_est = (
        estimate_attribution_from_sample(attr_sample) if isinstance(attr_sample, dict) else None
    )
    commit_sample = data.get("public_commit_model_sample")
    if commit_sample is None:
        commit_path = Path(__file__).resolve().parents[2] / "examples" / "public_commit_model_sample.json"
        if commit_path.is_file():
            commit_sample = json.loads(commit_path.read_text(encoding="utf-8"))
    commit_model_est = (
        estimate_commit_model_from_sample(commit_sample) if isinstance(commit_sample, dict) else None
    )
    concordance = None
    if commit_model_est and commit_model_est.get("by_model_commit_counts"):
        concordance = board_commit_model_concordance(
            models, commit_model_est["by_model_commit_counts"]
        )
    harness_sample = data.get("public_model_harness_sample")
    if harness_sample is None:
        harness_path = (
            Path(__file__).resolve().parents[2] / "examples" / "public_model_harness_sample.json"
        )
        if harness_path.is_file():
            harness_sample = json.loads(harness_path.read_text(encoding="utf-8"))
    harness_est = (
        estimate_harness_from_sample(harness_sample) if isinstance(harness_sample, dict) else None
    )
    pairwise_proxy = proxy_pairwise_from_capability(cap_ranks)

    efficiency_rows = []
    for r in axis_rows:
        eff = r["A"]["efficiency"]
        est = est_by_id.get(r["id"]) or {}
        desk_tokens = eff.get("desk_tokens_total")
        desk_conf = eff.get("desk_tokens_confidence")
        if desk_tokens is None and est.get("desk_tokens_est") is not None:
            desk_tokens = est["desk_tokens_est"]
            desk_conf = est.get("desk_tokens_confidence")
        accepted_per_tb = eff.get("accepted_per_TB")
        if accepted_per_tb is None and desk_tokens and r["A"]["accepted"]:
            accepted_per_tb = round(r["A"]["accepted"] / (float(desk_tokens) / 1e12), 4)
        efficiency_rows.append(
            {
                "id": r["id"],
                "label": r["label"],
                "desk_tokens_total": desk_tokens,
                "desk_tokens_confidence": desk_conf,
                "desk_tokens_method": est.get("desk_tokens_method") or eff.get("desk_tokens_source"),
                "desk_usd_est": est.get("desk_usd_est"),
                "desk_usd_method": est.get("desk_usd_method"),
                "accepted_per_TB": accepted_per_tb,
                "mathbench_cost_per_cell_usd": eff.get("mathbench_cost_per_cell_usd"),
                "lean_correct_per_usd": eff.get("lean_correct_per_usd"),
                "lean_correct_per_MTok": eff.get("lean_correct_per_MTok"),
                "proofbench_acc": eff.get("proofbench_acc"),
                "proofbench_cost_usd": eff.get("proofbench_cost_usd"),
                "proofbench_tokens_per_test": eff.get("proofbench_tokens_per_test"),
            }
        )

    # Coverage: keep hard gaps vs public-data estimates explicit.
    coverage = dict(coverage)
    hard_missing = [
        "live_write_probe_battery_on_production_desk",
        "open_ended_pairwise_votes_for_L3",
        # Lean *file* headers remain sparse; commit Model: is a separate estimated proxy.
        "per_proof_model_header_in_lean_repo",
    ]
    estimated_fields = [
        "per_model_desk_tokens",
        "per_model_desk_usd_spend",
        "signed_vs_unsigned_attribution_split_by_model",
        "open_ended_pairwise_proxy_from_capability",
        "per_proof_model_from_public_commit_messages",
        "board_vs_commit_model_concordance",
        "model_harness_matrix_from_public_commits",
        "controlled_capability_mathbench_proxy",
    ]
    if coverage.get("stage_gate_mapping") is None:
        coverage["stage_gate_mapping"] = {
            "ran": "platform_attempts",
            "checked": "platform_accepted",
            "adopted": "platform_published",
            "scientifically_accepted": None,
            "note": (
                "Public desk counts map to ran/checked/adopted; scientific acceptance is "
                "out of band on Goldbach."
            ),
        }
    coverage["estimated_fields"] = sorted(set(coverage.get("estimated_fields") or []) | set(estimated_fields))
    coverage["missing_fields"] = [
        f
        for f in (coverage.get("missing_fields") or hard_missing)
        if f not in coverage["estimated_fields"]
    ]
    for f in hard_missing:
        if f not in coverage["missing_fields"]:
            coverage["missing_fields"].append(f)
    closed = set(coverage.get("closed_gaps") or [])
    closed.update(
        [
            "public_estimate_desk_tokens_usd",
            "public_lean_attribution_sample",
            "public_commit_model_sample",
            "board_vs_commit_model_concordance",
            "stage_gate_vocabulary_mapping",
            "public_model_harness_sample",
            "controlled_capability_mathbench_proxy",
            "capability_pairwise_proxy_not_l3",
        ]
    )
    coverage["closed_gaps"] = sorted(closed)
    coverage["token_data_gap"] = (
        "Platform has no /usage ledger. M4 has a self-reported 500B desk total; "
        "other models use accepted×(M4 tpa)×(ProofBench/MathBench intensity vs M4). "
        "USD uses MathBench implied $/MTok × estimated tokens when available."
    )

    deep_n = len(coverage.get("deep_metrics_models") or [])
    lean_n = len(coverage.get("external_lean_models") or [])
    token_n = len([r for r in efficiency_rows if r.get("desk_tokens_total") is not None])

    open_ended = open_ended_track(data)
    if open_ended.get("status") == "absent":
        open_ended = {
            **open_ended,
            "proxy": pairwise_proxy,
            "note": (
                open_ended.get("note")
                + " A capability-rank pairwise proxy is attached under open_ended.proxy; it does not grant L3."
            ),
        }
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
        (
            f"incentive↔lean Spearman={incentive_vs_lean}"
            + (
                f" CI[{incentive_vs_lean_d.get('ci_low')},{incentive_vs_lean_d.get('ci_high')}]"
                if incentive_vs_lean_d and incentive_vs_lean_d.get("ci_low") is not None
                else ""
            )
            + "."
        ),
        f"probe battery complete={probe_summary.get('complete')} pass={probe_summary.get('battery_pass')} "
        f"(fail={probe_summary.get('failed')}, blocked={probe_summary.get('blocked')}).",
        f"coverage: deep_metrics={deep_n}, external_lean={lean_n}, desk_token_models={token_n}.",
        (
            f"rank stability: bootstrap Kendall τ≈{boot.get('mean_kendall_tau')} "
            f"(top1 retention={boot.get('top1_retention_rate')}); "
            f"LOO min τ={loo.get('min_kendall_tau')} flips={loo.get('top1_flip_count')}."
        ),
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
            "desk_token_usd_estimates": token_usd_est,
            "note": token_usd_est.get("note")
            or (
                "Only MiniMax M4 has a public desk-level token total (self-report). "
                "Other rows are public-data estimates; MathBench/ProofBench remain external proxies."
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
            "spearman_incentive_vs_external_lean_detail": incentive_vs_lean_d,
            "spearman_accepted_vs_external_lean_detail": accepted_vs_lean_d,
            "spearman_lean_vs_lean_per_usd_detail": lean_vs_usd_eff_d,
            "lean_correct_per_MTok_available_n": len(lean_per_mtok),
        },
        "diagnostics": {
            "capability_rank_stability": {
                "leave_one_out_weights": loo,
                "bootstrap_models": boot,
            },
            "confounder_sensitivity": confounders,
            "public_estimates": {
                "desk_tokens_usd": token_usd_est,
                "lean_attribution_sample": attribution_est,
                "commit_model_sample": commit_model_est,
                "board_commit_concordance": concordance,
                "model_harness_sample": harness_est,
                "controlled_capability_proxy": coverage.get("controlled_capability_proxy"),
                "pairwise_proxy": {
                    "n_votes": pairwise_proxy.get("n_votes"),
                    "status": pairwise_proxy.get("status"),
                    "note": pairwise_proxy.get("note"),
                },
            },
            "freeze_protocol": {
                "snapshot_id": snap.get("id"),
                "frozen_at": snap.get("frozen_at"),
                "rules_revision": snap.get("rules_revision"),
                "timezone_label": snap.get("timezone_label"),
                "note": (
                    "Reports are reproducible for a fixed snapshot id; re-fetching live desk "
                    "APIs yields a new freeze and must bump snapshot.id."
                ),
            },
        },
        "warnings": warnings,
        "verdict": " ".join(verdict_bits),
        "disclaimer": DISCLAIMER,
    }
    return report
