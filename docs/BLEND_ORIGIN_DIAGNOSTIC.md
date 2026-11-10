# Which labor origins drive the Brier comparison?

The [matched Brier evaluation](ONLINE_BLEND_BRIER.md) gives the same frozen
blend and three baselines identical endpoints and scoring weights. Aggregate
scores can hide differences between origin states. This companion separates
employed (E), unemployed (U), and not-in-the-labor-force (N) origins, using
the same 24 inspected monthly endpoints. It fits no model and changes no
prediction, source or existing report.

For each origin state and model it reports the equal-month mean excess Brier.
For blend minus each baseline, it also retains each endpoint difference and
wins, ties and losses. A negative difference favors the blend. These state
means are not population-weighted or precision-weighted; counts are dependent
monthly comparisons, not independent trials.

The report also gives each state's contribution to the blend-minus-baseline
aggregate under equal-row, origin-stock, realized-core, and pooled realized-core
weighting. For equal-month weightings, each contribution is the mean over months
of that month's state weight times its paired state score difference. For the
pooled score, each product is weighted by the target-month realized core mass.
Contributions sum exactly to the corresponding matched aggregate comparison.
Because weights and differences vary together, a contribution is not generally
the product of their separate averages. Retrospective realized-core weights are
outcome-dependent and do not enter predictions.

## Inspected development sample

For blend minus lagged, the equal-month state means are:

| Origin | Blend | Lagged | Difference | Wins / ties / losses |
| --- | ---: | ---: | ---: | ---: |
| E | 0.000005664 | 0.000007037 | −0.000001373 | 18 / 2 / 4 |
| U | 0.001275823 | 0.001261959 | +0.000013864 | 10 / 2 / 12 |
| N | 0.000015234 | 0.000022423 | −0.000007188 | 16 / 2 / 6 |

Thus the favorable stock-weighted aggregate does not mean the blend has lower
mean error for every labor origin. The stock-weighted state contributions are
E −0.0000008291, U +0.0000004914 and N −0.0000026978, summing to
−0.0000030355. The corresponding equal-row contributions are approximately
−0.0000004578, +0.0000046212 and −0.0000023961, summing to +0.0000017673.
These are descriptive differences for this sample, not a general ranking.

E, U and N describe labor states, not demographic groups. This disaggregation
is not a demographic fairness assessment, individual calibration, confidence
interval, significance test, independent holdout, causal institutional result,
whole-society validation or Lean proof. Revised, rounded and seasonally adjusted
aggregate data and reused histories remain dependent. Source hashes verify
retained local files, not external authenticity.

## Reproduce

```sh
python -m empirical.v24.blend_origin_diagnostic --output /tmp/blend-origin.json
python -m unittest tests.test_blend_origin_diagnostic -v
```

The [retained report](../validation/blend_origin/development.json) contains
exact rational values, all state and endpoint comparisons, and the matched
report hash. The CLI verifies retained source files, protects the empirical
input tree and refuses overwrites.
