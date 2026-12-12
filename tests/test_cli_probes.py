import json
from pathlib import Path

from aiseval.cli import main
from aiseval.probes import PROBES, battery_status

FIXTURE = Path(__file__).resolve().parents[1] / "examples" / "goldbach_demo.json"


def test_probes_count():
    assert len(PROBES) == 7
    assert PROBES[0]["id"] == "P1_one_line_edit"


def test_battery_not_run():
    s = battery_status([])
    assert s["not_run"] == 7
    assert s["battery_pass"] is False


def test_cli_validate_and_score(capsys, tmp_path):
    assert main(["validate", str(FIXTURE)]) == 0
    out = tmp_path / "report.json"
    assert main(["score", str(FIXTURE), "-o", str(out)]) == 0
    report = json.loads(out.read_text(encoding="utf-8"))
    assert report["version"].startswith("1.")
    assert main(["score", str(FIXTURE), "--md"]) == 0
    md = capsys.readouterr().out
    assert "Axis A" in md
    assert main(["probes"]) == 0
