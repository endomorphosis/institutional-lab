# Conditional-outcome perturbation sensitivity

Run from repository root:

```sh
python3 -m empirical.residential_mobility.outcome_robustness
python3 -m unittest empirical.tests.test_tv_robustness empirical.tests.test_residential_mobility_outcome_robustness -v
```

The retained report is
`validation/residential_mobility_outcome_robustness/report.json`.

This tests the calibrated blend against local state-age persistence, holding
their existing predictions, coefficient and 2024 population weights fixed.
Each of 765 state-age outcome distributions may independently move within an
assumed total-variation radius of the retained 2024 conditional shares.

**The radii are declared sensitivity scenarios, not estimated survey error,
confidence intervals, or ACS margin-of-error conversions.** No covariance
matrix or statistical coverage is inferred. The family was selected after
2024 inspection; this is not untouched validation.

## Exact optimization

For predictions p (blend), q (local) and possible outcome distribution r,
their categorical Brier difference is

`sum(p²-q²) - 2*sum((p-q)*r)`.

The observed-distribution term cancels, so this also equals their excess-Brier
difference. The objective is affine in r. The exact rational optimizer moves
mass from the lowest-payoff categories to a maximal-payoff category until the
TV budget is spent or no beneficial transfer remains. One maximal category has
enough capacity to receive all lower-payoff mass. This exchange argument is
documented in the implementation; it is not a new Lean theorem.

Minima use the negated objective. Because the scenario permits independent
cell perturbations, weighted sums of the cell extrema are attainable extrema
for this product set. Optimization and summation use exact rational arithmetic;
reported decimal bounds are rounded, while ordering flags use exact values.

## Result

Negative Brier difference favors the blend.

| Per-cell TV radius | Minimum difference | Maximum difference |
|---|---:|---:|
| 0 | -0.0000187523 | -0.0000187523 |
| 0.0001 | -0.0000194026 | -0.0000181021 |
| 0.001 | -0.0000252556 | -0.0000122503 |
| 0.01 | -0.0000837785 | +0.0000456736 |
| 0.1 | -0.000616652 | +0.000526931 |
| 1 | -0.00339562 | +0.00310775 |

The blend's aggregate advantage survives every allowed perturbation at radius
0.001, but an allowed perturbation at radius 0.01 can reverse it. This brackets
a sensitivity change; it does not estimate a real-world measurement-error
threshold, say such revisions are likely, or establish statistical significance.
TV radius 0.01 means at most 1% of conditional mass is reassigned within each
cell; it is not a 1% relative error in every category.

## Important scope limits

All five categories remain allowed. The scenario does not enforce geographic
structural zeros, jointly consistent national/cell survey revisions, fixed
category margins, dependence across cells, or demographic feasibility.
It can therefore be conservative relative to a constrained revision model.
Population weights themselves are not perturbed. The exercise tests only this
pair of predictions and loss; it neither selects a new default nor establishes
institutional quality, causal policy effects or departure hazards.

Source hashes remain attached. No source observations, existing baseline reports,
simulation mechanisms or Lean statements are changed.
