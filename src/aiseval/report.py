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
        "## Axis A — model capability (relative)",
        "",
        "| Model | Rel. rank | Lean % | Med novel | Big-copy % | Refute | Milestone |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in report["axes"]["A"]["rows"]:
        a = row["A"]
        lean = a.get("external_lean_pct")
        lines.append(
            "| {label} | {rank} | {lean} | {med} | {bc} | {ref} | {ms} |".format(
                label=row["label"],
                rank=row["capability_relative_rank"],
                lean="—" if lean is None else lean,
                med="—" if a.get("median_novel_long_lines") is None else a["median_novel_long_lines"],
                bc="—" if a.get("big_proof_copy_pct") is None else a["big_proof_copy_pct"],
                ref=a.get("refute", 0),
                ms=a.get("milestone_closure_count", 0),
            )
        )

    lines += [
        "",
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
    lines += [
        "",
        "## Axis C — platform mechanism",
        "",
        f"- Spearman(incentive, external Lean) = `{sens.get('spearman_incentive_vs_external_lean')}`",
        f"- Spearman(incentive, accepted) = `{sens.get('spearman_incentive_vs_accepted')}`",
        f"- Spearman(accepted, external Lean) = `{sens.get('spearman_accepted_vs_external_lean')}`",
        "",
        "| Model | Incentive points | Accepted |",
        "| --- | ---: | ---: |",
    ]
    for row in report["axes"]["C"]["rows"]:
        c = row["C"]
        lines.append(
            f"| {row['label']} | {c.get('incentive_points') if c.get('incentive_points') is not None else '—'} | {c.get('accepted', 0)} |"
        )

    ps = report.get("probes", {}).get("summary") or {}
    lines += [
        "",
        "## Probe battery",
        "",
        f"- Failed: {ps.get('failed')} · Passed: {ps.get('passed')} · Not run: {ps.get('not_run')}",
        f"- Battery pass: `{ps.get('battery_pass')}`",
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
