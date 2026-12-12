import json
from pathlib import Path

import pytest

from aiseval.score import CAPABILITY_WEIGHTS, DISCLAIMER, score_snapshot
from aiseval.validate import ValidationError, validate_snapshot

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples" / "goldbach_demo.json"
FULL = ROOT / "examples" / "goldbach_full_snapshot.json"


def test_fixture_validates():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    warnings = validate_snapshot(data)
    assert isinstance(warnings, list)


def test_score_no_single_iq_field():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    report = score_snapshot(data)
    assert report["standard"] == "aiseval"
    assert report["disclaimer"] == DISCLAIMER
    assert "iq" not in json.dumps(report).lower() or "not an iq" in report["axes"]["A"]["note"].lower()
    assert set(report["ledgers"]) == {"recognition", "credits", "responsibility"}
    assert set(report["axes"]) == {"A", "B", "C"}
    assert report["formula"]["capability_composite"] == "v2"
    assert report["formula"]["weights"] == CAPABILITY_WEIGHTS
    # M4 should show extreme concentration
    b_rows = {r["id"]: r["B"] for r in report["axes"]["B"]["rows"]}
    assert b_rows["minimax-m4"]["top_account"] == "saladday"
    assert b_rows["minimax-m4"]["top_account_share"] >= 0.85
    # incentive vs lean correlation should exist
    sens = report["axes"]["C"]["sensitivity"]
    assert sens["spearman_incentive_vs_external_lean"] is not None


def test_full_snapshot_v2_and_efficiency():
    data = json.loads(FULL.read_text(encoding="utf-8"))
    report = score_snapshot(data)
    assert len(report["axes"]["A"]["rows"]) == 12
    assert report["coverage"]["token_data_models"] == ["minimax-m4"]
    assert "per_model_desk_tokens" in report["coverage"]["estimated_fields"]
    assert "live_write_probe_battery_on_production_desk" in report["coverage"]["missing_fields"]
    assert report["efficiency_channel"]["rows"]
    assert all(r.get("desk_tokens_total") is not None for r in report["efficiency_channel"]["rows"])
    assert (report.get("open_ended") or {}).get("proxy", {}).get("status") == "proxy_only"
    # Sparse models without Lean/deep must not win on zero cuts alone.
    raw = {r["id"]: r["capability_raw_for_ranking_only"] for r in report["axes"]["A"]["rows"]}
    assert raw["gemini-3.1-pro"] == 0.0
    # Efficiency channel keeps desk tokens out of capability weights.
    assert "desk_tokens" in report["formula"]["excludes"]
    m4 = next(r for r in report["efficiency_channel"]["rows"] if r["id"] == "minimax-m4")
    assert m4["desk_tokens_total"] == 500_000_000_000
    assert m4["accepted_per_TB"] is not None
    assert m4["lean_correct_per_usd"] is not None
    # Axis C exposes hang-time intensity proxy.
    c_m4 = next(r for r in report["axes"]["C"]["rows"] if r["id"] == "minimax-m4")
    assert c_m4["C"]["points_per_accepted"] is not None


def test_duplicate_model_rejected():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["models"].append(dict(data["models"][0]))
    with pytest.raises(ValidationError, match="duplicate"):
        validate_snapshot(data)
