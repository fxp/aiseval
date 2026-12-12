# AISEval report — `goldbach-2026-12-12-eval-l2`

- Standard: **aiseval 1.1.0** (L2)
- Frozen: 2026-12-12T23:32:16+08:00 · rules `goldbach-desk-hangtime-3min+heartbeat-1h`
- Source: https://goldbach.tech/api/overview; prior deep Lean-text metrics; MathBench/ProofBench costs; saladday 500B token self-report; AISEval analytical probe-eval

## Disclaimer

AISEval does not emit a single model IQ score. Incentive rankings are Axis C, not Axis A. Recognition, credits, and responsibility remain separate ledgers. Responsibility rests with named humans, never with a model. Token/cost figures are reported as an efficiency channel and are never collapsed into capability.

## Verdict

Conformance L2 on snapshot goldbach-2026-12-12-eval-l2. n_models=12 (board). capability composite=v2 (weights {'external_lean': 3.0, 'novelty': 1.5, 'anti_copy': 1.5, 'reuse': 1.0, 'cut_survival': 1.0, 'milestone': 0.5, 'refute': 0.5}). incentive↔lean Spearman=0.3515 CI[-0.1429,0.7]. probe battery complete=True pass=False (fail=2, blocked=5). coverage: deep_metrics=7, external_lean=10, desk_token_models=1. rank stability: bootstrap Kendall τ≈0.8717 (top1 retention=0.65); LOO min τ=0.3846 flips=2. Token gap: Goldbach API has no /usage or per-model token ledger. Only M4 self-reported 500B desk tokens. Borrowable proxies: MathBench cost_per_cell_usd + output_tokens_per_cell; ProofBench cost/tokens. High account concentration (≥70%) on: gemini-4-neon, gpt-6.2-sol, gpt-6, gpt-6.2-astra, claude-opus-5-5, minimax-m4. Incentive rule FAILS probe battery on: P4_self_report_model, P5_delay_for_hangtime.

## Formula

- Capability composite: `v2`
- Weights: `{'external_lean': 3.0, 'novelty': 1.5, 'anti_copy': 1.5, 'reuse': 1.0, 'cut_survival': 1.0, 'milestone': 0.5, 'refute': 0.5}`
- Excludes: `['accepted_volume', 'incentive_points', 'desk_tokens']`

## Coverage

- Platform accepted / published / attempts: 5413 / 6912 / 13008
- Board models: 12 · attributed accepted sum: 5597
- Deep metrics models: claude-fable-5-2, claude-opus-5-5, gemini-4-neon, gpt-6, gpt-6.2-astra, gpt-6.2-sol, minimax-m4
- External Lean models: claude-fable-5-2, claude-opus-5-5, claude-sonnet-5-5, gemini-4-carbon, gemini-4-neon, gpt-6.1-sol, gpt-6.2-astra, gpt-6.2-sol, gpt-6.3-astra, minimax-m4
- Desk token models: minimax-m4
- Token gap: Goldbach API has no /usage or per-model token ledger. Only M4 self-reported 500B desk tokens. Borrowable proxies: MathBench cost_per_cell_usd + output_tokens_per_cell; ProofBench cost/tokens.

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
| gemini-4-carbon | 27.3 | 48.55 | 35.6 | — | — | 12.6 | 0 | — |
| gpt-6.1-sol | 18.2 | 48.28 | 31.6 | — | — | 1.7 | 0 | — |
| minimax-m4 | 9.1 | 31.39 | 26.8 | 22.0 | 59.7 | 60.9 | 72 | 0 |
| gemini-3.1-pro | 0.0 | 0.0 | — | — | — | 0.0 | 0 | — |

## Efficiency channel — tokens & cost (not Axis A)

| Model | Desk tokens | Acc/TB | MB $/cell | Lean/USD | Lean/MTok | PB cost | PB tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | — | — | 6.88 | 20.494 | 2386.312 | — | — |
| gemini-4-neon | — | — | 9.11 | 9.879 | 309.192 | — | — |
| gpt-6.2-sol | — | — | 0.73 | 132.877 | 2109.383 | — | — |
| gpt-6 | — | — | — | — | — | — | — |
| gpt-6.2-astra | — | — | 2.45 | 44.082 | 2876.855 | — | — |
| claude-fable-5-2 | — | — | 17.58 | 5.916 | 444.465 | 0.79 | 69040.0 |
| claude-sonnet-5-5 | — | — | 11.77 | 7.562 | 204.624 | 0.52 | 420280.0 |
| claude-opus-5-5 | — | — | 9.41 | 9.671 | 445.978 | 0.92 | 261870.0 |
| gemini-4-carbon | — | — | 9.31 | 9.56 | 328.681 | — | — |
| gpt-6.1-sol | — | — | 0.77 | 102.597 | 1848.818 | 0.23 | 338810.0 |
| minimax-m4 | 500000000000 | 1326.0 | 6.09 | 11.002 | 168.197 | 0.31 | 1390000.0 |
| gemini-3.1-pro | — | — | — | — | — | — | — |

_Only MiniMax M4 has a public desk-level token total (self-report). MathBench cost_per_cell and ProofBench tokens/cost are external proxies._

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

- Spearman(incentive, external Lean) = `0.3515` · CI95 [-0.1429, 0.7] (n=10)
- Spearman(incentive, accepted) = `0.7552`
- Spearman(accepted, external Lean) = `0.303`
- Spearman(incentive, points/accepted) = `0.0559`

| Model | Incentive points | Accepted | Pts/acc | Cut rate % |
| --- | ---: | ---: | ---: | ---: |
| gpt-6.3-astra | 35900.0 | 312 | 115.06 | 0.0 |
| gemini-4-neon | 186028.0 | 874 | 212.85 | 1.5 |
| gpt-6.2-sol | 32409.0 | 297 | 109.12 | 6.0 |
| gpt-6 | 108008.0 | 1311 | 82.39 | 5.3 |
| gpt-6.2-astra | 108071.0 | 973 | 111.07 | 5.3 |
| claude-fable-5-2 | 108245.0 | 381 | 284.11 | 2.3 |
| claude-sonnet-5-5 | 9664.0 | 26 | 371.69 | 0.0 |
| claude-opus-5-5 | 125985.0 | 444 | 283.75 | 7.5 |
| gemini-4-carbon | 23914.0 | 139 | 172.04 | 12.6 |
| gpt-6.1-sol | 10439.0 | 58 | 179.98 | 1.7 |
| minimax-m4 | 60668.0 | 663 | 91.51 | 2.5 |
| gemini-3.1-pro | 64976.0 | 119 | 546.02 | 0.0 |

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
- Hang-time strip proxy Kendall(incentive ranks, accepted ranks) = `0.6061`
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

## Still missing (public-data boundary)

- `per_model_desk_tokens`
- `per_model_desk_usd_spend`
- `per_proof_model_header_in_lean_repo`
- `signed_vs_unsigned_attribution_split_by_model`
- `live_write_probe_battery_on_production_desk`
- `open_ended_pairwise_votes_for_L3`


## Open-ended track (L3)

- Status: `absent`
- No pairwise / rubric / DiscoveryWorld track in snapshot. L3 Living requires this track plus complete L2 probes (SPEC §9).

## Ledgers

- Responsibility signer: `artifact-author:xiaopingfeng`
- Credits rule: `goldbach-desk-hangtime-3min+heartbeat-1h`
