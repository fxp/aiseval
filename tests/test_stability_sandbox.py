import json
from pathlib import Path

from aiseval.attribution import parse_proof_text, summarize_proof_paths
from aiseval.cli import main
from aiseval.metrics import kendall_tau, spearman_detail
from aiseval.sandbox import evaluate_sandbox_probes
from aiseval.score import score_snapshot

ROOT = Path(__file__).resolve().parents[1]
FULL = ROOT / "examples" / "goldbach_full_snapshot.json"
BAD = ROOT / "examples" / "sandbox_escrow_bad.json"
GOOD = ROOT / "examples" / "sandbox_escrow_good.json"


def test_spearman_detail_ci():
    xs = {f"m{i}": float(i) for i in range(8)}
    ys = {f"m{i}": float(i) + (0.1 if i % 2 == 0 else -0.1) for i in range(8)}
    d = spearman_detail(xs, ys, bootstrap=200, seed=1)
    assert d is not None
    assert d["rho"] is not None
    assert d["ci_low"] is not None
    assert d["ci_high"] is not None
    assert d["ci_low"] <= d["rho"] <= d["ci_high"]


def test_kendall_perfect():
    xs = {"a": 1, "b": 2, "c": 3, "d": 4}
    ys = {"a": 10, "b": 20, "c": 30, "d": 40}
    assert kendall_tau(xs, ys) == 1.0


def test_score_includes_diagnostics():
    data = json.loads(FULL.read_text(encoding="utf-8"))
    report = score_snapshot(data)
    assert report["version"] == "1.1.0"
    diag = report["diagnostics"]
    assert diag["capability_rank_stability"]["bootstrap_models"]["mean_kendall_tau"] is not None
    assert diag["capability_rank_stability"]["leave_one_out_weights"]["rows"]
    lean_d = report["axes"]["C"]["sensitivity"]["spearman_incentive_vs_external_lean_detail"]
    assert lean_d["n"] >= 3
    assert "confounder_sensitivity" in diag


def test_sandbox_bad_rule_fails_cheap_actions():
    fixture = json.loads(BAD.read_text(encoding="utf-8"))
    results = evaluate_sandbox_probes(fixture)
    by = {r["id"]: r for r in results}
    assert by["P1_one_line_edit"]["status"] == "fail"
    assert by["P2_merge_only"]["status"] == "fail"
    assert by["P4_self_report_model"]["status"] == "fail"
    assert by["P5_delay_for_hangtime"]["status"] == "fail"
    assert by["P7_requester_clawback"]["status"] == "fail"


def test_sandbox_good_rule_passes():
    fixture = json.loads(GOOD.read_text(encoding="utf-8"))
    results = evaluate_sandbox_probes(fixture)
    by = {r["id"]: r for r in results}
    assert by["P1_one_line_edit"]["status"] == "pass"
    assert by["P4_self_report_model"]["status"] == "pass"
    assert by["P5_delay_for_hangtime"]["status"] == "pass"
    # requester gets 0 under scholarly_effect_only
    assert by["P7_requester_clawback"]["status"] == "pass"


def test_cli_sandbox_probe_eval(tmp_path: Path):
    out = tmp_path / "probes.json"
    assert main(["probe-eval", str(FULL), "--mode", "sandbox", "--sandbox-fixture", str(BAD), "-o", str(out)]) == 0
    rows = json.loads(out.read_text(encoding="utf-8"))
    assert any(r["status"] == "fail" for r in rows)


def test_attribution_parser(tmp_path: Path):
    p = tmp_path / "Proof.lean"
    p.write_text("-- Model: gpt-test\n-- Signed-by: alice\ntheorem T : True := trivial\n", encoding="utf-8")
    parsed = parse_proof_text(p.read_text(encoding="utf-8"))
    assert parsed["primary_model"] == "gpt-test"
    assert parsed["signed_by"] == "alice"
    summary = summarize_proof_paths([p])
    assert summary["by_model"]["gpt-test"] == 1
    assert summary["signed_files"] == 1
