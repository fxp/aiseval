"""Pure metric helpers for AISEval axes (stdlib only)."""

from __future__ import annotations

import random
from typing import Any


def safe_div(n: float, d: float) -> float | None:
    if d == 0:
        return None
    return n / d


def pct(n: float, d: float, digits: int = 1) -> float | None:
    v = safe_div(n, d)
    if v is None:
        return None
    return round(100 * v, digits)


def hhi(shares: list[float]) -> float:
    """Herfindahl–Hirschman index on shares that sum to ~1."""
    return round(sum(s * s for s in shares), 4)


def max_share(counts: dict[str, int]) -> tuple[str | None, float | None, int]:
    if not counts:
        return None, None, 0
    total = sum(counts.values())
    if total <= 0:
        return None, None, 0
    top, n = max(counts.items(), key=lambda kv: kv[1])
    return top, round(n / total, 4), total


def rank_map(values: dict[str, float], *, higher_is_better: bool = True) -> dict[str, int]:
    items = sorted(values.items(), key=lambda kv: kv[1], reverse=higher_is_better)
    out: dict[str, int] = {}
    rank = 0
    prev: float | None = None
    for i, (k, v) in enumerate(items, start=1):
        if prev is None or v != prev:
            rank = i
            prev = v
        out[k] = rank
    return out


def spearman(xs: dict[str, float], ys: dict[str, float]) -> float | None:
    """Spearman rank correlation on shared keys. Returns None if < 3 keys."""
    detail = spearman_detail(xs, ys, bootstrap=0)
    return None if detail is None else detail["rho"]


def spearman_detail(
    xs: dict[str, float],
    ys: dict[str, float],
    *,
    bootstrap: int = 1000,
    seed: int = 42,
    alpha: float = 0.05,
) -> dict[str, Any] | None:
    """Spearman ρ with optional percentile bootstrap CI (stdlib only)."""
    keys = sorted(set(xs) & set(ys))
    n = len(keys)
    if n < 3:
        return None
    rx = rank_map({k: xs[k] for k in keys})
    ry = rank_map({k: ys[k] for k in keys})
    d2 = sum((rx[k] - ry[k]) ** 2 for k in keys)
    rho = round(1 - (6 * d2) / (n * (n * n - 1)), 4)
    out: dict[str, Any] = {"rho": rho, "n": n, "ci_low": None, "ci_high": None, "method": "point"}
    if bootstrap <= 0 or n < 4:
        return out

    rng = random.Random(seed)
    samples: list[float] = []
    for _ in range(bootstrap):
        draw = [keys[rng.randrange(n)] for _ in range(n)]
        # With-replacement resample of pairs; need ≥3 unique for a defined ρ.
        uniq = sorted(set(draw))
        if len(uniq) < 3:
            continue
        xs_b = {k: xs[k] for k in draw}
        ys_b = {k: ys[k] for k in draw}
        # Collapse duplicate keys by last draw value (same as original).
        xs_u = {k: xs_b[k] for k in uniq}
        ys_u = {k: ys_b[k] for k in uniq}
        r = spearman(xs_u, ys_u)
        if r is not None:
            samples.append(r)
    if len(samples) < 30:
        return out
    samples.sort()
    lo_i = int((alpha / 2) * (len(samples) - 1))
    hi_i = int((1 - alpha / 2) * (len(samples) - 1))
    out["ci_low"] = round(samples[lo_i], 4)
    out["ci_high"] = round(samples[hi_i], 4)
    out["method"] = f"bootstrap_{bootstrap}"
    out["bootstrap_ok"] = len(samples)
    return out


def kendall_tau(xs: dict[str, float], ys: dict[str, float]) -> float | None:
    """Kendall τ-a on shared keys (competition ranks). None if < 3 keys."""
    keys = sorted(set(xs) & set(ys))
    n = len(keys)
    if n < 3:
        return None
    rx = rank_map({k: xs[k] for k in keys})
    ry = rank_map({k: ys[k] for k in keys})
    concord = 0
    discord = 0
    for i in range(n):
        for j in range(i + 1, n):
            a = keys[i]
            b = keys[j]
            dx = rx[a] - rx[b]
            dy = ry[a] - ry[b]
            if dx == 0 or dy == 0:
                continue
            if dx * dy > 0:
                concord += 1
            else:
                discord += 1
    denom = concord + discord
    if denom == 0:
        return 1.0
    return round((concord - discord) / denom, 4)


def relative_ranks(values: dict[str, float], *, higher_is_better: bool = True) -> dict[str, float]:
    """Map values to 0–100 relative ranks with ties sharing the average slot."""
    if not values:
        return {}
    items = sorted(values.items(), key=lambda kv: kv[1], reverse=higher_is_better)
    n = len(items)
    # average rank for ties
    i = 0
    raw: dict[str, float] = {}
    while i < n:
        j = i
        while j + 1 < n and items[j + 1][1] == items[i][1]:
            j += 1
        avg = (i + j) / 2
        score = 100.0 if n == 1 else 100 * (n - 1 - avg) / (n - 1)
        for k in range(i, j + 1):
            raw[items[k][0]] = round(score, 1)
        i = j + 1
    return raw


def _parse_token_count(raw: Any) -> float | None:
    """Parse integers or strings like '1.39m' / '69.04k' into absolute token counts."""
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    s = str(raw).strip().lower().replace(",", "")
    if not s:
        return None
    mult = 1.0
    if s.endswith("m"):
        mult = 1_000_000.0
        s = s[:-1]
    elif s.endswith("k"):
        mult = 1_000.0
        s = s[:-1]
    try:
        return float(s) * mult
    except ValueError:
        return None


def axis_a_bundle(model: dict[str, Any]) -> dict[str, Any]:
    accepted = int(model.get("accepted", 0))
    prove = int(model.get("prove", 0))
    verify = int(model.get("verify", 0))
    refute = int(model.get("refute", 0))
    cuts = model.get("cuts")
    cut_pct = model.get("cut_pct")
    if cut_pct is None and cuts is not None and accepted + int(cuts) > 0:
        cut_pct = pct(float(cuts), float(accepted) + float(cuts))
    med_novel = model.get("median_novel_long_lines")
    big_copy = model.get("big_proof_copy_pct")
    reuse_pct = model.get("reuse_pct")
    reuse_depth = model.get("reuse_depth_max")
    milestone = model.get("milestone_closure_count")
    lean = model.get("external_lean")
    lean_pct = None
    lean_correct = None
    lean_n = None
    if isinstance(lean, dict) and lean.get("n"):
        lean_n = int(lean["n"])
        lean_correct = int(lean.get("correct", 0))
        lean_pct = pct(float(lean_correct), float(lean_n))

    tokens = model.get("tokens") if isinstance(model.get("tokens"), dict) else {}
    desk_tokens = tokens.get("tokens_total")
    accepted_per_tb = None
    if desk_tokens:
        accepted_per_tb = round(accepted / (float(desk_tokens) / 1e12), 4)

    ext_cost = model.get("external_cost") if isinstance(model.get("external_cost"), dict) else {}
    mb_cost = ext_cost.get("mathbench_cost_per_cell_usd")
    mb_tok = ext_cost.get("mathbench_output_tokens_per_cell")
    lean_per_usd = None
    lean_per_mtok = None
    if lean_correct is not None and mb_cost:
        lean_per_usd = round(lean_correct / float(mb_cost), 3)
    if lean_correct is not None and mb_tok:
        lean_per_mtok = round(lean_correct / (float(mb_tok) / 1e6), 3)

    pb = ext_cost.get("proofbench") if isinstance(ext_cost.get("proofbench"), dict) else {}
    pb_tokens = _parse_token_count(pb.get("tokens_per_test"))

    return {
        "accepted": accepted,
        "prove": prove,
        "verify": verify,
        "refute": refute,
        "cuts": cuts,
        "cut_pct": cut_pct,
        "role_split": {
            "prove_pct": pct(prove, accepted) if accepted else None,
            "verify_pct": pct(verify, accepted) if accepted else None,
            "refute_pct": pct(refute, accepted) if accepted else None,
        },
        "median_novel_long_lines": med_novel,
        "big_proof_copy_pct": big_copy,
        "reuse_pct": reuse_pct,
        "reuse_depth_max": reuse_depth,
        "milestone_closure_count": milestone,
        "external_lean_pct": lean_pct,
        "external_lean": lean,
        "efficiency": {
            "desk_tokens_total": desk_tokens,
            "desk_tokens_source": tokens.get("source"),
            "desk_tokens_confidence": tokens.get("confidence"),
            "accepted_per_TB": accepted_per_tb,
            "mathbench_cost_per_cell_usd": mb_cost,
            "mathbench_output_tokens_per_cell": mb_tok,
            "lean_correct_per_usd": lean_per_usd,
            "lean_correct_per_MTok": lean_per_mtok,
            "proofbench_acc": pb.get("acc"),
            "proofbench_cost_usd": pb.get("cost_usd"),
            "proofbench_tokens_per_test": pb_tokens,
            "note": (
                "Desk token totals are almost never public; MathBench/ProofBench costs are "
                "external same-condition proxies and MUST NOT be treated as Goldbach desk spend."
            ),
        },
    }


def axis_b_bundle(model: dict[str, Any]) -> dict[str, Any]:
    accounts = model.get("accounts") or {}
    if isinstance(accounts, dict):
        counts = {k: int(v) for k, v in accounts.items()}
    else:
        counts = {}
    top, share, total = max_share(counts)
    # Prefer explicit concentration fields when account census is only a proxy.
    if model.get("accounts_top_share") is not None and share is None:
        share = round(float(model["accounts_top_share"]) / 100.0, 4)
    shares = [c / total for c in counts.values()] if total else []
    model_hhi = hhi(shares) if shares else None
    if model.get("accounts_hhi") is not None:
        model_hhi = float(model["accounts_hhi"])
    harness = model.get("harness") or {}
    return {
        "n_accounts": len(counts),
        "n_submissions": total,
        "top_account": top,
        "top_account_share": share,
        "hhi": model_hhi,
        "harness": harness,
        "fleet_label": model.get("fleet_label"),
    }


def axis_c_bundle(model: dict[str, Any], *, incentive_key: str = "incentive_points") -> dict[str, Any]:
    accepted = int(model.get("accepted", 0))
    points = model.get(incentive_key)
    pts_per = None
    if points is not None and accepted > 0:
        pts_per = round(float(points) / accepted, 2)
    cuts = model.get("cuts")
    cut_rate = None
    if cuts is not None and accepted + int(cuts) > 0:
        cut_rate = pct(float(cuts), float(accepted) + float(cuts))
    return {
        "incentive_points": points,
        "accepted": accepted,
        "points_per_accepted": pts_per,
        "cuts": cuts,
        "cut_rate_pct": cut_rate,
        "incentive_rank_hint": model.get("incentive_rank"),
        "hangtime_contaminated": bool(model.get("hangtime_contaminated", True)),
    }
