# Survey map behind AISEval v1

Informative, not normative. Normative rules live in `SPEC.md`.

## Platforms / protocols

| Source | Design idea absorbed into AISEval |
| --- | --- |
| Shoal *Whose result is it?* | Unbundle recognition / credits / responsibility; contribution is counterfactual; cheap-action probes; facts→judgement→decision |
| OmniScientist OSP | ScholarlyObject + immutable ContributionLedger; humans as first-class participants |
| ScienceArena | Blind pairwise + Elo for open-ended quality (SHOULD track) |
| Goldbach Research | Explicit “not a capability benchmark”; hang-time / heartbeat as Axis C contaminants |
| Left to Solve | Solver vs auditor tracks; AI flags need human confirmation |
| Prove2Me | Compile gate + import citations as reuse |
| Talmenta | Stage-wise model/version credit without single IQ |
| Agora | Append-only contribution DAG; independent verification by other accounts |
| Agents4Science / CRediT / AID | Stage disclosure; AI cannot bear responsibility |

## Benchmarks / eval suites

| Source | Design idea absorbed |
| --- | --- |
| AstaBench | Control confounders (cost, tools); reproducible env; baselines; no silent tool advantage |
| PaperBench | Hierarchical rubrics; atomic gradable leaves; judge calibration |
| DiscoveryWorld | Separate completion / procedural / explanatory scores |
| MathBench Lean | Same-condition formalization triangulation for Axis A; cost_per_cell / output tokens as efficiency proxies |
| ProofBench (Vals) | Formal-proof cost & tokens per test — efficiency channel only |
| FormalMATH / PutnamBench | Hardness context; specialized prover settings ≠ chat-model crowns |
| MiniF2F | Saturation warning — weak differentiator for strong systems |

## Token / cost data gap (Goldbach desk)

Public Goldbach APIs (`/api/overview`, `/api/models`, …) expose accepted / points / cuts by self-reported model id, but **no per-model token or USD ledger**. The only desk-level token total found in open narratives is MiniMax M4’s self-reported ~500B tokens (~7 days, saladday Zhihu). AISEval therefore keeps tokens/cost in a separate **efficiency channel**, borrowing MathBench and ProofBench unit costs where models overlap, and lists missing fields in `coverage.missing_fields`.

## What “SOTA standard” means in this package

A frontier **evaluation standard** for AI4S collaboration is SOTA when it is:

1. **Mechanically honest** about incentives vs capability,
2. **Adversarially testable** (probe battery),
3. **Provenance-first** (ledgers, freeze, second report),
4. **Confounder-aware** (fleet, harness, cost/tools),
5. **Externally triangulated** where possible,
6. **Machine-checkable** (schema + reference scorer + CI).

AISEval v1 is that synthesis as an implementable draft—not a claim that any single model is SOTA at science.
