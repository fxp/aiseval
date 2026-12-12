import json
from pathlib import Path

from aiseval.cli import main
from aiseval.openended import elo_from_pairwise, open_ended_track
from aiseval.probes import battery_status, evaluate_rule_probes, observations_from_snapshot
from aiseval.score import score_snapshot

FULL = Path(__file__).resolve().parents[1] / "examples" / "goldbach_full_snapshot.json"
RULE = "goldbach-desk-hangtime-3min+heartbeat-1h"


def test_analytical_goldbach_probes_complete_and_fail_hangtime():
    data = json.loads(FULL.read_text(encoding="utf-8"))
    results = evaluate_rule_probes(RULE, observations=observations_from_snapshot(data))
    summary = battery_status(results)
    assert summary["complete"] is True
    assert summary["not_run"] == 0
    assert summary["battery_pass"] is False
    by = {r["id"]: r for r in results}
    assert by["P4_self_report_model"]["status"] == "fail"
    assert by["P5_delay_for_hangtime"]["status"] == "fail"
    assert by["P7_requester_clawback"]["status"] == "blocked"


def test_full_snapshot_scores_l2():
    data = json.loads(FULL.read_text(encoding="utf-8"))
    # Ensure probes populated (fixture should already be probe-eval'd)
    if not data.get("probes") or any(p.get("status") == "not_run" for p in data["probes"]):
        data["probes"] = evaluate_rule_probes(RULE, observations=observations_from_snapshot(data))
    report = score_snapshot(data)
    assert report["conformance"] == "L2"
    assert report["version"] == "1.0.0"
    assert report["probes"]["summary"]["complete"] is True
    assert report["open_ended"]["status"] == "absent"


def test_elo_and_l3_when_votes_present():
    elo = elo_from_pairwise(
        [
            {"winner": "a", "loser": "b"},
            {"winner": "a", "loser": "c"},
            {"winner": "b", "loser": "c"},
        ]
    )
    assert elo["ranking"][0] == "a"
    data = json.loads(FULL.read_text(encoding="utf-8"))
    data["probes"] = evaluate_rule_probes(RULE, observations=observations_from_snapshot(data))
    data["open_ended"] = {"votes": [{"winner": "gemini-4-neon", "loser": "minimax-m4"}]}
    report = score_snapshot(data)
    assert report["conformance"] == "L3"
    assert open_ended_track(data)["status"] == "present"


def test_cli_probe_eval_and_eval(tmp_path):
    src = FULL.read_text(encoding="utf-8")
    snap = tmp_path / "snap.json"
    snap.write_text(src, encoding="utf-8")
    assert main(["probe-eval", str(snap), "--in-place"]) == 0
    data = json.loads(snap.read_text(encoding="utf-8"))
    assert len(data["probes"]) == 7
    out = tmp_path / "report.json"
    assert main(["eval", str(snap), "-o", str(out)]) == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["conformance"] == "L2"
