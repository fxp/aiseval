# AISEval frontier audit (collaborative AI4S desk contribution evaluation)

**Claim under test.** AISEval is state-of-the-art as a *normative + machine-checkable evaluation standard* for model contribution / capability reporting on collaborative formalization desks (not as an open-ended AI-scientist capability suite).

**Freeze under audit.** `goldbach-2026-12-13-eval-l2-sota-refresh` · report `examples/goldbach_full_report.json` · site artifact `…/cc66f1ab…/`.

**Audit rule.** Each row needs current evidence. Hard gaps that are in-scope for the claim must be closed or the claim narrowed; hard gaps that are *explicitly out of scope* for the standard-track claim are listed separately and must not be smuggled into a “complete” verdict.

## A. Standard-track dimensions (in scope)

| # | Requirement | Frontier reference | Current evidence | Verdict |
| --- | --- | --- | --- | --- |
| A1 | Separate recognition / credits / responsibility | Shoal; ICMJE | `SPEC.md` §2; report `ledgers.*`; human signer | **Met** |
| A2 | Confounder axes (model / fleet / platform) | AstaBench tools/cost; rare on desks | Axis A/B/C; HHI; pts/accepted; hang-time sensitivity | **Met / ahead** |
| A3 | Adversarial incentive probes | Shoal cheap-action | P1–P7 normative; analytical L2 on Goldbach (P4/P5 fail); sandbox fixtures | **Met** (live writes out of band) |
| A4 | No single IQ; volume/points/tokens out of capability | — | composite v2 weights; efficiency channel | **Met** |
| A5 | External same-condition triangulation | MathBench / ProofBench | Lean Spearman + CI; controlled_capability_proxy | **Met** |
| A6 | Provenance / freeze / stage vocabulary | OSP; Agents4Science stages | snapshot freeze; stage_gate_mapping | **Met** (no full OSP Hub) |
| A7 | Model↔harness / self-report contamination | Mostly absent publicly | commit Model×Harness; board↔commit concordance | **Met / ahead** |
| A8 | Machine-readable packaging + CI | Rare | schema + CLI + full-snapshot CI job | **Met / ahead** |
| A9 | Public-data honesty (estimated vs missing) | — | `coverage.estimated_fields` / `missing_fields` / `closed_gaps` | **Met** |
| A10 | Narrative article matches freeze | — | artifact claims + `./data/` byte reports | **Met when Deploy green** |

## B. Explicitly out of scope for the standard-track SOTA claim

| # | Gap | Why out of scope for *this* claim | Status |
| --- | --- | --- | --- |
| B1 | ScienceArena-style blind pairwise L3 | Different product: open-ended research quality votes | Data-blocked; rubric template only |
| B2 | Live production write probes | Requires desk authorization | Analytical + sandbox only |
| B3 | Metered desk `/usage` ledger | Platform does not publish | Efficiency estimates labeled |
| B4 | Lean-file `Model:` headers | Desk tree / headers not public | Commit-message proxy |

Narrowing is intentional: claiming SOTA on B1–B4 would be false. Claiming SOTA on A1–A10 with B1–B4 disclosed is the auditable end state.

## C. Residual risks (do not ignore)

1. Deep Lean-text metrics still sparse on some board models → LOO rank flips when dropping `external_lean`.
2. Concordance ρ≈0.93 is high but M4 rank gap remains a P4 illustration, not a clean bill of health.
3. MathBench proxy ≠ in-desk Pass@k; wording must stay “offline stand-in”.
4. Repo may be private → GitHub tree links 404 anonymously; artifact `./data/` is the public evidence path.

## D. Completion gate for the agent goal

Mark the thread goal **complete** only when:

1. Rows A1–A9 are still true on HEAD with regenerated report.
2. A10 verified live (HTTP 200 + strings match freeze id / key ρ).
3. PR CI green on the commit that carries this audit.
4. This file’s “out of scope” table still matches `coverage.missing_fields`.

Until A10 + CI are verified on the latest commit, the goal remains **open**.

## E. Verification log

| When (Asia/Shanghai) | Commit / deploy | Evidence |
| --- | --- | --- |
| 2026-12-13 23:36 | PR HEAD `f562e4e` CI 9/9 SUCCESS; site Deploy `390b5f52` success | Live artifact shows `goldbach-2026-12-13-eval-l2-sota-refresh`, Spearman≈0.55, concordance≈0.93, Model×Harness diagnostics; `./data/public_model_harness_sample.json` HTTP 200; `coverage.missing_fields` = Lean header / live probes / L3 votes |

**Gate result:** A1–A10 verified for the standard-track claim; B1–B4 remain disclosed out-of-scope. Thread goal may be marked complete.
