"""Render AISEval reports as Markdown."""

from __future__ import annotations

from typing import Any


def to_markdown(report: dict[str, Any]) -> str:
    snap = report["snapshot"]
    lines = [
        f"# AISEval report — `{snap.get('id')}`",
        "",
        f"- Standard: **{report['standard']} {report['version']}** ({report.get('conformance')})",
        f"- Frozen: {snap.get('frozen_at')} · rules `{snap.get('rules_revision')}`",
        f"- Source: {snap.get('source')}",
        "",
        "## Disclaimer",
        "",
        report["disclaimer"],
        "",
        "## Verdict",
        "",
        report.get("verdict") or "(none)",
        "",
    ]

    formula = report.get("formula") or {}
    if formula:
        lines += [
            "## Formula",
            "",
            f"- Capability composite: `{formula.get('capability_composite')}`",
            f"- Weights: `{formula.get('weights')}`",
            f"- Excludes: `{formula.get('excludes')}`",
            "",
        ]

    cov = report.get("coverage") or {}
    if cov:
        lines += [
            "## Coverage",
            "",
            f"- Platform accepted / published / attempts: "
            f"{cov.get('platform_accepted')} / {cov.get('platform_published')} / {cov.get('platform_attempts')}",
            f"- Board models: {cov.get('board_models')} · attributed accepted sum: {cov.get('board_attributed_accepted')}",
            f"- Deep metrics models: {', '.join(cov.get('deep_metrics_models') or []) or '—'}",
            f"- External Lean models: {', '.join(cov.get('external_lean_models') or []) or '—'}",
            f"- Desk token models: {', '.join(cov.get('token_data_models') or []) or '—'}",
            f"- Token gap: {cov.get('token_data_gap') or '—'}",
            "",
        ]

    lines += [
        "## Axis A — model capability (relative)",
        "",
        "| Model | Rel. rank | Raw | Lean % | Med novel | Big-copy % | Cut % | Refute | Milestone |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in report["axes"]["A"]["rows"]:
        a = row["A"]
        lean = a.get("external_lean_pct")
        lines.append(
            "| {label} | {rank} | {raw} | {lean} | {med} | {bc} | {cut} | {ref} | {ms} |".format(
                label=row["label"],
                rank=row["capability_relative_rank"],
                raw=row.get("capability_raw_for_ranking_only", "—"),
                lean="—" if lean is None else lean,
                med="—" if a.get("median_novel_long_lines") is None else a["median_novel_long_lines"],
                bc="—" if a.get("big_proof_copy_pct") is None else a["big_proof_copy_pct"],
                cut="—" if a.get("cut_pct") is None else a["cut_pct"],
                ref=a.get("refute", 0),
                ms="—" if a.get("milestone_closure_count") is None else a["milestone_closure_count"],
            )
        )

    lines += [
        "",
        "## Efficiency channel — tokens & cost (not Axis A)",
        "",
        "| Model | Desk tokens | Conf. | Desk USD est. | Acc/TB | MB $/cell | Lean/USD | PB tokens |",
        "| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in (report.get("efficiency_channel") or {}).get("rows") or []:
        lines.append(
            "| {label} | {tok} | {conf} | {desk_usd} | {atb} | {usd} | {lu} | {pt} |".format(
                label=row["label"],
                tok="—" if row.get("desk_tokens_total") is None else row["desk_tokens_total"],
                conf=row.get("desk_tokens_confidence") or "—",
                desk_usd="—" if row.get("desk_usd_est") is None else row["desk_usd_est"],
                atb="—" if row.get("accepted_per_TB") is None else row["accepted_per_TB"],
                usd="—"
                if row.get("mathbench_cost_per_cell_usd") is None
                else row["mathbench_cost_per_cell_usd"],
                lu="—" if row.get("lean_correct_per_usd") is None else row["lean_correct_per_usd"],
                pt="—"
                if row.get("proofbench_tokens_per_test") is None
                else row["proofbench_tokens_per_test"],
            )
        )
    note = (report.get("efficiency_channel") or {}).get("note")
    if note:
        lines += ["", f"_{note}_", ""]

    lines += [
        "## Axis B — operations / fleet",
        "",
        "| Model | Accounts | Top share | HHI | Top account |",
        "| --- | ---: | ---: | ---: | --- |",
    ]
    for row in report["axes"]["B"]["rows"]:
        b = row["B"]
        share = b.get("top_account_share")
        lines.append(
            "| {label} | {n} | {share} | {hhi} | {top} |".format(
                label=row["label"],
                n=b.get("n_accounts", 0),
                share="—" if share is None else f"{100 * share:.1f}%",
                hhi="—" if b.get("hhi") is None else b["hhi"],
                top=b.get("top_account") or "—",
            )
        )

    sens = report["axes"]["C"].get("sensitivity") or {}
    lean_d = sens.get("spearman_incentive_vs_external_lean_detail") or {}
    lean_ci = ""
    if lean_d.get("ci_low") is not None:
        lean_ci = f" · CI95 [{lean_d.get('ci_low')}, {lean_d.get('ci_high')}] (n={lean_d.get('n')})"
    lines += [
        "",
        "## Axis C — platform mechanism",
        "",
        f"- Spearman(incentive, external Lean) = `{sens.get('spearman_incentive_vs_external_lean')}`{lean_ci}",
        f"- Spearman(incentive, accepted) = `{sens.get('spearman_incentive_vs_accepted')}`",
        f"- Spearman(accepted, external Lean) = `{sens.get('spearman_accepted_vs_external_lean')}`",
        f"- Spearman(incentive, points/accepted) = `{sens.get('spearman_incentive_vs_points_per_accepted')}`",
        "",
        "| Model | Incentive points | Accepted | Pts/acc | Cut rate % |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for row in report["axes"]["C"]["rows"]:
        c = row["C"]
        lines.append(
            "| {label} | {pts} | {acc} | {ppa} | {cr} |".format(
                label=row["label"],
                pts="—" if c.get("incentive_points") is None else c["incentive_points"],
                acc=c.get("accepted", 0),
                ppa="—" if c.get("points_per_accepted") is None else c["points_per_accepted"],
                cr="—" if c.get("cut_rate_pct") is None else c["cut_rate_pct"],
            )
        )

    ps = report.get("probes", {}).get("summary") or {}
    lines += [
        "",
        "## Probe battery",
        "",
        f"- Complete: `{ps.get('complete')}` · Battery pass (rule): `{ps.get('battery_pass')}`",
        f"- Failed: {ps.get('failed')} · Passed: {ps.get('passed')} · Blocked: {ps.get('blocked')} · Not run: {ps.get('not_run')}",
        "",
        "| Probe | Status | Notes |",
        "| --- | --- | --- |",
    ]
    for row in ps.get("rows") or []:
        notes = (row.get("notes") or "").replace("\n", " ")
        if len(notes) > 80:
            notes = notes[:77] + "..."
        lines.append(f"| {row.get('id')} | {row.get('status')} | {notes or '—'} |")

    diag = report.get("diagnostics") or {}
    stab = (diag.get("capability_rank_stability") or {}).get("bootstrap_models") or {}
    loo = (diag.get("capability_rank_stability") or {}).get("leave_one_out_weights") or {}
    conf = diag.get("confounder_sensitivity") or {}
    hang = conf.get("hangtime_strip") or {}
    lines += [
        "",
        "## Diagnostics — rank stability & confounders",
        "",
        f"- Bootstrap Kendall τ (capability ranks): `{stab.get('mean_kendall_tau')}` "
        f"CI95 [{stab.get('ci_low')}, {stab.get('ci_high')}] · top1 retention `{stab.get('top1_retention_rate')}`",
        f"- Leave-one-out weights: min τ `{loo.get('min_kendall_tau')}` · top1 flips `{loo.get('top1_flip_count')}` "
        f"(baseline top1 `{loo.get('baseline_top1')}`)",
        f"- Hang-time strip proxy Kendall(incentive ranks, accepted ranks) = "
        f"`{hang.get('kendall_incentive_vs_accepted_ranks')}`",
        f"- Self-report model ids: {(conf.get('self_report_model_ids') or {}).get('impact')}",
        "",
    ]
    hhi_rows = ((conf.get("fleet_hhi_vs_capability") or {}).get("rows")) or []
    if hhi_rows:
        lines += [
            "| Model | HHI | Cap. rel. rank | High conc. |",
            "| --- | ---: | ---: | --- |",
        ]
        for row in hhi_rows[:12]:
            lines.append(
                f"| {row.get('id')} | {row.get('hhi')} | {row.get('capability_relative_rank')} | "
                f"{'yes' if row.get('high_concentration') else 'no'} |"
            )
        lines.append("")

    cov2 = report.get("coverage") or {}
    estimated = cov2.get("estimated_fields") or []
    if estimated:
        lines += [
            "## Estimated from public data (proxies)",
            "",
        ]
        for m in estimated:
            lines.append(f"- `{m}`")
        pe = (report.get("diagnostics") or {}).get("public_estimates") or {}
        attr = pe.get("lean_attribution_sample") or {}
        if attr:
            lines += [
                "",
                (
                    f"- Lean attribution sample `{attr.get('sample_id')}`: "
                    f"signed={attr.get('signed_files')} unsigned={attr.get('unsigned_files')} "
                    f"(signed share `{attr.get('signed_share')}`); by-model files "
                    f"`{attr.get('by_model_file_counts')}`"
                ),
                f"- _{attr.get('note')}_",
            ]
        commit = pe.get("commit_model_sample") or {}
        if commit:
            top = list((commit.get("by_model_commit_counts") or {}).items())[:8]
            win = commit.get("model_tag_share_in_window")
            win_bit = f"; window share `{win}`" if win is not None else ""
            lines += [
                "",
                (
                    f"- Commit Model: sample `{commit.get('sample_id')}`: "
                    f"tagged={commit.get('n_commits_with_model')}/"
                    f"{commit.get('n_commits_scanned')} "
                    f"(life share `{commit.get('model_tag_share')}`{win_bit}); top `{top}`"
                ),
                f"- _{commit.get('note')}_",
            ]
        conc = pe.get("board_commit_concordance") or {}
        if conc.get("spearman"):
            sp = conc["spearman"]
            gaps = conc.get("largest_rank_gaps") or []
            gap_s = ", ".join(
                f"{g.get('id')} Δrank={g.get('rank_gap')}" for g in gaps[:5]
            )
            lines += [
                "",
                (
                    f"- Board↔commit Model concordance: Spearman ρ=`{sp.get('rho')}` "
                    f"(n={sp.get('n')}, CI95=[{sp.get('ci_low')}, {sp.get('ci_high')}]); "
                    f"largest gaps: {gap_s}"
                ),
                f"- _{conc.get('note')}_",
            ]
        stage = cov2.get("stage_gate_mapping") or {}
        if stage:
            lines += [
                "",
                (
                    f"- Stage-gate map: ran→`{stage.get('ran')}`, "
                    f"checked→`{stage.get('checked')}`, "
                    f"adopted→`{stage.get('adopted')}`, "
                    f"scientifically_accepted→`{stage.get('scientifically_accepted')}`"
                ),
            ]
        harness = pe.get("model_harness_sample") or {}
        if harness.get("n_models"):
            tops = []
            for mid, row in list((harness.get("by_model") or {}).items())[:6]:
                tops.append(f"{mid}:{row.get('top')}")
            lines += [
                "",
                (
                    f"- Model×Harness sample `{harness.get('sample_id')}`: "
                    f"n_models={harness.get('n_models')}; tops `{tops}`"
                ),
                f"- _{harness.get('note')}_",
            ]
        ctrl = pe.get("controlled_capability_proxy") or cov2.get("controlled_capability_proxy") or {}
        if ctrl:
            lines += [
                "",
                (
                    f"- Controlled-capability proxy: `{ctrl.get('instrument')}` "
                    f"({len(ctrl.get('models_with_lean') or [])} models); "
                    f"maps to `{ctrl.get('maps_to_spec')}`"
                ),
                f"- _{ctrl.get('note')}_",
            ]
        lines.append("")
    missing = cov2.get("missing_fields") or []
    if missing:
        lines += [
            "## Still missing (no public substitute)",
            "",
        ]
        for m in missing:
            lines.append(f"- `{m}`")
        lines.append("")

    oe = report.get("open_ended") or {}
    lines += [
        "",
        "## Open-ended track (L3)",
        "",
        f"- Status: `{oe.get('status')}`",
        f"- {(oe.get('note') or '')}",
        "",
    ]
    proxy = oe.get("proxy") or {}
    if proxy:
        elo = proxy.get("elo") or {}
        lines += [
            "### Capability pairwise proxy (not L3)",
            "",
            f"- Votes: `{proxy.get('n_votes')}` · status `{proxy.get('status')}`",
            f"- Proxy Elo ranking: {', '.join((elo.get('ranking') or [])[:8]) or '—'}",
            f"- _{proxy.get('note')}_",
            "",
        ]
    if report.get("warnings"):
        lines += ["## Warnings", ""]
        for w in report["warnings"]:
            lines.append(f"- {w}")
        lines.append("")

    lines += [
        "## Ledgers",
        "",
        f"- Responsibility signer: `{report['ledgers']['responsibility'].get('signer')}`",
        f"- Credits rule: `{report['ledgers']['credits'].get('rule')}`",
        "",
    ]
    return "\n".join(lines)
