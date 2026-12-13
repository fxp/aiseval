"""Public-data estimators for fields the desk does not publish.

All outputs are labeled estimates/proxies and MUST stay in the efficiency /
diagnostics channels — never Axis A capability raw.
"""

from __future__ import annotations

from typing import Any

from .metrics import _parse_token_count


def _m4_anchor(models: list[dict[str, Any]]) -> dict[str, float] | None:
    for m in models:
        if m.get("id") != "minimax-m4":
            continue
        tok = (m.get("tokens") or {}).get("tokens_total")
        acc = int(m.get("accepted") or 0)
        if tok and acc > 0:
            return {
                "tokens_total": float(tok),
                "accepted": float(acc),
                "tokens_per_accepted": float(tok) / acc,
            }
    return None


def _scale_vs_m4(
    model: dict[str, Any],
    m4: dict[str, Any],
    *,
    median_known_scale: float | None = None,
) -> tuple[float, str]:
    """Relative tokens-per-accepted scale vs M4 from ProofBench, else MathBench, else median."""
    m4_pb = ((m4.get("external_cost") or {}).get("proofbench") or {})
    m_pb = ((model.get("external_cost") or {}).get("proofbench") or {})
    m4_pb_t = _parse_token_count(m4_pb.get("tokens_per_test"))
    m_pb_t = _parse_token_count(m_pb.get("tokens_per_test"))
    if m4_pb_t and m_pb_t and m4_pb_t > 0:
        return m_pb_t / m4_pb_t, "proofbench_tokens_per_test_vs_m4"

    m4_mb = (m4.get("external_cost") or {}).get("mathbench_output_tokens_per_cell")
    m_mb = (model.get("external_cost") or {}).get("mathbench_output_tokens_per_cell")
    if m4_mb and m_mb and float(m4_mb) > 0:
        return float(m_mb) / float(m4_mb), "mathbench_output_tokens_vs_m4"

    if median_known_scale is not None:
        return float(median_known_scale), "median_known_bench_scale_vs_m4"
    return 1.0, "m4_tokens_per_accepted_prior"


def _implied_usd_per_mtok(models: list[dict[str, Any]]) -> list[float]:
    out: list[float] = []
    for m in models:
        ext = m.get("external_cost") or {}
        mb_cost = ext.get("mathbench_cost_per_cell_usd")
        mb_tok = ext.get("mathbench_output_tokens_per_cell")
        if mb_cost and mb_tok and float(mb_tok) > 0:
            out.append(float(mb_cost) / (float(mb_tok) / 1e6))
    return out


def estimate_desk_tokens_and_usd(models: list[dict[str, Any]]) -> dict[str, Any]:
    """Estimate per-model desk tokens and USD from M4 self-report + external benches."""
    anchor = _m4_anchor(models)
    if not anchor:
        return {"rows": [], "note": "No M4 token anchor; cannot estimate desk tokens."}

    m4_row = next(m for m in models if m.get("id") == "minimax-m4")
    known_scales: list[float] = []
    for m in models:
        if m.get("id") == "minimax-m4":
            continue
        scale, method = _scale_vs_m4(m, m4_row, median_known_scale=None)
        if method != "m4_tokens_per_accepted_prior":
            known_scales.append(scale)
    known_scales.sort()
    median_scale = known_scales[len(known_scales) // 2] if known_scales else None
    usd_rates = sorted(_implied_usd_per_mtok(models))
    median_usd_per_mtok = usd_rates[len(usd_rates) // 2] if usd_rates else None

    rows: list[dict[str, Any]] = []
    for m in models:
        mid = m["id"]
        acc = int(m.get("accepted") or 0)
        scale, method = _scale_vs_m4(m, m4_row, median_known_scale=median_scale)
        if mid == "minimax-m4":
            tokens = anchor["tokens_total"]
            conf = "self_report"
            method = "saladday_zhihu_500B"
        else:
            tokens = acc * anchor["tokens_per_accepted"] * scale
            conf = "estimate"
        # USD: prefer MathBench implied $/MTok applied to estimated desk tokens.
        ext = m.get("external_cost") or {}
        mb_cost = ext.get("mathbench_cost_per_cell_usd")
        mb_tok = ext.get("mathbench_output_tokens_per_cell")
        usd = None
        usd_method = None
        if mb_cost and mb_tok and float(mb_tok) > 0:
            usd_per_mtok = float(mb_cost) / (float(mb_tok) / 1e6)
            usd = tokens / 1e6 * usd_per_mtok
            usd_method = "mathbench_implied_usd_per_MTok_x_est_tokens"
        elif mb_cost and acc > 0:
            usd = acc * float(mb_cost)
            usd_method = "accepted_x_mathbench_cost_per_cell"
        pb = ext.get("proofbench") if isinstance(ext.get("proofbench"), dict) else {}
        if usd is None and pb.get("cost_usd") is not None and acc > 0:
            usd = acc * float(pb["cost_usd"])
            usd_method = "accepted_x_proofbench_cost_usd"
        if usd is None and median_usd_per_mtok is not None:
            usd = tokens / 1e6 * median_usd_per_mtok
            usd_method = "median_board_mathbench_usd_per_MTok_x_est_tokens"

        rows.append(
            {
                "id": mid,
                "accepted": acc,
                "desk_tokens_est": round(tokens),
                "desk_tokens_confidence": conf,
                "desk_tokens_method": method,
                "scale_vs_m4_tpa": round(scale, 4),
                "desk_usd_est": None if usd is None else round(usd, 2),
                "desk_usd_method": usd_method,
                "tokens_per_accepted_est": None if acc <= 0 else round(tokens / acc),
            }
        )

    return {
        "anchor": {
            "model": "minimax-m4",
            "tokens_total": anchor["tokens_total"],
            "accepted": anchor["accepted"],
            "tokens_per_accepted": round(anchor["tokens_per_accepted"]),
            "source": "saladday Zhihu 2026-12-09 (500B / ~7 days)",
        },
        "median_known_scale_vs_m4": None if median_scale is None else round(median_scale, 4),
        "median_usd_per_mtok": None if median_usd_per_mtok is None else round(median_usd_per_mtok, 4),
        "rows": rows,
        "note": (
            "Desk token totals other than M4 are extrapolated: "
            "accepted × (M4 tokens/accepted) × (ProofBench or MathBench token intensity vs M4; "
            "else median known scale). "
            "USD uses MathBench implied $/MTok × estimated tokens when available, else board median $/MTok. "
            "These are public-data proxies, not platform /usage ledgers."
        ),
    }


def estimate_attribution_from_sample(sample: dict[str, Any]) -> dict[str, Any]:
    """Normalize a frozen public Lean-tree scan into by-model / signed splits."""
    by_model = dict(sample.get("by_model_file_counts") or {})
    signed = int(sample.get("signed_files") or 0)
    unsigned = int(sample.get("unsigned_files") or 0)
    total = signed + unsigned
    return {
        "sample_id": sample.get("id"),
        "sources": sample.get("sources") or [],
        "n_files": sample.get("n_files"),
        "by_model_file_counts": by_model,
        "signed_files": signed,
        "unsigned_files": unsigned,
        "signed_share": None if total <= 0 else round(signed / total, 4),
        "unsigned_share": None if total <= 0 else round(unsigned / total, 4),
        "mapping": sample.get("mapping") or {},
        "note": sample.get("note")
        or (
            "Public Lean mirrors rarely carry per-proof Model: headers; Authors/Codex lines "
            "and methodology docs are used as attribution proxies."
        ),
    }


def estimate_commit_model_from_sample(sample: dict[str, Any]) -> dict[str, Any]:
    """Normalize a frozen public git-log Model: tally (desk proofs repo)."""
    by_model = dict(sample.get("by_model_commit_counts") or {})
    scanned = int(sample.get("n_commits_scanned") or 0)
    tagged = int(sample.get("n_commits_with_model") or 0)
    share = sample.get("model_tag_share")
    if share is None and scanned > 0:
        share = round(tagged / scanned, 4)
    in_window = sample.get("n_commits_in_window")
    window_share = sample.get("model_tag_share_in_window")
    return {
        "sample_id": sample.get("id"),
        "source": sample.get("source") or {},
        "n_commits_scanned": scanned,
        "n_commits_in_window": in_window,
        "n_commits_with_model": tagged,
        "model_tag_share": share,
        "model_tag_share_in_window": window_share,
        "by_model_commit_counts": by_model,
        "by_kind_commit_counts": dict(sample.get("by_kind_commit_counts") or {}),
        "contributor_hhi_by_model": dict(sample.get("contributor_hhi_by_model") or {}),
        "note": sample.get("note")
        or (
            "Public git commit Model: fields are a partial per-proof attribution proxy; "
            "Lean-file headers remain sparse."
        ),
    }


def estimate_harness_from_sample(sample: dict[str, Any]) -> dict[str, Any]:
    """Normalize a frozen public Model×Harness commit matrix for Axis B."""
    by_model = dict(sample.get("by_model") or {})
    return {
        "sample_id": sample.get("id"),
        "source": sample.get("source") or {},
        "n_models": len(by_model),
        "by_model": by_model,
        "platform_harness_board": sample.get("platform_harness_board") or [],
        "note": sample.get("note")
        or (
            "Public git Harness: fields co-occurring with Model: are the Axis B proxy; "
            "desk API lacks a published model×harness matrix."
        ),
    }


def board_commit_model_concordance(
    models: list[dict[str, Any]],
    commit_counts: dict[str, int],
) -> dict[str, Any]:
    """Compare desk self-report accepted ranks vs public git Model: commit tallies.

    A low Spearman or large rank gaps flag self-report contamination (P4 risk), without
    claiming either source is ground truth.
    """
    from .metrics import rank_map, spearman_detail

    board = {str(m["id"]): int(m.get("accepted") or 0) for m in models if m.get("id")}
    # Drop non-board / unknown labels from commit side for pairwise overlap.
    commits = {k: int(v) for k, v in commit_counts.items() if k in board and k != "unknown"}
    overlap = sorted(set(board) & set(commits))
    if len(overlap) < 3:
        return {
            "n_overlap": len(overlap),
            "spearman": None,
            "rows": [],
            "note": "Insufficient overlapping model ids for board↔commit concordance.",
        }

    board_vals = {k: float(board[k]) for k in overlap}
    commit_vals = {k: float(commits[k]) for k in overlap}
    board_ranks = rank_map(board_vals, higher_is_better=True)
    commit_ranks = rank_map(commit_vals, higher_is_better=True)
    detail = spearman_detail(board_vals, commit_vals)
    rows = []
    for mid in overlap:
        br = board_ranks[mid]
        cr = commit_ranks[mid]
        rows.append(
            {
                "id": mid,
                "board_accepted": board[mid],
                "commit_model_count": commits[mid],
                "board_rank": br,
                "commit_rank": cr,
                "rank_gap": br - cr,
            }
        )
    rows.sort(key=lambda r: (abs(r["rank_gap"]), r["id"]), reverse=True)
    return {
        "n_overlap": len(overlap),
        "spearman": detail,
        "largest_rank_gaps": rows[:8],
        "rows": rows,
        "note": (
            "Spearman between desk self-report accepted counts and public git Model: "
            "commit tallies on overlapping ids. Large |rank_gap| or low ρ is a contamination "
            "signal (P4), not proof of either ledger."
        ),
    }


def proxy_pairwise_from_capability(
    capability_ranks: dict[str, float],
    *,
    top_n: int = 8,
) -> dict[str, Any]:
    """Deterministic pairwise preferences from capability relative ranks (NOT L3 votes)."""
    from .openended import elo_from_pairwise

    ranked = sorted(capability_ranks.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]
    votes: list[dict[str, Any]] = []
    for i, (a, ra) in enumerate(ranked):
        for b, rb in ranked[i + 1 :]:
            if ra == rb:
                continue
            winner, loser = (a, b) if ra > rb else (b, a)
            votes.append(
                {
                    "winner": winner,
                    "loser": loser,
                    "weight": 1.0,
                    "source": "proxy_from_capability_relative_rank",
                }
            )
    elo = elo_from_pairwise(votes) if votes else None
    return {
        "status": "proxy_only",
        "n_votes": len(votes),
        "pairwise_votes": votes,
        "elo": elo,
        "note": (
            "Synthetic pairwise preferences derived from Axis A relative ranks. "
            "This is a reproducibility aid, NOT ScienceArena-style human/blind votes, "
            "and MUST NOT elevate conformance to L3."
        ),
    }
