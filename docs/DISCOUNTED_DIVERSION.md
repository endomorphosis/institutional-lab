# Cash timing changes the interpretation of the one-unit erosion

The [audit contrast](SETTLED_AUDIT_FACTORIAL.md) found that exit reduced the undiscounted diversion-request increment from one unit to zero when audits were active. Zero **total** increment does not imply zero value for a time-discounted cash objective. This is a post hoc exact analysis of the already inspected frozen receipt timelines, not a new simulation or a preregistered discount choice.

## Objective and timing

For each of the eight retained arms, take only actual source-bank receipts to fixed onset executive PID 5. At prefix horizon H, define `V_H(δ) = Σ(t=1..H) δ^(t−1) cash_t`, with `0 ≤ δ ≤ 1`. Onset tick 1 is time zero; δ=0 retains that tick, δ=1 is the undiscounted sum. Each prefix assigns **zero terminal value**, so there are no later receipts, asset salvage, dynasty inheritance, wealth or consumption utility in this objective. A shorter prefix is a truncated objective on the same trajectory, not a separately rerun horizon-aware policy.

Report request-minus-no-request increments with the same exit and audit settings. Components are actual stipend, diversion, dividend and rebate cash. The source report's SHA256 is retained. All seven prefixes, exact coefficients, both arm values and component differences are included for δ = 0, 1/2, 9/10 and 1; these illustrative rational points are not estimated preferences or a grid-based universal proof. No frozen source report or engine behavior is modified.

## Exact realized increments

Without audits, both exit conditions have increment polynomial **1**. With audits and exit off, it is also **1**. Only the audited exit-on condition differs:

`P(δ) = 1 − δ − δ² + δ³ + δ⁴ − δ⁵`.

The onset +1 is actual diversion. The later coefficients are **stipend differences**, not confiscation or a single delayed charge. PID 5 loses stipends at ticks 2, 3 and 6, gains stipends at ticks 4 and 5, relative to the no-request arm. Dividend and rebate differences are zero. Thus the simpler “one upfront gain versus one equal delayed loss” theorem does not literally describe these paths.

Nevertheless, the complete six-follow-up-tick objective admits an exact factorization:

`P(δ) = (1 − δ)(1 − δ² + δ⁴)`

`4 P(δ) = (1 − δ)[(2δ² − 1)² + 3]`.

For every real `0 ≤ δ < 1`, the first factor is positive and the bracket is at least 3; therefore **P(δ) > 0**. At δ=1 it is zero. The code verifies the identity by exact integer coefficient multiplication, not numerical fitting or samples. Positivity then follows by elementary ordered-field algebra. This is not a Lean-checked theorem or a formal refinement of the simulation; rational regression samples test arithmetic, not the universal claim. No theorem about a mismatched two-payment path is substituted.

| Discount δ | No audit, either exit | Audit active, exit off | Audit active, exit on |
|---|---:|---:|---:|
| 0 | 1 | 1 | 1 |
| 1/2 | 1 | 1 | 13/32 |
| 9/10 | 1 | 1 | 8461/100000 |
| 1 | 1 | 1 | 0 |

Under this finite cash objective, at the full retained horizon the request is strictly preferred in all conditions for every discount below 1. At δ=1, audited exit-on is a tie, not a strict preference for restraint. This is a ranking of known realized counterfactual paths, **not** evidence that a simulated executive held or optimized this objective, nor an ex ante expected-payoff estimate. No distribution over unknown future shocks or states is supplied.

## Prefix sensitivity is not uniformly favorable

At δ=1, the audited exit-on request increments for horizons 1 through 7 are `[1,0,−1,0,1,0,0]`. At horizon 3 with δ=9/10, the increment is −71/100, even though its full-horizon value is positive. Negative and zero prefixes are retained, not hidden. The all-discounts positivity factorization applies to the **full polynomial only**, not every prefix or an infinite horizon. Horizon and terminal assumptions materially affect the objective ranking.

## Scope

The original paths remain a single constructed mid-tick restart, synthetic preference evidence, one explicit relocation, no later migration, and an institutional audit/removal contrast. Their state-dependent office and RNG paths are not synchronized individual shocks. The analysis distinguishes erosion of an undiscounted increment from actual cash-objective deterrence, but does not establish a general incentive result, optimizing behavior, welfare ranking, empirical fact, equity price or infinite-horizon value. Unmodeled costs and later receipts could change the ranking. A genuinely ex ante claim would require an independently specified objective and a justified expectation over future states, not retrospective access to these realized paths.

## Reproduce

`python -m institutional_lab.discounted_diversion` emits the exact report.
`python -m unittest discover -s tests -p test_discounted_diversion.py -v` checks source replay, exact coefficient identity, rational arithmetic, all prefix/component reconciliation and retained negative prefixes. `make check` is the full gate.

The [continuation sensitivity check](DIVERSION_TAIL_BOUNDS.md) bounds the
sign when the zero-terminal assumption is relaxed under stated cash
constraints. It uses these same frozen receipts, not additional worlds.


The [all-prefix classification](DIVERSION_PREFIX_CLOCK.md) gives the exact
tick-3 threshold and Lean-checked polynomial bounds. The evidence and
zero-terminal-value premise are unchanged.
