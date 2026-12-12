"""CLI for AISEval reference tools."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .probes import (
    evaluate_rule_probes,
    list_probes,
    list_rule_profiles,
    observations_from_snapshot,
)
from .report import to_markdown
from .sandbox import evaluate_sandbox_probes
from .score import score_snapshot
from .validate import ValidationError, validate_snapshot


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path | None, payload: Any) -> None:
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    if path:
        path.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="aiseval", description="AISEval reference scorer")
    sub = p.add_subparsers(dest="cmd", required=True)

    v = sub.add_parser("validate", help="Validate a frozen snapshot JSON")
    v.add_argument("snapshot", type=Path)

    s = sub.add_parser("score", help="Score a frozen snapshot into an AISEval report")
    s.add_argument("snapshot", type=Path)
    s.add_argument("--md", action="store_true", help="Print Markdown instead of JSON")
    s.add_argument("-o", "--out", type=Path, help="Write report to this path")

    sub.add_parser("probes", help="List the cheap-action probe battery")
    sub.add_parser("profiles", help="List analytical rule profiles for probe-eval")

    pe = sub.add_parser(
        "probe-eval",
        help="Evaluate SPEC §5 probes (analytical against rules_revision, or sandbox fixture)",
    )
    pe.add_argument("snapshot", type=Path)
    pe.add_argument(
        "--mode",
        choices=("analytical", "sandbox"),
        default="analytical",
        help="analytical = published rule profile; sandbox = offline escrow fixture (default analytical)",
    )
    pe.add_argument(
        "--sandbox-fixture",
        type=Path,
        help="Sandbox fixture JSON (required for --mode sandbox unless snapshot.sandbox_probes is set)",
    )
    pe.add_argument(
        "--in-place",
        action="store_true",
        help="Write probe results back into the snapshot JSON",
    )
    pe.add_argument("-o", "--out", type=Path, help="Write probe results JSON here")

    ev = sub.add_parser(
        "eval",
        help="Validate + analytical probe-eval (in memory) + score a snapshot",
    )
    ev.add_argument("snapshot", type=Path)
    ev.add_argument("--md", action="store_true")
    ev.add_argument("-o", "--out", type=Path)
    ev.add_argument(
        "--write-probes",
        action="store_true",
        help="Persist analytical probe results into the snapshot before scoring",
    )

    args = p.parse_args(argv)

    if args.cmd == "probes":
        _write_json(None, list_probes())
        return 0

    if args.cmd == "profiles":
        _write_json(None, list_rule_profiles())
        return 0

    try:
        data = _load(args.snapshot)
    except OSError as e:
        print(f"error: cannot read {args.snapshot}: {e}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as e:
        print(f"error: invalid JSON: {e}", file=sys.stderr)
        return 2

    if args.cmd == "validate":
        try:
            warnings = validate_snapshot(data)
        except ValidationError as e:
            print(f"invalid: {e}", file=sys.stderr)
            return 1
        print("ok")
        for w in warnings:
            print(f"warning: {w}")
        return 0

    if args.cmd == "probe-eval":
        if getattr(args, "mode", "analytical") == "sandbox":
            fixture = data.get("sandbox_probes")
            if args.sandbox_fixture:
                fixture = _load(args.sandbox_fixture)
            if not isinstance(fixture, dict):
                print(
                    "error: sandbox mode needs --sandbox-fixture or snapshot.sandbox_probes object",
                    file=sys.stderr,
                )
                return 2
            results = evaluate_sandbox_probes(fixture)
        else:
            rules = (data.get("snapshot") or {}).get("rules_revision") or ""
            results = evaluate_rule_probes(rules, observations=observations_from_snapshot(data))
        if args.in_place:
            data["probes"] = results
            args.snapshot.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        _write_json(args.out, results)
        return 0

    if args.cmd in ("score", "eval"):
        if args.cmd == "eval":
            try:
                validate_snapshot(data)
            except ValidationError as e:
                print(f"invalid: {e}", file=sys.stderr)
                return 1
            rules = (data.get("snapshot") or {}).get("rules_revision") or ""
            results = evaluate_rule_probes(rules, observations=observations_from_snapshot(data))
            data = dict(data)
            data["probes"] = results
            if args.write_probes:
                args.snapshot.write_text(
                    json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )
        try:
            report = score_snapshot(data)
        except ValidationError as e:
            print(f"invalid: {e}", file=sys.stderr)
            return 1
        if args.md:
            text = to_markdown(report)
            if args.out:
                args.out.write_text(text, encoding="utf-8")
            else:
                sys.stdout.write(text if text.endswith("\n") else text + "\n")
        else:
            _write_json(args.out, report)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
