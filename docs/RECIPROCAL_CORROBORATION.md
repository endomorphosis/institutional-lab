# Marginal audit accuracy cannot establish that corroboration helps

The [noisy-monitoring assay](RECIPROCAL_SERVICE_MONITORING.md) varies the ability
of a flag to distinguish compliance from refusal. Replace its one monitor with
two and require both to flag before any cutoff. Holding fixed each monitor's
own accuracy does not hold fixed their agreement. This follow-up bounds the
incentive without assuming that the two monitors are independent.

## What the marginal rates identify

Among opportunities with a given true donor action, let the monitors' separate
flag probabilities be `a` and `b`, and their joint probability `j`. The four
joint cells are `j`, `a−j`, `b−j` and `1−a−b+j`. Nonnegativity gives
`max(0,a+b−1) ≤ j ≤ min(a,b)`, and every point in that interval is feasible.
Apply it separately to complying and refusing donors. The two tables can be
different, with no assumed common source of dependence.

In the prior fair-role-reset, half-discount fixture the payoff gain from
honoring, for joint false flags `F`, joint detection `S`, and `T` future grace
periods, is `−3800 + 7600·(S−F)/(2^T·(1+F))`. It increases with `S` and
decreases with `F`: at fixed `S` the ratio is `(1+S)/(1+F)−1`.
The worst attainable gain therefore pairs the highest joint false-flag rate
with the lowest joint detection rate. Reverse the endpoints for the best
gain. The report retains the full conditional tables as feasibility certificates.

| Immediate cutoff, each monitor at 20% false flags and 79% detection | Honor minus refusal |
| --- | ---: |
| One monitor | −190/3 |
| Two monitors, worst feasible pairing | −4180/3 |
| Two monitors, independent conditional on true action | +12179/26 |
| Two monitors, best feasible pairing | +2204 |

The sign is not identified by the four marginal rates. Under the extra
assumption that the monitors share a single draw with probability `ρ` and
draw independently otherwise, with the same `ρ` under both true actions, the
exact positive-gain region is `ρ < 641/741`. This is a sensitivity slice,
not an estimator or a bound on what real monitors share. If corroboration
instead adds one full future period of continued duties and rights, the
largest attainable payoff gain here drops to −798.

## Lean, model and calibration

Lean proves cell feasibility iff the joint count is in the interval, both
endpoints are attainable, and the immediate-cutoff sign is robust or possible
iff the corresponding endpoint score is strictly positive. A regression
connects this integer score to the previous assay. Python checks the payoff
magnitudes, not just signs, and exhaustively enumerates linked binary records
with five opportunities per stratum as an independent bound check.

These are synthetic marginal rates and a stipulated cutoff rule. Costs of
running the second monitor, review errors, selective recording, repeated
strategic responses and institutional differences are outside the model.
There is no measurement of actual monitors or evidence about regime
performance. A calibration dataset would need one row per sampled service
opportunity, with a stable ID, two separately recorded flag outputs and their
timestamps, and a third, independent adjudication of whether service was due
and honored. Sample unflagged opportunities as well as flagged ones, keep
missing or unadjudicated outputs distinct from negatives, and retain the rule
and timing actually used to trigger cutoff. Report the full two-by-two table
within each true-action stratum before assuming conditional independence.

An [observed two-reader cohort](../empirical/paired_reader_overlap/README.md)
checks aggregate independence using linked signals as a cross-domain example.
Its rates are not transferred into the pact.
