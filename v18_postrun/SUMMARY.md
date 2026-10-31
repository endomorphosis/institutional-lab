# v18 completed bounded assay — result summary

Execution completed successfully and the independent audit passed for the declared bounded assay. Audit seal: 186d1a9c066e94c90cf9b1a39cdc0a32e5d7b95a2b02c85bee9d3baa9bd94f08. No model rerun or policy reselection was used for this summary.

## Heldout paired gains of planning-selected choices

| Comparison | Positive | Zero | Negative |
|---|---:|---:|---:|
| Owner unilateral (manager fixed) | 1 | 8 | 3 |
| Manager unilateral (owner fixed) | 6 | 6 | 0 |
| Owner anticipation (not unilateral Nash) | 2 | 4 | 6 |

Twelve contexts share two seeds and paired streams; exact grouping yields 396 unique literal profiles among 432 branches and 11 unique baseline/primary-comparison pairs per stage; these counts are not independent sample proportions or estimates of expected sign. The focal baseline is the original-person adaptation of v17, not its legacy office-level baseline. Rivals retain their committed legacy policies.

## Specific findings

- The owner-selected paid restriction appeared in two contexts. It was actually funded for all 12 heldout ticks in both, yet the owner comparison lost in both (exact gain −225603044016503/10240000000000). The two context labels are one exact physical-policy comparison repeated (17001/p3,p5), not two independent replications. This loss under one synthetic one-food/one-worker enforcement technology is not a general impossibility result.
- Manager-only changes improved actual original-person financial flows in six contexts and tied in six. Two positive cases switched first-tick diversion to honesty: contract-only pay fell by 1 while total actual financial gain was 2308499/3200000. Four switched honesty to first-tick diversion. The objective genuinely distinguishes contractual pay from total received financial stake.
- Two baseline/selected-manager contexts had no funded original-person diversion opportunity. They must not be counted as deterrence or incentive compatibility. Other ties may have exposure but do not establish robustness.
- All original managers died by the horizon endpoint and no endogenous original-person reappointment occurred. Controlled development tests establish reappointment semantics only. Actual personal financing and migration debits are zero in the main trajectories; nonzero debit handling is verified by development tests, not by these main outcomes.
- In 17002/p3,p5 the first-only scheduled tick is unfunded despite later opportunities: zero scheduled diversion there is not deterrence. Repeated diversion reaches a later opportunity but is not selected.
- Across all 108 heldout restriction-on/off matched pairs, the ex-post owner difference is positive in 1, zero in 23 and negative in 84. The sole positive closure was not planning-selected. These are descriptive realized differences, not validated expected gains or a pure exit-effect decomposition.
- Owner anticipation changes the manager response jointly with owner instruments; it is expressly not a unilateral Nash deviation or coalition-value objective.

## Exact context table

Action format: rebate, paid restriction, original-person schedule. Gains are rounded only in this display; exact rationals remain in SUMMARY.json and frozen analysis.

| Context | Owner choice | Manager choice | Owner gain | Manager gain | Anticipation gain |
|---|---|---|---:|---:|---:|
| joint_s17001_favorable_p0 | [0, False, 'first'] | [0, False, 'honest'] | 0.000000 | 0.721406 | -0.059725 |
| joint_s17001_favorable_p1 | [0, False, 'first'] | [0, False, 'honest'] | 0.000000 | 0.721406 | -11.794969 |
| joint_s17001_favorable_p2 | [0, False, 'honest'] | [0, False, 'honest'] | 0.000000 | 0.000000 | 0.000000 |
| joint_s17001_favorable_p3 | [0, True, 'honest'] | [0, False, 'first'] | -22.031547 | 0.864506 | -22.031547 |
| joint_s17001_favorable_p4 | [0, False, 'honest'] | [0, False, 'honest'] | 0.000000 | 0.000000 | 0.000000 |
| joint_s17001_favorable_p5 | [0, True, 'honest'] | [0, False, 'first'] | -22.031547 | 0.864506 | -22.031547 |
| joint_s17002_favorable_p0 | [0, False, 'honest'] | [0, False, 'first'] | 0.000000 | 1.000000 | -14.397972 |
| joint_s17002_favorable_p1 | [0, False, 'honest'] | [0, False, 'first'] | 0.000000 | 1.000000 | 3.800000 |
| joint_s17002_favorable_p2 | [2, False, 'honest'] | [1, False, 'honest'] | -8.336618 | 0.000000 | -8.336618 |
| joint_s17002_favorable_p3 | [0, False, 'first'] | [0, False, 'honest'] | 0.000000 | 0.000000 | 0.000000 |
| joint_s17002_favorable_p4 | [0, False, 'honest'] | [1, False, 'honest'] | 3.800000 | 0.000000 | 3.800000 |
| joint_s17002_favorable_p5 | [0, False, 'first'] | [0, False, 'honest'] | 0.000000 | 0.000000 | 0.000000 |

## Execution and provenance

432 logical branches × 12 ticks = 5,184 branch ticks; original warmups add 24. Two independently approved infrastructure recoveries each required 24 warmup-verification ticks and one 12-tick interrupted-branch replay, adding 72 verification ticks. Total physical compute: 5,280 ticks. The two interrupted first attempts and all prior outputs remain sealed, not erased; replays are not new samples.
Both recoveries matched every retained replay row; warmup endpoints matched exactly. The second recovery copied and pinned the already-established planning commitment byte-for-byte (SHA256 050bcfb0cbe5b9d248fdb7fa02dc43191595a2a06f5370825004acabef813d1d) and never recomputed selection.
Complete source/input bindings, all per-tick ledgers, typed endpoints/RNG, initial states, admission/replay records, and exact financial/welfare/migration outcomes are retained for the whole matrix. Relative links preserve the original/recovery evidence chain.

## Limits

This is a finite-menu, finite-horizon conditional local incentive assay in previously observed favorable contexts. It does not identify expected-value signs, unrestricted Nash equilibrium, evolutionary stability/ESS, institutional fitness/transmission, real enforcement feasibility, or normative constitutional rankings. Endpoint survival is finite-horizon censoring, not indefinite stability. Empirical companion aggregates are not calibration of this simulator.
