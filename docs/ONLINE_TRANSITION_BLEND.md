# Origin-only learned transition blend

This opt-in diagnostic blends the existing expanding-pooled and lagged matrices.
At each origin, it minimizes mean equal-row excess Brier over the most recent
up to six completed one-month prediction/outcome pairs, starting December 2022.
Those old predictions remain frozen at their original information sets. Only
outcomes through the current origin are used; today's prediction is scored
before its outcome is added for the next origin.

For old pooled p, lagged l and observed q, accumulate
`N = sum ((l-p)*(q-p))/3` and `D = sum ((l-p)^2)/3` over training pairs and cells.
The quadratic optimum is clipped N/D. The actual weight is its nearest point
on the fixed grid 0, .001, ..., 1, with exact halfway ties toward lower lagged
weight. This exactly minimizes the quadratic on that grid. No history or zero
curvature uses weight zero (pooled). All arithmetic is rational.

The six-pair window and grid are implementation choices, not outcome-tuned
hyperparameters: unbounded exact rational accumulation/blending caused integer
serialization growth during development. No Python integer safety limit was
disabled. The bounded window and shared grid keep reports practical. This
method was designed after inspecting the dataset, so origin-only computation
does not turn it into pristine holdout or prospective evidence. The grid and
window themselves have not been independently validated.

```
python -m empirical.v24.online_transition_blend --output /tmp/blend.json
python -m unittest discover -s tests -p test_online_transition_blend.py -v
```

All 24 development endpoints retain the learned weight, exact objective
coefficients, training pair dates, matrix, one-month stock forecast and both
losses. Mean equal-row excess Brier is 0.000432240, slightly worse than pure
lagged (0.000430473), but better than pooled (0.000689237). Mean stock TV is
0.001376062: better than pooled (0.001407743) and lagged (0.001641733), but worse
than persistence (0.001195104). The learned blend is not uniformly superior;
stock and transition objectives remain distinct. Existing defaults are unchanged.

Observed transitions are rounded revised-vintage core survey rows; origin stock
weights do not identify core exposure populations. Training observations overlap
and have already been inspected. No individual calibration, confidence interval,
causal institutional effect, Lean proof or whole-society validity is established.
Tests independently reconstruct objective terms and matrices, enumerate grid
minima, check ties/fallbacks, perturb current/future outcomes to verify unchanged
current predictions, and reproduce the retained report and CLI protections.
