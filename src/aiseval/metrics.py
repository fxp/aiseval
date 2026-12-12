"""Pure metric helpers for AISEval axes (stdlib only)."""

from __future__ import annotations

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
    keys = sorted(set(xs) & set(ys))
    n = len(keys)
    if n < 3:
        return None
    rx = rank_map({k: xs[k] for k in keys})
    ry = rank_map({k: ys[k] for k in keys})
    d2 = sum((rx[k] - ry[k]) ** 2 for k in keys)
    return round(1 - (6 * d2) / (n * (n * n - 1)), 4)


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


def axis_a_bundle(model: dict[str, Any]) -> dict[str, Any]:
    accepted = int(model.get("accepted", 0))
    prove = int(model.get("prove", 0))
    verify = int(model.get("verify", 0))
    refute = int(model.get("refute", 0))
    med_novel = model.get("median_novel_long_lines")
    big_copy = model.get("big_proof_copy_pct")
    reuse_pct = model.get("reuse_pct")
    reuse_depth = model.get("reuse_depth_max")
    milestone = model.get("milestone_closure_count", 0)
    lean = model.get("external_lean")
    lean_pct = None
    if isinstance(lean, dict) and lean.get("n"):
        lean_pct = pct(float(lean.get("correct", 0)), float(lean["n"]))
    return {
        "accepted": accepted,
        "prove": prove,
        "verify": verify,
        "refute": refute,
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
    }


def axis_b_bundle(model: dict[str, Any]) -> dict[str, Any]:
    accounts = model.get("accounts") or {}
    if isinstance(accounts, dict):
        counts = {k: int(v) for k, v in accounts.items()}
    else:
        counts = {}
    top, share, total = max_share(counts)
    shares = [c / total for c in counts.values()] if total else []
    harness = model.get("harness") or {}
    return {
        "n_accounts": len(counts),
        "n_submissions": total,
        "top_account": top,
        "top_account_share": share,
        "hhi": hhi(shares) if shares else None,
        "harness": harness,
        "fleet_label": model.get("fleet_label"),
    }


def axis_c_bundle(model: dict[str, Any], *, incentive_key: str = "incentive_points") -> dict[str, Any]:
    return {
        "incentive_points": model.get(incentive_key),
        "accepted": int(model.get("accepted", 0)),
        "incentive_rank_hint": model.get("incentive_rank"),
        "hangtime_contaminated": bool(model.get("hangtime_contaminated", True)),
    }
