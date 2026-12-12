"""Offline helpers for Lean/file attribution (Model headers, signed vs unsigned).

Public Goldbach Lean trees rarely expose per-proof ``Model:`` headers over the
network without auth. This module parses *local* proof texts so a freeze can
record splits when the operator supplies files.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

_MODEL_HEADER = re.compile(r"(?im)^\s*(?:--|/-)?\s*Model\s*:\s*(.+?)\s*$")
_SIGNED_HINT = re.compile(r"(?im)^\s*(?:--|/-)?\s*(Signed-by|Author|Signer)\s*:\s*(.+?)\s*$")


def parse_proof_text(text: str) -> dict[str, Any]:
    models = [m.group(1).strip() for m in _MODEL_HEADER.finditer(text)]
    signed = [m.group(2).strip() for m in _SIGNED_HINT.finditer(text)]
    return {
        "model_headers": models,
        "primary_model": models[0] if models else None,
        "signed_by": signed[0] if signed else None,
        "unsigned": not bool(signed),
    }


def summarize_proof_paths(paths: list[Path]) -> dict[str, Any]:
    """Aggregate Model: / signer headers across local proof files."""
    by_model: Counter[str] = Counter()
    signed = 0
    unsigned = 0
    missing_model = 0
    files = 0
    for path in paths:
        if not path.is_file():
            continue
        files += 1
        parsed = parse_proof_text(path.read_text(encoding="utf-8", errors="replace"))
        if parsed["primary_model"]:
            by_model[str(parsed["primary_model"])] += 1
        else:
            missing_model += 1
        if parsed["unsigned"]:
            unsigned += 1
        else:
            signed += 1
    return {
        "n_files": files,
        "by_model": dict(by_model),
        "signed_files": signed,
        "unsigned_files": unsigned,
        "missing_model_header": missing_model,
        "note": (
            "Local-only parser. Goldbach public API still lacks per-proof Model headers; "
            "supply a checked-out proof tree to close this gap for a freeze."
        ),
    }
