# Concentrated outcome-perturbation budget

Run from repository root:

```sh
python3 -m empirical.residential_mobility.concentrated_robustness
python3 -m unittest empirical.tests.test_budget_solver empirical.tests.test_concentrated_robustness -v
```

The retained report is
`validation/residential_mobility_concentrated_robustness/report.json`.
It preserves source hashes and a six-transfer witness (decimal values rounded
to 50 significant digits; exact calculations are regenerated from source).

## Different uncertainty set, not a smaller estimate of survey error

The prior audit limited every cell to the same TV radius. Here, only the
**population-weighted sum of cell TV distances** is limited; perturbations may
concentrate in small influential cells. Predictions, coefficient, target
population weights and all source observations remain unchanged.

The minimum budget that ties the blend and local model's aggregate Brier score
is approximately **0.0001790184**, or **0.01790184%** of total population mass.

This small aggregate number is emphatically **not a tiny error in every cell**:
the constructed tie changes four cells with conditional TV distances ranging
from **0.3887 to 0.6578**. Those are very large conditional revisions. Six
transfers reassign outcome categories; this is not a claim about physical moves,
survey errors that actually occurred, or the likelihood of such revisions.
A tie is not itself a strict reversal.

## Why this is the minimum for the stated scenario

The Brier difference is affine in conditional outcome shares. In each cell,
send mass from a lower-payoff donor category to a maximal-payoff category.
Every donor provides a segment with:

- capacity = its observed population mass divided by total population;
- gain per budget unit = maximal category payoff minus donor payoff.

One maximal category can receive all lower-payoff mass in its cell, so these
segment capacities are jointly feasible without extra destination constraints.
To obtain the required score gain with least budget, fill segments in descending
gain-per-unit order. Exchange of a lower-yield transfer for available higher-yield
mass cannot increase cost. The exact rational solver includes independent
vertex-enumeration tests.

The audit additionally verifies a dual certificate: for marginal slope lambda,
any budget B gives gain at most

`lambda*B + sum(capacity*max(slope-lambda,0))`.

Its computed budget attains this bound and exactly erases the baseline advantage.
These checks use rational arithmetic. The displayed decimals and shadow price
are rounded. This is executable arithmetic, not a new Lean theorem or a
machine-checked link from CSV bytes to a formal model.

## Limits

The transfer set does not impose structural-zero constraints, survey covariance,
jointly feasible source revisions, or fixed national category margins. It can
be much more permissive than realistic survey-error models. It allows arbitrarily
concentrated cell changes up to simplex limits and does not perturb population
weights. Thus its minimum is a worst-case sensitivity result for this set,
not an estimated robustness radius for ACS.

This retrospective, pairwise loss comparison establishes neither statistical
significance, untouched validation, causal institutional effects, superiority
of any regime nor a calibrated society model. No existing report or default
is replaced.
