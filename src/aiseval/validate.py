"""Validate AISEval input snapshots (lightweight, no external jsonschema dep)."""

from __future__ import annotations

from typing import Any


class ValidationError(ValueError):
    pass


REQUIRED_SNAPSHOT = ("id", "frozen_at", "rules_revision", "source")
REQUIRED_MODEL = ("id",)


def _req(obj: dict[str, Any], keys: tuple[str, ...], where: str) -> None:
    missing = [k for k in keys if k not in obj or obj[k] in (None, "")]
    if missing:
        raise ValidationError(f"{where}: missing required fields {missing}")


def validate_snapshot(data: dict[str, Any]) -> list[str]:
    """Return warnings; raise ValidationError on hard failures."""
    if not isinstance(data, dict):
        raise ValidationError("snapshot root must be an object")
    snap = data.get("snapshot")
    if not isinstance(snap, dict):
        raise ValidationError("snapshot object required")
    _req(snap, REQUIRED_SNAPSHOT, "snapshot")

    models = data.get("models")
    if not isinstance(models, list) or not models:
        raise ValidationError("models must be a non-empty array")

    warnings: list[str] = []
    ids: set[str] = set()
    for i, m in enumerate(models):
        if not isinstance(m, dict):
            raise ValidationError(f"models[{i}] must be an object")
        _req(m, REQUIRED_MODEL, f"models[{i}]")
        mid = m["id"]
        if mid in ids:
            raise ValidationError(f"duplicate model id: {mid}")
        ids.add(mid)
        if "incentive_points" in m and m.get("accepted") is None:
            warnings.append(f"{mid}: incentive_points without accepted count")
        if m.get("accounts") and not isinstance(m["accounts"], dict):
            raise ValidationError(f"{mid}: accounts must be an object of counts")
        lean = m.get("external_lean")
        if lean is not None:
            if not isinstance(lean, dict) or "correct" not in lean or "n" not in lean:
                raise ValidationError(f"{mid}: external_lean needs correct and n")
            if int(lean["n"]) <= 0:
                raise ValidationError(f"{mid}: external_lean.n must be > 0")

    if "probes" in data and data["probes"] is not None:
        if not isinstance(data["probes"], list):
            raise ValidationError("probes must be an array when present")
        allowed = {"pass", "fail", "not_run", "blocked"}
        for i, pr in enumerate(data["probes"]):
            if not isinstance(pr, dict):
                raise ValidationError(f"probes[{i}] must be an object")
            if "id" not in pr or not pr["id"]:
                raise ValidationError(f"probes[{i}]: id required")
            st = pr.get("status")
            if st not in allowed:
                raise ValidationError(f"probes[{i}]: status must be one of {sorted(allowed)}")
            if "method" in pr and pr["method"] not in (None, "analytical", "sandbox", "live"):
                warnings.append(f"probes[{i}]: unusual method={pr['method']!r}")

    cov = data.get("coverage")
    if cov is not None:
        if not isinstance(cov, dict):
            raise ValidationError("coverage must be an object when present")
        mf = cov.get("missing_fields")
        if mf is not None:
            if not isinstance(mf, list) or not all(isinstance(x, str) and x for x in mf):
                raise ValidationError("coverage.missing_fields must be an array of non-empty strings")
        cg = cov.get("closed_gaps")
        if cg is not None:
            if not isinstance(cg, list) or not all(isinstance(x, str) and x for x in cg):
                raise ValidationError("coverage.closed_gaps must be an array of non-empty strings")

    if not data.get("responsibility_signer"):
        warnings.append("responsibility_signer missing — L1 reports should name a human contact")

    return warnings
