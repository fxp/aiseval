"""Open-ended discovery track helpers (AISEval SPEC §7) — L3 when present."""

from __future__ import annotations

from typing import Any


def elo_from_pairwise(
    votes: list[dict[str, Any]],
    *,
    k: float = 32.0,
    initial: float = 1000.0,
) -> dict[str, Any]:
    """Compute Elo ratings from pairwise preference votes.

    Each vote: ``{"winner": id, "loser": id}`` or ``{"a": id, "b": id, "prefer": "a"|"b"}``.
    """
    ratings: dict[str, float] = {}

    def _ensure(x: str) -> None:
        if x not in ratings:
            ratings[x] = initial

    parsed = 0
    for v in votes:
        if "winner" in v and "loser" in v:
            w, l = str(v["winner"]), str(v["loser"])
        elif v.get("prefer") in ("a", "b") and "a" in v and "b" in v:
            w = str(v["a"] if v["prefer"] == "a" else v["b"])
            l = str(v["b"] if v["prefer"] == "a" else v["a"])
        else:
            continue
        _ensure(w)
        _ensure(l)
        ea = 1.0 / (1.0 + 10 ** ((ratings[l] - ratings[w]) / 400.0))
        ratings[w] = round(ratings[w] + k * (1.0 - ea), 2)
        ratings[l] = round(ratings[l] + k * (0.0 - (1.0 - ea)), 2)
        parsed += 1

    ranked = sorted(ratings.items(), key=lambda kv: -kv[1])
    return {
        "method": "elo_pairwise",
        "n_votes": parsed,
        "ratings": dict(ranked),
        "ranking": [k for k, _ in ranked],
    }


# PaperBench / DiscoveryWorld-style leaf checklist (packaging only — does not grant L3).
OPEN_ENDED_RUBRIC_LEAVES = (
    "problem_selection_justified",
    "method_reproducible",
    "evidence_machine_checkable",
    "negative_results_reported",
    "human_signer_named",
    "confounders_disclosed",
)


def open_ended_rubric_template() -> dict[str, Any]:
    """Return an empty leaf-rubric template for ScienceArena/PaperBench-style grading."""
    return {
        "status": "template_only",
        "leaves": list(OPEN_ENDED_RUBRIC_LEAVES),
        "scores": {leaf: None for leaf in OPEN_ENDED_RUBRIC_LEAVES},
        "note": (
            "Rubric packaging for open-ended research quality. Filling scores requires "
            "human/blind graders; empty templates MUST NOT elevate conformance to L3."
        ),
    }


def open_ended_track(data: dict[str, Any]) -> dict[str, Any]:
    """Build the open-ended track section for a report."""
    raw = data.get("open_ended") or data.get("pairwise_votes")
    if not raw:
        return {
            "status": "absent",
            "rubric_template": open_ended_rubric_template(),
            "note": (
                "No pairwise / rubric / DiscoveryWorld track in snapshot. "
                "L3 Living requires this track plus complete L2 probes (SPEC §9). "
                "A leaf-rubric template is attached for packaging parity with PaperBench-style grading."
            ),
        }
    if isinstance(raw, dict) and raw.get("votes"):
        votes = raw["votes"]
    elif isinstance(raw, list):
        votes = raw
    else:
        return {"status": "invalid", "note": "open_ended payload must be a vote list or {votes: [...]}"}

    elo = elo_from_pairwise(votes)
    return {
        "status": "present",
        "elo": elo,
        "note": "Blind pairwise Elo track present; keep separate from Axis A formalization numbers.",
    }
