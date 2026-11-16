# Retrospective geographic coefficient transfer

Earlier fits used each state's outcomes to choose a shared blending coefficient,
and national prior profiles included that state. Removing a state only from the
loss function would not remove its contribution from those pooled inputs.
This additive audit addresses both routes for all 51 states/DC.

For each excluded state:

1. Fit one Brier coefficient using the other 50 states' 2022 profiles and 2023
   outcomes. Rebuild the pooled prior using only those 50 states. Their 2023
   estimated population determines normalized calibration weights.
2. Freeze the coefficient. Predict the excluded state's 2024 composition using
   its own 2023 local profile and a pooled profile of the other 50 states in 2023.
3. Only after every prediction is fixed, load and score the 2024 observations.

This is **coefficient transfer**, not prediction in a geography with no historical
local data. The excluded state's 2023 profile intentionally remains a prediction
input. Its 2022 and 2023 observations and the supplied national rows are never
read by that fold's fitting function. No 2024 outcome fits a coefficient.

All states, all 15 age bins, five categories and five methods are retained.
The all-state-coefficient comparator uses the same state-excluded pooled
prediction profile, isolating coefficient-transfer changes from prior changes.
The fixed half blend, local-only and excluded-state pooled-only baselines are
also retained. No method becomes the new default.

| Method | Population-weighted TV | Population-weighted excess Brier |
| --- | ---: | ---: |
| Local state-age | 0.01064815 | 0.000256640 |
| Other-state pooled age | 0.02209719 | 0.001000727 |
| Fixed half blend | 0.01366598 | 0.000373656 |
| All-state fitted weight, other-state prior | 0.01050242 | 0.000238676 |
| State-excluded fitted weight and prior | 0.01054781 | 0.000239862 |

The stricter transfer is worse than the all-state fitted-weight comparator on
both aggregate metrics under both population and equal-state evaluation. It
still beats local-only Brier in 38/51 states and TV in 42/51 states. Its fitted
weights range from 0.876375 (excluding California) to 0.896324 (excluding
Connecticut). All per-state scores and comparison counts are preserved in the
[report](../validation/residential_mobility_geographic_transfer/report.json).

## Limits and numerical contract

This remains retrospective development evidence. The 2024 outcomes had already
been inspected before this model family and audit were selected. The folds
strongly overlap and are not 51 independent experiments. Differences in point
scores are not confidence intervals or significance. This does not establish
untouched spatial validation, representativeness, fairness, causal effects,
institutional superiority or calibration of the society simulator.

Predictions describe current-resident endpoints, not departure hazards or
individual move histories. National survey scope, covariance, imputation and
cross-year population-control limitations remain. Geographic structural zeros
(such as different-county/same-state in DC) are not repaired by this audit.

Exact rational category terms are rounded to binary64 and summed with `fsum`
for fold normal equations. The clipped coefficient's decimal is then used as
an exact rational in prediction and scoring. This differs from summing category
terms exactly within each cell before rounding in the older global fitter;
no exact symbolic optimum is claimed. Source hashes identify retained inputs.
Historical files, prior reports, simulation mechanisms and Lean sources are
unchanged. No new formal theorem is claimed.

Reproduce offline:

```
python3 -m empirical.residential_mobility.geographic_transfer
python3 -m unittest empirical.tests.test_residential_mobility_geographic_transfer -v
```
