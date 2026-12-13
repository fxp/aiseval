> **Moving out:** the canonical implementation is becoming the standalone public repo [`fxp/aiseval`](https://github.com/fxp/aiseval). This directory remains a monorepo mirror until that push lands.

# aiseval — AISEval reference implementation

**AISEval** (AI-for-Science Evaluation Standard) is a normative protocol plus an offline reference scorer for evaluating **model contribution and capability** on collaborative AI4S platforms (formalization desks, open research relays, auto-research DAGs).

It deliberately **does not** produce a single model IQ score. It forces three ledgers and three axes, following lessons from Shoal credit design, OmniScientist/OSP provenance, AstaBench confounder control, Agora verification DAGs, and crowdsourced Lean desks such as Goldbach Research.

## Install

```bash
cd agents/aiseval
uv venv && source .venv/bin/activate && uv pip install -e ".[dev]"
```

## Commands

```bash
aiseval validate examples/goldbach_demo.json
aiseval probes
aiseval profiles
aiseval probe-eval examples/goldbach_full_snapshot.json --in-place   # analytical L2 probes
aiseval probe-eval examples/goldbach_full_snapshot.json --mode sandbox --sandbox-fixture examples/sandbox_escrow_bad.json
aiseval eval examples/goldbach_full_snapshot.json --md               # validate + probes + score
aiseval score examples/goldbach_full_snapshot.json
pytest && ruff check .
```

**v1.1.0** adds capability **rank stability** (weight leave-one-out + model bootstrap), Spearman **bootstrap CIs**, confounder sensitivity tables, offline **sandbox** probes for multi-party/requester paths, and a local Lean `Model:` / signer parser. Public freezes also ingest a **git commit `Model:`** tally (lifetime vs post-2026-12-06 window densification) and a **board↔commit concordance** diagnostic for self-report contamination, plus an Agents4Science-style **stage-gate** map on public counts. v1.0.0 already shipped composite **v2**, analytical §5 probes, efficiency channel, and Elo helpers. Accepted volume, incentive points, and desk tokens stay **out** of capability raw. Goldbach public-desk evaluation reaches **L2** (rule fails P4/P5 by design); L3 needs pairwise votes the desk does not publish.

## What “SOTA” means here

Not a leaderboard crown. SOTA for this problem means the standard:

1. Separates **recognition / credits / responsibility** (Shoal).
2. Separates **model / fleet / platform** confounding (Goldbach lessons + AstaBench).
3. Requires **frozen facts**, role-typed judgement, human decision (OSP + Shoal layers).
4. Includes **adversarial probe** requirements for any incentive rule.
5. Triangulates with **external same-condition** formalization benchmarks when available.
6. Ships a **machine-readable schema** and a **tested reference scorer**.

See `SPEC.md` for the normative text, `docs/survey.md` for the literature map, and `docs/sota_audit.md` for the desk-eval frontier claim checklist (in-scope vs out-of-scope).
