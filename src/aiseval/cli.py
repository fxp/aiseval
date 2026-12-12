"""CLI for AISEval reference tools."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from .probes import list_probes
from .report import to_markdown
from .score import score_snapshot
from .validate import ValidationError, validate_snapshot


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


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

    args = p.parse_args(argv)

    if args.cmd == "probes":
        json.dump(list_probes(), sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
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

    if args.cmd == "score":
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
                sys.stdout.write(text)
                if not text.endswith("\n"):
                    sys.stdout.write("\n")
        else:
            payload = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
            if args.out:
                args.out.write_text(payload, encoding="utf-8")
            else:
                sys.stdout.write(payload)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
