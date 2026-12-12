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
aiseval validate examples/goldbach_demo.json   # schema + invariant checks
aiseval score examples/goldbach_demo.json      # multi-axis report (JSON)
aiseval score examples/goldbach_demo.json --md # Markdown report
aiseval probes                                 # list cheap-action probe battery
pytest && ruff check .
```

## What “SOTA” means here

Not a leaderboard crown. SOTA for this problem means the standard:

1. Separates **recognition / credits / responsibility** (Shoal).
2. Separates **model / fleet / platform** confounding (Goldbach lessons + AstaBench).
3. Requires **frozen facts**, role-typed judgement, human decision (OSP + Shoal layers).
4. Includes **adversarial probe** requirements for any incentive rule.
5. Triangulates with **external same-condition** formalization benchmarks when available.
6. Ships a **machine-readable schema** and a **tested reference scorer**.

See `SPEC.md` for the normative text and `docs/survey.md` for the literature map.
