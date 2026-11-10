# Forecast-probability bins for the frozen transition forecasts

The [destination-residual diagnostic](BLEND_RESIDUAL_DIAGNOSTIC.md) reports an
unconditional equal-month mean discrepancy. That average can conceal opposite
signed discrepancies at different forecast levels. This companion describes
fixed forecast-probability bins for all four methods and all nine origin-to-
destination cells, using the same 24 inspected monthly endpoints. No forecast
is refitted, corrected or selected, and the existing results are unchanged.

For each cell and method, a month is assigned by its predicted share to one of
ten fixed bins [0, 0.1), ..., [0.9, 1]. The last bin includes 1. Each nonempty
bin reports its count, average prediction, average observed normalized core
flow share, and prediction-minus-observation residual. Empty bins are retained
with null statistics. Months have equal weight. Bins are method-specific: their
membership can differ, so two models' bin means are not a matched-month contest.

The exact cell identity is

`mean(r²) = sum_b (n_b/n) × mean_b(r)² + sum_b (n_b/n) × mean_b((r − mean_b(r))²)`,

where `r` is predicted minus observed share. This includes within-bin residual
variation and reproduces the unbinned cell mean squared residual. A zero bin
mean can coexist with nonzero error. This identity is not the standard
reliability-resolution-uncertainty decomposition; in particular, the squared
bin mean alone is not the unbinned loss. Bin width is coarse and the choice was
made after this sample had already been examined.

## What the inspected U-to-U cell shows

| Method | Prediction bin | Months | Mean signed residual |
| --- | --- | ---: | ---: |
| Blend | [0.4, 0.5) | 20 | −1.350608 percentage points |
| Blend | [0.5, 0.6) | 4 | +0.428865 percentage points |
| Lagged | [0.4, 0.5) | 19 | −0.621037 percentage points |
| Lagged | [0.5, 0.6) | 5 | +1.136884 percentage points |

Opposite signs show how unconditional means can hide discrepancies, but the
four-month bin is especially sparse. Different methods can place different
months into each bin. These numbers are descriptive conditional shares, not
a claim that one method is better in a matched subset or that either is
calibrated. The report retains all 360 bins, including empty ones.

## Reproduce

```sh
python -m empirical.v24.blend_reliability_bins --output /tmp/blend-reliability-bins.json
python -m unittest tests.test_blend_reliability_bins -v
python -O -m unittest tests.test_blend_reliability_bins -v
```

The [retained report](../validation/blend_reliability_bins/development.json)
hashes both upstream reports and the validated residual summary. Its exact
arithmetic reconciles every cell to the unbinned score. The CLI verifies local
source hashes, protects the empirical input tree and refuses overwrites. Tests
cover all cell bins, boundaries, empty bins, residual cancellation, exact
accounting, nonmutation, provenance and reproduction.

## Evidence boundary

The observations are revised, rounded and seasonally adjusted aggregate survey
flows, not true individual probabilities or independent Bernoulli trials; the
core table excludes outside-universe movements. The 24 endpoints and reused
training histories are dependent and already inspected. Sparse bins and
within-bin cancellation limit interpretation, and exact arithmetic cannot
remove measurement error. Local hashes do not authenticate the source
externally. Labor states are not demographic groups. This analysis establishes
neither individual calibration nor demographic fairness, confidence intervals,
significance, a new holdout, causal institutional effects, whole-society
validity or a Lean proof.
