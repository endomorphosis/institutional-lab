# Retrospective transfer of alternative calibration objectives

The earlier weighting audit fitted three state/national mixing weights on
2022 profiles and 2023 observations. This additive workflow transfers **all
three** to 2023 profiles, then compares their predictions with the already
inspected 2024 observations. It does not select a new default or refit on 2024.

| Calibration objective | State weight | Population-weighted excess Brier | Equal-state excess Brier |
| --- | ---: | ---: | ---: |
| Population | 0.891051 | 0.000237888 | 0.000572889 |
| Equal state | 0.799748 | 0.000239398 | 0.000541860 |
| Equal state-age | 0.821815 | 0.000237594 | 0.000546529 |

Thus equal-state fitting transfers better under equal-state evaluation, but
worse under population-weighted Brier than population fitting. Equal-state-age
fitting has the lowest population-weighted Brier among these three in 2024;
population fitting instead has the lowest population-weighted total variation.
There is no objective-independent winner, and these small point-score differences
are not uncertainty or statistical significance estimates.

[The retained report](../validation/residential_mobility_weighting_transfer/report.json)
includes both evaluation weightings, national pooled results and all state/cell
win/loss counts against the original state-age baseline. Equal-state evaluation
still uses target age composition within each state. Evaluation weights are not
forecasts of future population totals. Existing baseline reports remain intact.

This is retrospective development evidence, **not held-out validation**: 2024
was previously inspected when designing the model family. The three weights
are exact rational representations of the previous audit's 50-digit decimal
outputs, not its exact symbolic minimizers. Neither policy mechanisms nor the
integrated society simulator are calibrated here. No fairness ranking,
confidence interval, causal effect, new Lean theorem or institutional superiority
is established. Geographic structural-zero limitations of the existing blend
remain unchanged.

Reproduce without network access:

```
python3 -m empirical.residential_mobility.weighting_transfer
python3 -m unittest empirical.tests.test_residential_mobility_weighting_transfer -v
```
