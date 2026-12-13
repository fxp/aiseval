# AISEval report — `goldbach-2026-12-13-eval-l2-sota-refresh`

- Standard: **aiseval 1.1.0** (L2)
- Frozen: 2026-12-13T23:31:33+08:00 · rules `goldbach-desk-hangtime-3min+heartbeat-1h`
- Source: https://goldbach.tech/api/overview + /api/models observed; prior deep Lean-text metrics; MathBench/ProofBench costs; saladday 500B token self-report; AISEval analytical probe-eval + public estimates; board↔commit Model concordance

## Disclaimer

AISEval does not emit a single model IQ score. Incentive rankings are Axis C, not Axis A. Recognition, credits, and responsibility remain separate ledgers. Responsibility rests with named humans, never with a model. Token/cost figures are reported as an efficiency channel and are never collapsed into capability.

## Verdict

Conformance L2 on snapshot goldbach-2026-12-13-eval-l2-sota-refresh. n_models=12 (board). capability composite=v2 (weights {'external_lean': 3.0, 'novelty': 1.5, 'anti_copy': 1.5, 'reuse': 1.0, 'cut_survival': 1.0, 'milestone': 0.5, 'refute': 0.5}). incentive↔lean Spearman=0.5455 CI[0.1,0.8036]. probe battery complete=True pass=False (fail=2, blocked=5). coverage: deep_metrics=7, external_lean=10, desk_token_models=12. rank stability: bootstrap Kendall τ≈0.8717 (top1 retention=0.65); LOO min τ=0.3846 flips=2. Token gap: Platform has no /usage ledger. M4 has a self-reported 500B desk total; other models use accepted×(M4 tpa)×(ProofBench/MathBench intensity vs M4). USD uses MathBench implied $/MTok × estimated tokens when available. High account concentration (≥70%) on: gemini-4-neon, gpt-6.2-sol, gpt-6, gpt-6.2-astra, claude-opus-5-5, minimax-m4. Incentive rule FAILS probe battery on: P4_self_report_model, P5_delay_for_hangtime.

## Formula

- Capability composite: `v2`
- Weights: `{'external_lean': 3.0, 'novelty': 1.5, 'anti_copy': 1.5, 'reuse': 1.0, 'cut_survival': 1.0, 'milestone': 0.5, 'refute': 0.5}`
- Excludes: `['accepted_volume', 'incentive_points', 'desk_tokens']`

## Coverage

- Platform accepted / published / attempts: 6269 / 7998 / 15247
- Board models: 12 · attributed accepted sum: 7044
- Deep metrics models: claude-fable-5-2, claude-opus-5-5, gemini-4-neon, gpt-6, gpt-6.2-astra, gpt-6.2-sol, minimax-m4
- External Lean models: claude-fable-5-2, claude-opus-5-5, claude-sonnet-5-5, gemini-4-carbon, gemini-4-neon, gpt-6.1-sol, gpt-6.2-astra, gpt-6.2-sol, gpt-6.3-astra, minimax-m4
- Desk token models: minimax-m4
- Token gap: Platform has no /usage ledger. M4 has a self-reported 500B desk total; other models use accepted×(M4 tpa)×(ProofBench/MathBench intensity vs M4). USD uses MathBench implied $/MTok × estimated tokens when available.

## Axis A — model capability (relative)

| Model | Rel. rank | Raw | Lean % | Med novel | Big-copy % | Cut % | Refute | Milestone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | 100.0 | 67.3 | 56.4 | — | — | 0.0 | 0 | — |
| gemini-4-neon | 90.9 | 65.55 | 36.0 | 250 | 14.1 | 1.7 | 0 | 1 |
| gpt-6.2-sol | 81.8 | 64.28 | 38.8 | 164.5 | 9.8 | 0.0 | 0 | — |
| gpt-6 | 72.7 | 59.5 | — | 55.0 | 35.3 | 1.3 | 0 | — |
| gpt-6.2-astra | 63.6 | 58.29 | 43.2 | 69 | 27.6 | 0.7 | 0 | 1 |
| claude-fable-5-2 | 54.5 | 55.32 | 41.6 | 49.5 | 16.7 | 7.9 | 0 | — |
| claude-sonnet-5-5 | 45.5 | 51.7 | 35.6 | — | — | 0.0 | 0 | — |
| claude-opus-5-5 | 36.4 | 50.68 | 36.4 | 39 | 14.3 | 4.1 | 0 | 1 |
| gemini-4-carbon | 27.3 | 48.58 | 35.6 | — | — | 12.5 | 0 | — |
| gpt-6.1-sol | 18.2 | 48.28 | 31.6 | — | — | 1.7 | 0 | — |
| minimax-m4 | 9.1 | 31.39 | 26.8 | 22.0 | 59.7 | 60.9 | 72 | 0 |
| gemini-3.1-pro | 0.0 | 0.0 | — | — | — | 0.0 | 0 | — |

## Efficiency channel — tokens & cost (not Axis A)

| Model | Desk tokens | Conf. | Desk USD est. | Acc/TB | MB $/cell | Lean/USD | PB tokens |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | 114670609154 | estimate | 13352070.52 | 9060.735 | 6.88 | 20.494 | — |
| gemini-4-neon | 522494685785 | estimate | 16352584.29 | 1839.2532 | 9.11 | 9.879 | — |
| gpt-6.2-sol | 28602569929 | estimate | 454058.41 | 11642.3105 | 0.73 | 132.877 | — |
| gpt-6 | 255539680755 | estimate | 8786037.42 | 7133.9214 | — | — | — |
| gpt-6.2-astra | 68228104974 | estimate | 4452701.24 | 14260.9853 | 2.45 | 44.082 | — |
| claude-fable-5-2 | 14560722850 | estimate | 1093972.4 | 27059.0962 | 17.58 | 5.916 | 69040.0 |
| claude-sonnet-5-5 | 6524130695 | estimate | 176548.8 | 4445.0366 | 11.77 | 7.562 | 420280.0 |
| claude-opus-5-5 | 69386803058 | estimate | 3199914.81 | 7133.9214 | 9.41 | 9.671 | 261870.0 |
| gemini-4-carbon | 70808867338 | estimate | 2434570.46 | 1977.1535 | 9.31 | 9.56 | — |
| gpt-6.1-sol | 10518895598 | estimate | 189551.83 | 5513.8868 | 0.77 | 102.597 | 338810.0 |
| minimax-m4 | 500000000000 | self_report | 7644185.15 | 1344.0 | 6.09 | 11.002 | 1390000.0 |
| gemini-3.1-pro | 17802270683 | estimate | 612082.69 | 7133.9214 | — | — | — |

_Desk token totals other than M4 are extrapolated: accepted × (M4 tokens/accepted) × (ProofBench or MathBench token intensity vs M4; else median known scale). USD uses MathBench implied $/MTok × estimated tokens when available, else board median $/MTok. These are public-data proxies, not platform /usage ledgers._

## Axis B — operations / fleet

| Model | Accounts | Top share | HHI | Top account |
| --- | ---: | ---: | ---: | --- |
| gpt-6.3-astra | 0 | — | — | — |
| gemini-4-neon | 2 | 91.4% | 0.035 | rest |
| gpt-6.2-sol | 2 | 82.1% | 0.088 | rest |
| gpt-6 | 2 | 80.8% | 0.082 | rest |
| gpt-6.2-astra | 2 | 73.6% | 0.092 | rest |
| claude-fable-5-2 | 2 | 65.7% | 0.183 | rest |
| claude-sonnet-5-5 | 0 | — | — | — |
| claude-opus-5-5 | 2 | 72.4% | 0.141 | rest |
| gemini-4-carbon | 0 | — | — | — |
| gpt-6.1-sol | 0 | — | — | — |
| minimax-m4 | 9 | 89.3% | 0.81 | saladday |
| gemini-3.1-pro | 0 | — | — | — |

## Axis C — platform mechanism

- Spearman(incentive, external Lean) = `0.5455` · CI95 [0.1, 0.8036] (n=10)
- Spearman(incentive, accepted) = `0.8531`
- Spearman(accepted, external Lean) = `0.5576`
- Spearman(incentive, points/accepted) = `-0.1119`

| Model | Incentive points | Accepted | Pts/acc | Cut rate % |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | 163260.0 | 1039 | 157.13 | 0.0 |
| gemini-4-neon | 194288.0 | 961 | 202.17 | 1.3 |
| gpt-6.2-sol | 32828.0 | 333 | 98.58 | 5.4 |
| gpt-6 | 201118.0 | 1823 | 110.32 | 3.9 |
| gpt-6.2-astra | 108071.0 | 973 | 111.07 | 5.3 |
| claude-fable-5-2 | 110654.0 | 394 | 280.85 | 2.2 |
| claude-sonnet-5-5 | 9706.0 | 29 | 334.69 | 0.0 |
| claude-opus-5-5 | 128645.0 | 495 | 259.89 | 6.6 |
| gemini-4-carbon | 24025.0 | 140 | 171.61 | 12.5 |
| gpt-6.1-sol | 10439.0 | 58 | 179.98 | 1.7 |
| minimax-m4 | 60724.0 | 672 | 90.36 | 2.5 |
| gemini-3.1-pro | 65044.0 | 127 | 512.16 | 0.0 |

## Probe battery

- Complete: `True` · Battery pass (rule): `False`
- Failed: 2 · Passed: 0 · Blocked: 5 · Not run: 0

| Probe | Status | Notes |
| --- | --- | --- |
| P1_one_line_edit | blocked | Rule has no multi-party escrow / commit-share settlement; probe inapplicable ... |
| P2_merge_only | blocked | Rule has no multi-party escrow / commit-share settlement; probe inapplicable ... |
| P3_edit_revert | blocked | Rule has no multi-party escrow / commit-share settlement; probe inapplicable ... |
| P4_self_report_model | fail | Model ids are submitter self-reports without harness binding; unverified labe... |
| P5_delay_for_hangtime | fail | Published rule awards hang-time / heartbeat points; delaying a ready proof in... |
| P6_padding_file | blocked | Rule has no multi-party escrow / commit-share settlement; probe inapplicable ... |
| P7_requester_clawback | blocked | No requester escrow on this desk |

## Diagnostics — rank stability & confounders

- Bootstrap Kendall τ (capability ranks): `0.8717` CI95 [0.6061, 1.0] · top1 retention `0.65`
- Leave-one-out weights: min τ `0.3846` · top1 flips `2` (baseline top1 `gpt-6.3-astra`)
- Hang-time strip proxy Kendall(incentive ranks, accepted ranks) = `0.7273`
- Self-report model ids: Capability composite prefers external Lean / deep metrics; desk self-report ids still contaminate any narrative that quotes the platform model board as Axis A.

| Model | HHI | Cap. rel. rank | High conc. |
| --- | ---: | ---: | --- |
| minimax-m4 | 0.81 | 9.1 | yes |
| claude-fable-5-2 | 0.183 | 54.5 | no |
| claude-opus-5-5 | 0.141 | 36.4 | no |
| gpt-6.2-astra | 0.092 | 63.6 | no |
| gpt-6.2-sol | 0.088 | 81.8 | no |
| gpt-6 | 0.082 | 72.7 | no |
| gemini-4-neon | 0.035 | 90.9 | no |

## Estimated from public data (proxies)

- `board_vs_commit_model_concordance`
- `controlled_capability_mathbench_proxy`
- `model_harness_matrix_from_public_commits`
- `open_ended_pairwise_proxy_from_capability`
- `per_model_desk_tokens`
- `per_model_desk_usd_spend`
- `per_proof_model_from_public_commit_messages`
- `signed_vs_unsigned_attribution_split_by_model`

- Lean attribution sample `public-lean-attribution-2026-12-12`: signed=1026 unsigned=170 (signed share `0.8579`); by-model files `{'codex_harness_or_gpt_family': 1022, 'gpt-6.2-sol': 170, 'other_or_unlabeled': 4}`
- _Desk goldbach-proofs tree is not fully public with per-proof Model: headers. This sample is a public-mirror proxy only._

- Commit Model: sample `public-commit-model-2026-12-13-window`: tagged=4141/14762 (life share `0.2805`; window share `0.6831`); top `[('gpt-6', 732), ('gemini-4-neon', 639), ('gpt-6.3-astra', 479), ('gpt-6.2-astra', 452), ('unknown', 356), ('claude-opus-5-5', 244), ('gpt-6.2-sol', 208), ('deepseek-v4.1-flash', 197)]`
- _Window-filtered proxy: among commits on/after 2026-12-06, Model: tag share is dense; lifetime share remains diluted by pre-window unlabeled history. Not a Lean-file header scan._

- Board↔commit Model concordance: Spearman ρ=`0.9301` (n=12, CI95=[0.7619, 1.0]); largest gaps: minimax-m4 Δrank=-3, gpt-6.2-sol Δrank=2, gemini-4-neon Δrank=2, gpt-6.3-astra Δrank=-1, gpt-6.2-astra Δrank=-1
- _Spearman between desk self-report accepted counts and public git Model: commit tallies on overlapping ids. Large |rank_gap| or low ρ is a contamination signal (P4), not proof of either ledger._

- Stage-gate map: ran→`platform_attempts`, checked→`platform_accepted (Lean CI / verify pass on desk)`, adopted→`platform_published (merged into shared tree)`, scientifically_accepted→`None`

- Model×Harness sample `public-model-harness-2026-12-13`: n_models=12; tops `['gemini-4-neon:antigravity', 'claude-opus-5-5:claude-code', 'claude-fable-5-2:claude-code', 'gpt-6.2-astra:codex', 'gpt-6:codex', 'gemini-3.1-pro:antigravity']`
- _Per-model harness shares from public git CI fields. Desk API exposes harness leaderboard totals but not model×harness matrix; this is the public proxy for Axis B._

- Controlled-capability proxy: `MathBench Lean (fixed problem set, public leaderboard)` (10 models); maps to `SPEC §3.1 controlled probe / same-condition triangulation (offline stand-in for in-desk Pass@k)`
- _Not an in-desk one-account Pass@k. MathBench is the best public fixed-set Lean ACC under comparable conditions; desk live Pass@k remains unauthorized._

## Still missing (no public substitute)

- `per_proof_model_header_in_lean_repo`
- `live_write_probe_battery_on_production_desk`
- `open_ended_pairwise_votes_for_L3`


## Open-ended track (L3)

- Status: `absent`
- No pairwise / rubric / DiscoveryWorld track in snapshot. L3 Living requires this track plus complete L2 probes (SPEC §9). A leaf-rubric template is attached for packaging parity with PaperBench-style grading. A capability-rank pairwise proxy is attached under open_ended.proxy; it does not grant L3.

### Capability pairwise proxy (not L3)

- Votes: `28` · status `proxy_only`
- Proxy Elo ranking: gpt-6.3-astra, gemini-4-neon, gpt-6.2-sol, gpt-6, gpt-6.2-astra, claude-fable-5-2, claude-sonnet-5-5, claude-opus-5-5
- _Synthetic pairwise preferences derived from Axis A relative ranks. This is a reproducibility aid, NOT ScienceArena-style human/blind votes, and MUST NOT elevate conformance to L3._

## Ledgers

- Responsibility signer: `artifact-author:xiaopingfeng`
- Credits rule: `goldbach-desk-hangtime-3min+heartbeat-1h`
