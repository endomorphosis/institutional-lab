# How intermediate stock residuals combine at the forecast endpoint

For a frozen matrix P and observed stock-share path q[0]...q[h], define the
one-step residual r[t] = q[t] - q[t-1]P. Exact telescoping gives:

`q[h] - q[0]P^h = sum_{t=1..h} r[t] P^(h-t)`.

`decompose_forecast_error` returns every residual and its signed contribution
transported to the endpoint through the same frozen matrix. The exact sum is
checked against the original endpoint error. Half-L1 magnitudes can cancel:
the sum of component magnitudes minus endpoint TV is returned as a nonnegative
cancellation gap, not an additive causal share of error. Identity dynamics with
a stock excursion and return can have zero final error despite nonzero residuals.

```
python -m empirical.v24.forecast_error_transport --output /tmp/error-paths.json
python -m unittest discover -s tests -p test_forecast_error_transport.py -v
```

The retained report covers every eligible twelve-month learned-blend forecast
(13 origins), retaining all 12 residual steps per origin. Mean endpoint TV is
0.005566345; mean sum of transported component half-L1 magnitudes is 0.009232935,
leaving mean cancellation gap 0.003666590. Thus summing absolute intermediate
contributions would overstate terminal error. These numbers do not identify
which economic mechanism caused the discrepancies.

The full observed future path is deliberately used only for diagnosis. The
report sets `forecast_valid=false`; it does not reset or improve the original
forecast. Residuals combine transition changes, model error, external population
scope and measurement/adjustment differences without separating their causes.
The earlier hindsight-matrix diagnostic instead varied future matrices; this
identity keeps one origin matrix fixed and reconciles actual stock-path gaps.

Inputs are up to 13 exact normalized three-state distributions and one matrix,
with 128-bit input fractions and 12,000-bit propagated-value guards. Tests use
independent matrix multiplication, exact cancellation/zero-horizon fixtures,
conservation/contraction checks, input guards, report reproduction and protected
CLI outputs. This is an analytical identity and tested Python implementation,
not a Lean-checked theorem. Inspected revised-vintage overlapping observations
remain neither independent holdout validation nor causal institutional evidence.
No default model or society-validation claim changes.
