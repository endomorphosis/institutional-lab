# Nested pre-origin calibration of persistence versus transition strength

This optional assessment interpolates a frozen adaptive CPS core matrix with
identity persistence: `P_alpha = (1-alpha)I + alpha P_adaptive`. It asks whether
recent past forecast errors can select a useful transition strength without
looking at an outer forecast's outcomes. Existing defaults and reports stay fixed.

## Fully specified chronology

The grid is exactly 0, .25, .5, .75, 1. At each outer origin, evaluate all five
candidates on six immediately preceding one-step pseudo-forecast origins. Each
inner adaptive fit starts January 2022 and ends at its own origin, with fixed
12-month half-life and at least six training months. No target-month flow enters
that fit. The score is the equal mean of absolute E/U/N stock errors across
three states and six inner origins, in thousands of people.

At the first outer origin, December 2022, inner origins are June–November 2022,
with targets July–December. Every inner target is at or before the outer origin.
Select the smallest alpha among **equal computed binary64 scores**, with no
rounding, tolerance or future-outcome tie-break. Grid endpoints are exactly
representable binary values; score ties are not claimed as exact rational ties.

Refit adaptive on all January 2022 through outer-origin flows, blend using the
single selected alpha, and freeze that matrix across all eligible horizons
1/3/6/12. There is no per-horizon selection, future stock reset or total trend
closure. Compare against unchanged adaptive and identity persistence from the
same origins; retain the thirteen-origin common subset as well as all eligible
origins (counts 24/22/19/13).

## Honest development result

Of 24 outer origins, selection chooses alpha 0 thirteen times, alpha .25 three,
alpha .5 once, alpha .75 zero, and alpha 1 seven times.

| Horizon | Nested blend MAE | Adaptive MAE | Persistence MAE |
|---:|---:|---:|---:|
|1|231.362|244.183|221.972|
|3|338.584|404.495|313.106|
|6|492.417|602.357|392.860|
|12|832.332|934.163|621.026|

The nested blend improves on unmodified adaptive at every horizon but **still
loses to pure persistence at every horizon**. This does not justify the
transition component. All unfavorable comparisons and inner candidate scores
are retained, rather than selecting a favorable horizon or discarding alpha 0.

Alpha is an interpolation parameter, not measured causal labor transition
intensity. It may absorb omitted scope changes, source reconciliation and other
model misspecification. Forecast paths remain closed-core. Stock errors therefore
still include population-universe changes; the prior total closure is deliberately
not combined here, keeping this comparison interpretable.

## APIs, provenance and tests

`blend_matrix(matrix,alpha)` validates the existing E/U/N stochastic matrix and
the declared grid, rejecting booleans, nonfinite or off-grid values.
`select_alpha(scores)` requires five finite nonnegative ordered scores and
returns the selected alpha and all computed-equality ties. The runner records
inner dates, training counts, adaptive matrices, candidate predictions and
scores, outer matrices, final predictions and exact chosen grid values. A hash
links the unchanged baseline assessment.

```
python -m empirical.v22.nested_blend_evaluate --output /tmp/blend.json
python -m unittest discover -s tests -p test_empirical_labor_nested_blend.py
```

Retained report: `validation/empirical_labor_nested_blend/development.json`.
The CLI verifies retained sources and refuses overwrite/input-tree output.
Tests independently reconstruct candidate forecasts/scores, check chronology,
alpha endpoints/ties/guards, origin counts and report reproduction, and perturb
all future stocks/flows at inner and outer cutoffs to verify earlier predictions
and selections are unchanged.

This grid and inner window were runner-defined after extensive data inspection,
not preregistered. Nested chronological tuning is not a new holdout or erased
prior exposure. Revised and seasonally adjusted source vintages may embed later
information, so this is not historical real-time forecasting. Overlapping origins
are dependent: no IID intervals, causal institutional rankings, prospective or
whole-society validation are claimed.
