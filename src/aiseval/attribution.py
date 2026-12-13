"""Offline helpers for Lean/file attribution (Model headers, signed vs unsigned).

Public Goldbach Lean trees rarely expose per-proof ``Model:`` headers over the
network without auth. This module parses *local* proof texts so a freeze can
record splits when the operator supplies files.

It also parses platform CI commit messages (``Model:`` / ``Kind:`` /
``Contributor:``) from public git logs — a partial substitute when Lean files
themselves lack headers.
"""

from __future__ import annotations

import re
from collections import Counter
from pathlib import Path
from typing import Any

_MODEL_HEADER = re.compile(r"(?im)^\s*(?:--|/-)?\s*Model\s*:\s*(.+?)\s*$")
_SIGNED_HINT = re.compile(r"(?im)^\s*(?:--|/-)?\s*(Signed-by|Author|Signer)\s*:\s*(.+?)\s*$")
_COMMIT_MODEL = re.compile(r"(?im)^Model\s*:\s*(.+?)\s*$")
_COMMIT_KIND = re.compile(r"(?im)^Kind\s*:\s*(.+?)\s*$")
_COMMIT_CONTRIB = re.compile(r"(?im)^Contributor\s*:\s*@?(.+?)\s*$")
_COMMIT_HARNESS = re.compile(r"(?im)^Harness\s*:\s*(.+?)\s*$")


def normalize_model_id(raw: str | None) -> str | None:
    if not raw:
        return None
    text = raw.strip()
    lower = text.lower().replace(" ", "-")
    aliases = {
        "claude duet": "claude-duet",
        "claude-duet": "claude-duet",
    }
    return aliases.get(text.lower(), lower)


def parse_proof_text(text: str) -> dict[str, Any]:
    models = [m.group(1).strip() for m in _MODEL_HEADER.finditer(text)]
    signed = [m.group(2).strip() for m in _SIGNED_HINT.finditer(text)]
    return {
        "model_headers": models,
        "primary_model": models[0] if models else None,
        "signed_by": signed[0] if signed else None,
        "unsigned": not bool(signed),
    }


def parse_commit_message(text: str) -> dict[str, Any]:
    """Parse platform CI fields from a single commit message body."""
    model = _COMMIT_MODEL.search(text)
    kind = _COMMIT_KIND.search(text)
    contrib = _COMMIT_CONTRIB.search(text)
    harness = _COMMIT_HARNESS.search(text)
    return {
        "model": normalize_model_id(model.group(1) if model else None),
        "kind": kind.group(1).strip() if kind else None,
        "contributor": contrib.group(1).strip() if contrib else None,
        "harness": harness.group(1).strip() if harness else None,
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
            "supply a checked-out proof tree to close this gap for a freeze. "
            "Prefer summarize_commit_log_text for public git Model: fields."
        ),
    }


def summarize_commit_log_text(log_text: str) -> dict[str, Any]:
    """Aggregate Model: tags from ``git log --format`` text (@@sha|date|author|subject\\nbody).

    Accepts either the @@-delimited export used in AISEval freezes, or a raw
    multi-commit dump where each commit body may contain Model:/Kind: lines.
    """
    chunks = log_text.split("@@")[1:] if "@@" in log_text else [log_text]
    by_model: Counter[str] = Counter()
    by_kind: Counter[str] = Counter()
    contrib_by_model: dict[str, Counter[str]] = {}
    with_model = 0
    scanned = 0
    dates: list[str] = []
    for chunk in chunks:
        scanned += 1
        head, _, body = chunk.partition("\n")
        parts = head.split("|", 3)
        date = parts[1] if len(parts) >= 2 else None
        author = parts[2] if len(parts) >= 3 else None
        parsed = parse_commit_message(body if body else chunk)
        if date:
            dates.append(date)
        if not parsed["model"]:
            continue
        with_model += 1
        mid = str(parsed["model"])
        by_model[mid] += 1
        by_kind[str(parsed["kind"] or "unknown")] += 1
        who = parsed["contributor"] or author or "unknown"
        contrib_by_model.setdefault(mid, Counter())[str(who)] += 1

    hhi: dict[str, float] = {}
    for mid, n in by_model.items():
        ctr = contrib_by_model.get(mid) or Counter()
        shares = [c / n for c in ctr.values()]
        hhi[mid] = round(sum(s * s for s in shares), 4)

    return {
        "n_commits_scanned": scanned,
        "n_commits_with_model": with_model,
        "model_tag_share": None if scanned <= 0 else round(with_model / scanned, 4),
        "by_model_commit_counts": dict(by_model.most_common()),
        "by_kind_commit_counts": dict(by_kind.most_common()),
        "contributor_hhi_by_model": dict(sorted(hhi.items(), key=lambda kv: -kv[1])),
        "window": {
            "first": min(dates) if dates else None,
            "last": max(dates) if dates else None,
        },
        "note": (
            "Commit-message Model: proxy from a public git log. Complements Lean-file "
            "header scans; unlabeled commits remain outside by_model counts."
        ),
    }
