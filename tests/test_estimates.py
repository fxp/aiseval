import json
from pathlib import Path

from aiseval.estimates import (
    board_commit_model_concordance,
    estimate_attribution_from_sample,
    estimate_commit_model_from_sample,
    estimate_desk_tokens_and_usd,
    estimate_harness_from_sample,
    proxy_pairwise_from_capability,
)
from aiseval.openended import open_ended_rubric_template
from aiseval.score import score_snapshot

ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT / "examples" / "goldbach_full_snapshot.json"
ATTR = ROOT / "examples" / "public_attribution_sample.json"
COMMIT = ROOT / "examples" / "public_commit_model_sample.json"
HARNESS = ROOT / "examples" / "public_model_harness_sample.json"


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
    if out.get("model_tag_share_in_window") is not None:
        assert float(out["model_tag_share_in_window"]) >= float(out["model_tag_share"])


def test_board_commit_concordance():
    models = [
        {"id": "a", "accepted": 100},
        {"id": "b", "accepted": 50},
        {"id": "c", "accepted": 10},
    ]
    commits = {"a": 10, "b": 50, "c": 100, "unknown": 9}
    out = board_commit_model_concordance(models, commits)
    assert out["n_overlap"] == 3
    assert out["spearman"]["rho"] < 0  # inverted ranks
    assert any(abs(r["rank_gap"]) >= 2 for r in out["rows"])


def test_harness_sample_and_rubric_template():
    sample = json.loads(HARNESS.read_text(encoding="utf-8"))
    out = estimate_harness_from_sample(sample)
    assert out["n_models"] >= 12
    assert out["by_model"]["gpt-6"]["top"] == "codex"
    rub = open_ended_rubric_template()
    assert rub["status"] == "template_only"
    assert "human_signer_named" in rub["leaves"]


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
    assert "board_vs_commit_model_concordance" in report["coverage"]["estimated_fields"]
    assert "per_proof_model_header_in_lean_repo" in report["coverage"]["missing_fields"]
    commit = report["diagnostics"]["public_estimates"]["commit_model_sample"]
    assert commit["sample_id"].startswith("public-commit-model")
    assert commit["n_commits_with_model"] > 0
    conc = report["diagnostics"]["public_estimates"]["board_commit_concordance"]
    assert conc["n_overlap"] >= 3
    assert conc["spearman"]["rho"] is not None
    assert report["coverage"].get("stage_gate_mapping", {}).get("ran")
    assert report["diagnostics"]["public_estimates"]["model_harness_sample"]["n_models"] >= 12
    assert report["open_ended"].get("rubric_template", {}).get("status") == "template_only"
    assert report["coverage"].get("controlled_capability_proxy", {}).get("instrument")
