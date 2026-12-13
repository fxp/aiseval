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

**Per-proof Model headers.** Lean files in public mirrors still rarely carry `Model:` lines. From ~2026-12-06 the public `goldbach-proofs` git log does emit CI fields (`Model:` / `Kind:` / `Contributor:`). AISEval freezes that tally as `examples/public_commit_model_sample.json` (lifetime tag share ~28%; **window share ~68%** on/after 2026-12-06) and reports it under `diagnostics.public_estimates.commit_model_sample` — a commit-message proxy, not a Lean-header close of the gap. Desk self-report accepted ranks are cross-checked against these tallies via `board_commit_concordance` (contamination signal for P4, not ground truth).

## What “SOTA standard” means in this package

A frontier **evaluation standard** for AI4S collaboration is SOTA when it is:

1. **Mechanically honest** about incentives vs capability,
2. **Adversarially testable** (probe battery),
3. **Provenance-first** (ledgers, freeze, second report),
4. **Confounder-aware** (fleet, harness, cost/tools),
5. **Externally triangulated** where possible,
6. **Machine-checkable** (schema + reference scorer + CI).

AISEval v1 is that synthesis as an implementable draft—not a claim that any single model is SOTA at science.

## Frontier positioning (2026-12)

**Track.** AISEval evaluates *collaborative AI4S platforms* (how to report model contribution / capability under incentives and fleets). It is not a replacement for open-ended agent science benchmarks.

| Dimension | Frontier reference | AISEval stance | Verdict |
| --- | --- | --- | --- |
| Recognition / credits / responsibility | Shoal (2026-11); ICMJE / Frontiers AI authorship | Three ledgers MUST; models cannot bear responsibility | Aligned |
| Contribution provenance | OmniScientist OSP ScholarlyObject + ContributionLedger | Vocabulary aligned; L1 freeze + role split (no full OSP Hub) | Aligned |
| Adversarial incentive rules | Shoal cheap-action probes | P1–P7 normative; analytical L2 on Goldbach (P4/P5 fail); offline sandbox fixtures for multi-party/requester paths; production live writes still unauthorized | Aligned (analytical L2 + sandbox) |
| Model vs fleet vs platform | Mostly absent on public desks; AstaBench controls tools/cost | Explicit Axis A/B/C; HHI, pts/accepted, hang-time sensitivity; board↔commit `Model:` concordance | **Ahead for collaborative desks** |
| Same-condition formalization | MathBench / ProofBench | External Lean + Spearman; efficiency channel borrows costs | Aligned |
| Open-ended research quality | ScienceArena Elo; PaperBench rubrics; DiscoveryWorld | Elo helper + leaf-rubric **template** shipped; Goldbach has no public pairwise votes → L3 absent | **Behind on data** (packaging ahead) |
| Controlled same-condition probes | AstaBench / MathBench fixed sets | MathBench Lean used as offline controlled-capability proxy; in-desk Pass@k unauthorized | Aligned (offline proxy) |
| Model↔harness binding | Rare on public desks | Public git `Model:`×`Harness:` matrix + harness board freeze | **Ahead for public desks** |
| Large research-skill suites | AstaBench (2400+ tasks) | Out of scope (different product) | Different track |
| Autonomy disclosure | Agents4Science stage checklist (self-report) | Demands freeze + human signer; rejects self-report as capability | **Ahead as measurement** |
| Cost / tokens | AstaBench, MathBench, ProofBench | Separate efficiency channel + explicit missing desk ledger | Aligned |
| Machine-readable standard | Rare across platforms | SPEC + JSON schema + `aiseval score` + CI | **Ahead as packaging** |

**Overall.** Advanced and frontier-*aligned* as a *standard design* for contribution evaluation on collaborative formalization desks, with leading cuts on confounder separation and implementability. Not peer-reviewed; not SOTA as an open-ended AI-scientist capability benchmark. Analytical **L2** is shipped and demonstrated on the public Goldbach desk; **L3** remains data-blocked (no public pairwise votes) and live write probes remain unauthorized.
