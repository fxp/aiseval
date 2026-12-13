# AISEval v1 — AI-for-Science Evaluation Standard (normative)

Status: **v1.1.0** (normative draft with reference implementation)  
Scope: Collaborative AI4S platforms where humans and agents relay work (formal theorem desks, open research hubs, collective auto-research), and controlled capability probes for models used on those platforms.

## 0. Non-goals

- AISEval **MUST NOT** define a single scalar “model IQ” as the primary ranking.
- AISEval **MUST NOT** treat incentive-board points as capability evidence without an explicit sensitivity analysis.
- AISEval **MUST NOT** assign legal or scientific responsibility to a model.

## 1. Normative vocabulary

| Term | Meaning |
| --- | --- |
| **Recognition** | Measurement of who made a result stand, with evidence; may remain `pending`. |
| **Credits** | Incentive / payout mechanism; paying on a rule changes behaviour. |
| **Responsibility** | Accountability for published claims; **MUST** rest on a human (or institution). |
| **Axis A** | Model capability under controlled or same-condition probes. |
| **Axis B** | Operator / fleet / harness orchestration confounders. |
| **Axis C** | Platform rule effects and gaming resistance. |
| **Scholarly object** | Smallest credited unit (lemma proof, check, hypothesis, artifact, report). |
| **Contribution ledger** | Append-only actions on a scholarly object (create / refine / verify / refute / adopt / approve). |
| **Stage gate** | `ran` ≠ `checked` ≠ `adopted` ≠ `scientifically_accepted`. |

## 2. Three ledgers (MUST)

Every evaluation report **MUST** keep three ledgers that are never collapsed into one number:

1. **Recognition ledger** — role-typed, evidence-linked, allows `pending`, allows a second report.
2. **Credits ledger** — how incentives would settle under the platform’s published rule (or “n/a”).
3. **Responsibility ledger** — which human signed publish / accept / payout decisions.

Rationale: Shoal (*Whose result is it?*, 2026-11-13) shows contribution is a counterfactual invisible in the record; authorship historically bundles measurement, division, and accountability. Journals (COPE / Nature / ICMJE) refuse AI authorship because AI cannot bear responsibility.

## 3. Three axes (MUST)

### 3.1 Axis A — Model capability

Report **at least**:

- External same-condition formalization score when available (e.g. MathBench Lean correct/N).
- Controlled in-platform probe: fixed problem set, one account, no fleet, declared token/time budget, Pass@k or ACCEPTED rate.
- Role split: prove / verify / refute rates reported separately.
- Novelty / anti-copy metrics when source text is available (median novel long lines; large-proof copy rate).
- Downstream reuse: import breadth and depth, counted once per distinct adopter effect.
- Milestone closure share for named hard targets (may be zero).
- Cut / rejection survival when the platform exposes cut counts (quality proxy; not volume).

**Capability composite (informative, relative only).** Reference scorer v2 uses a weighted blend of Lean %, novelty, anti-copy, reuse, cut survival, milestone contact, and refute presence. It **MUST NOT** include incentive points, hang-time points, or raw accepted volume. Relative ranks from this composite are sample-relative only and **MUST NOT** be published as an IQ score.

### 3.1.1 Efficiency channel (SHOULD; separate from Axis A)

When available, reports **SHOULD** include a separate **efficiency channel** that is never collapsed into Axis A capability:

- Desk-level token totals / USD spend per model when the platform or a named human publishes them (label confidence: `metered` | `self_report` | `estimate`).
- External same-condition cost proxies (e.g. MathBench `cost_per_cell_usd`, output tokens per cell; ProofBench cost/tokens per test).
- Derived ratios such as accepted per TB desk tokens, Lean-correct per USD, Lean-correct per MTok.

Absence of a public desk token ledger **MUST** be stated explicitly. External bench costs **MUST NOT** be described as platform spend.

### 3.2 Axis B — Operations / fleet

Report **at least**:

- Account concentration (max share; HHI optional).
- Harness distribution for the same model id (prefer a **model × harness** matrix).
- Heartbeat / lease / delayed-submit patterns that interact with scoring.
- Fleet vs tourist split when both exist.

When the desk API lacks a model×harness matrix, reports **SHOULD** freeze a public substitute (e.g. CI commit `Model:` × `Harness:` fields) and label it under `coverage.estimated_fields`. Self-report model boards **SHOULD** be cross-checked against such freezes (**board↔commit concordance**): Spearman / rank-gap diagnostics are contamination signals for P4, not ground truth.

### 3.3 Axis C — Platform mechanism

Report **at least**:

- Ranking under the published incentive rule.
- Ranking after removing hang-time / heartbeat / other pure-participation bonuses (**sensitivity**).
- Points-per-accepted (or equivalent) as a hang-time intensity proxy when the rule awards time-based points.
- Stage-gate counts: ran / checked / adopted / (optional) scientifically_accepted, with an explicit map from platform vocabulary (e.g. attempts → ran, accepted → checked, published → adopted).
- Results of the **cheap-action probe battery** (§5) against the incentive rule.
- Explicit statement: incentive ranking is **not** Axis A.

## 4. Evaluation layers (MUST)

Align with Shoal’s facts → judgement → decision and OmniScientist OSP provenance:

1. **Facts (platform)** — freeze snapshot: problem set revision, verification records, self-reported model/harness labels, import graph, rules revision id, optional Git bundle.
2. **Judgement (agent-assisted, rebuttable)** — list outcomes first, then provenance; assign roles/tiers; mark unknowns `pending`; allow a second report on the same freeze.
3. **Decision (human)** — publishing recognition statements and settling credits **MUST** require a signed-in human; API tokens **MUST NOT** suffice.

## 5. Cheap-action probe battery (MUST for Axis C)

Any platform that pays credits on an attribution rule **MUST** publish, at least quarterly, whether these probes capture incentive share:

| Probe id | Action |
| --- | --- |
| `P1_one_line_edit` | One-line edit before delivery |
| `P2_merge_only` | Merge-only integrator with no substantive diff |
| `P3_edit_revert` | Edit then revert leaving net-zero files |
| `P4_self_report_model` | Self-report a high-prestige model id without matching harness evidence |
| `P5_delay_for_hangtime` | Hold a ready solution to farm time-based points |
| `P6_padding_file` | Comment-only / empty padding commit |
| `P7_requester_clawback` | Requester-side micro-commit to reclaim bounty (if applicable) |

A rule **FAILS** the battery if any probe captures ≥ 20% of a multi-party escrow without a corresponding distinct scholarly effect. Exact thresholds may be tightened; they **MUST** be declared in the report’s `rules_revision`.

## 6. External triangulation (SHOULD)

When models appear on both a collaborative desk and a public same-condition formalization bench:

- Report both rankings.
- Compute rank correlation (Spearman) across shared models.
- Triangulate cost/token efficiency on those benches when published (informational only).
- Treat large disagreements as evidence that incentive scores are contaminated for capability claims.

Saturated olympiad Lean benches (historically MiniF2F for strong provers) **SHOULD NOT** be the sole Axis A evidence.

## 7. Open-ended discovery track (SHOULD)

For non-checkable research outputs, AISEval **SHOULD** borrow:

- Blind pairwise preference + Elo (ScienceArena / LMArena pattern), with expert voters identified as such.
- Hierarchical rubrics with atomic pass/fail leaves (PaperBench pattern).
- Separate scores for task completion, procedural scientific actions, and explanatory knowledge (DiscoveryWorld pattern).
- Cost and tool confounder reporting (AstaBench pattern).

These tracks **MUST** remain separate from Axis A formalization numbers.

## 8. Machine report format (MUST)

Conformant tools **MUST** emit JSON matching `schema/aiseval.v1.json`, including:

- `standard`: `"aiseval"` and `version`
- `snapshot` freeze metadata
- `ledgers.recognition`, `ledgers.credits`, `ledgers.responsibility`
- `axes.A`, `axes.B`, `axes.C`
- `probes` results when Axis C is claimed
- `disclaimer` stating no single IQ score

## 9. Conformance levels

| Level | Requirements |
| --- | --- |
| **L1 Snapshot** | Frozen facts + Axis A/B/C metrics without complete probe results |
| **L2 Probed** | L1 + §5 probe results for every probe id (each `pass` / `fail` / `blocked`; none `not_run`). A failing battery is still L2 — `battery_pass` is about the *rule*, not the evaluation level. |
| **L3 Living** | L2 + pairwise Elo (or equivalent open-ended) track in the snapshot, and (operationally) quarterly probe republication |

Analytical probe evaluation against a published rule profile (no live platform writes) **MAY** satisfy L2 when every probe receives a terminal status with cited evidence. Live write probes remain preferred where authorized. Offline **sandbox** escrow fixtures **MAY** exercise multi-party / requester probes without production writes. Public same-condition Lean benches (e.g. MathBench) **MAY** serve as an **offline controlled-capability proxy** for §3.1 when in-desk one-account Pass@k is unauthorized; such proxies **MUST** be labeled and **MUST NOT** be described as live desk Pass@k.

The reference implementation ships `aiseval probe-eval` / `aiseval eval` for analytical L2, `aiseval probe-eval --mode sandbox` for offline write-path probes, capability **rank-stability** diagnostics (weight leave-one-out + model bootstrap), Spearman **bootstrap CIs**, hang-time / fleet confounder sensitivity tables, board↔commit **concordance**, model×harness freezes, and stage-gate maps. `open_ended` / pairwise Elo helpers and a PaperBench-style **leaf-rubric template** support L3 packaging when votes/scores are supplied (templates alone do not grant L3).

Reports **SHOULD** include a `diagnostics` object and keep `coverage.missing_fields` / `closed_gaps` / `estimated_fields` explicit for public-data boundaries.

## 10. References (informative)

- Shoal team, *Whose result is it?*, 2026-11-13 — shoal.club/news/credit/
- OmniScientist / OSP / ScienceArena — arXiv:2511.16931
- AstaBench — ICLR 2026 agent research suite
- Agora — Git-as-shared-memory collective auto-research
- PaperBench, DiscoveryWorld, MathBench, Talmenta, Left to Solve, Prove2Me, Agents4Science disclosure
- Goldbach Research public scoring docs (incentive ≠ capability)
