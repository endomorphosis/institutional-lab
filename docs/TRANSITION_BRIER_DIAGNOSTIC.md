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
certainty or individual-level validation. Every state row is shown, plus equal-
row and origin-stock-weighted summaries. Both weight systems are retained;
origin-stock weights use no outcome exposures and do not identify the actual
core origin population.

```
python -m empirical.v24.transition_brier_diagnostic --output /tmp/brier.json
python -m unittest discover -s tests -p test_transition_brier_diagnostic.py -v
```

Mean excess scores (dimensionless) in the retained development sample:

| Matrix | Equal rows | Origin stock weights |
| --- | ---: | ---: |
| Expanding pooled | 0.000689237 | 0.000061615 |
| Lagged | 0.000430473 | 0.000042670 |
| Identity | 0.130369276 | 0.012835219 |

Lagged improves on pooled by either weighting. Identity is poor as an individual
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
summing one-hot losses, then verify summaries, exact identities, guards, report
reproduction and CLI output protection.
