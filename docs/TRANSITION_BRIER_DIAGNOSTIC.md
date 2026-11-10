# Score transition distributions separately from stocks

This diagnostic evaluates the unchanged origin-only expanding-pooled, lagged
and identity transition matrices against next-month observed core transition
rows for all 24 inspected development endpoints. It complements earlier stock
forecast scores and the fixed-split transition MAE diagnostic; it is not a new
forecast mechanism. Share-trend has no identified transition matrix and is not
assigned an invented one.

For each source state, predicted row p and observed normalized row q, expected
multiclass Brier score is the q-weighted sum of squared errors against each
possible one-hot destination. There is no division by the three destinations:

`expected Brier = 1 - sum(q*q) + sum((p-q)*(p-q))`.

The report retains the observed-distribution term and excess score separately.
The former is algebraic for supplied q, not an estimate of irreducible population
uncertainty. Exact arithmetic on rounded survey masses is not measurement
certainty or individual-level validation. The original report retains every state
row, equal-row and origin-stock-weighted summaries. A separate companion
report adds realized core-origin-weighted summaries.
Origin-stock weights use no outcome exposures and do not identify the actual
core origin population. The realized core weights are target-month core flow
row totals divided by the target-month core total. They are retrospective,
outcome-dependent evaluation weights and never enter the predictions.

```
python -m empirical.v24.transition_brier_diagnostic --output /tmp/brier.json
python -m empirical.v24.realized_core_brier --output /tmp/core-brier.json
python -m unittest tests.test_transition_brier_diagnostic tests.test_realized_core_brier -v
```

Mean excess scores (dimensionless) in the retained development sample:

| Matrix | Equal rows | Origin stock weights |
| --- | ---: | ---: |
| Expanding pooled | 0.000689237 | 0.000061615 |
| Lagged | 0.000430473 | 0.000042670 |
| Identity | 0.130369276 | 0.012835219 |

The separate [realized-core report](../validation/realized_core_brier/development.json) preserves the original report and its downstream provenance hashes. Its realized-core weighting answers a different descriptive question: how do
scores average over the represented core person-transition masses in the
observed table? For each month, its weighted expected Brier equals the sum of
all nine observed cell masses times the corresponding one-hot prediction loss,
divided by total core mass. The report retains both the equal-month average of
these monthly scores and a pooled-mass average over all 24 endpoints. The
latter weights months by their realized core mass; it is not the same estimand
as the equal-month mean. The masses are rounded, seasonally adjusted survey
estimates, not unique people or independent observations. They exclude flows
outside the represented core.

| Matrix | Equal-month realized-core excess | Pooled-mass realized-core excess |
| --- | ---: | ---: |
| Expanding pooled | 0.000061637 | 0.000061754 |
| Lagged | 0.000042682 | 0.000042701 |
| Identity | 0.012838930 | 0.012838235 |

Lagged improves on pooled under all retained weightings. Identity is poor as an individual
transition explanation, even though persistence is a strong stock forecast
benchmark. These are different targets: the result does not reject persistence
for stock forecasting or make one model globally superior. No row or weighting
was selected to obtain a favorable conclusion.

Observed rows come from rounded, adjusted core survey flows, excluding external
universe movements. The sample is already inspected and revised; training
windows overlap. No IID inference, new holdout, individual calibration, causal
institutional evidence, Lean-checked proof or society validation is established.
Source hash checks do not externally authenticate the survey. Tests reconstruct
all predictions directly from pre-origin CSV rows and expected scores by
summing one-hot losses, including pooled raw cell masses. A target-row mass
perturbation leaves origin predictions and observed conditional rows unchanged
while changing the retrospective weights. Tests also verify summaries, exact
identities, guards, report reproduction and CLI output protection.
