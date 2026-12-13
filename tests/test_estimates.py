import json
from pathlib import Path

from aiseval.estimates import (
    estimate_attribution_from_sample,
    estimate_commit_model_from_sample,
    estimate_desk_tokens_and_usd,
    proxy_pairwise_from_capability,
)
from aiseval.score import score_snapshot

ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT / "examples" / "goldbach_full_snapshot.json"
ATTR = ROOT / "examples" / "public_attribution_sample.json"
COMMIT = ROOT / "examples" / "public_commit_model_sample.json"


def test_token_usd_estimates_cover_board():
    data = json.loads(FULL.read_text(encoding="utf-8"))
    out = estimate_desk_tokens_and_usd(data["models"])
    assert out["anchor"]["model"] == "minimax-m4"
    assert len(out["rows"]) == 12
    m4 = next(r for r in out["rows"] if r["id"] == "minimax-m4")
    assert m4["desk_tokens_est"] == 500_000_000_000
    neon = next(r for r in out["rows"] if r["id"] == "gemini-4-neon")
    assert neon["desk_tokens_est"] > 0
    assert neon["desk_usd_est"] is not None


def test_attribution_sample():
    sample = json.loads(ATTR.read_text(encoding="utf-8"))
    out = estimate_attribution_from_sample(sample)
    assert out["signed_files"] == 1026
    assert out["by_model_file_counts"]["gpt-6.2-sol"] == 170


def test_commit_model_sample():
    sample = json.loads(COMMIT.read_text(encoding="utf-8"))
    out = estimate_commit_model_from_sample(sample)
    assert out["n_commits_with_model"] >= 4000
    assert out["by_model_commit_counts"]["gemini-4-neon"] > 0
    assert 0 < float(out["model_tag_share"]) < 1


def test_proxy_pairwise_not_l3():
    ranks = {"a": 100.0, "b": 50.0, "c": 0.0}
    proxy = proxy_pairwise_from_capability(ranks, top_n=3)
    assert proxy["status"] == "proxy_only"
    assert proxy["n_votes"] == 3
    assert proxy["elo"]["ranking"][0] == "a"
    report = score_snapshot(json.loads(FULL.read_text(encoding="utf-8")))
    assert report["conformance"] == "L2"
    assert report["open_ended"]["proxy"]["n_votes"] > 0
    assert report["open_ended"]["proxy"]["elo"]["ranking"]
    # Models without bench intensity should not default to scale=1.0 when peers exist.
    gpt6 = next(r for r in report["efficiency_channel"]["rows"] if r["id"] == "gpt-6")
    assert gpt6["desk_tokens_method"] == "median_known_bench_scale_vs_m4"
    assert gpt6["desk_usd_est"] is not None
    assert "per_proof_model_from_public_commit_messages" in report["coverage"]["estimated_fields"]
    assert "per_proof_model_header_in_lean_repo" in report["coverage"]["missing_fields"]
    commit = report["diagnostics"]["public_estimates"]["commit_model_sample"]
    assert commit["sample_id"].startswith("public-commit-model")
    assert commit["n_commits_with_model"] > 0
