import json
from pathlib import Path

import pytest

from aiseval.score import DISCLAIMER, score_snapshot
from aiseval.validate import ValidationError, validate_snapshot

FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "goldbach_demo.json"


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
    # M4 should show extreme concentration
    b_rows = {r["id"]: r["B"] for r in report["axes"]["B"]["rows"]}
    assert b_rows["minimax-m4"]["top_account"] == "saladday"
    assert b_rows["minimax-m4"]["top_account_share"] >= 0.85
    # incentive vs lean correlation should exist
    sens = report["axes"]["C"]["sensitivity"]
    assert sens["spearman_incentive_vs_external_lean"] is not None


def test_duplicate_model_rejected():
    data = json.loads(FIXTURE.read_text(encoding="utf-8"))
    data["models"].append(dict(data["models"][0]))
    with pytest.raises(ValidationError, match="duplicate"):
        validate_snapshot(data)
