# Which destinations account for the transition error?

The [labor-origin comparison](BLEND_ORIGIN_DIAGNOSTIC.md) found that the
unchanged blend has higher mean excess Brier than lagged for unemployed (U)
origins, despite a favorable stock-weighted aggregate. This companion asks
which destinations account for that difference and whether mean signed error
or changing errors across months account for it. It retains all nine cells,
all four methods, and the same 24 one-month endpoints. It fits no new model,
changes no predictions and applies no retrospective bias correction.

## Exact equal-month decomposition

For one origin, destination and model, let `r_t = p_t - q_t`, where `p_t` is
the frozen predicted probability and `q_t` is the normalized observed core
flow row. A positive residual means overprediction of that destination's
observed conditional share; a negative residual means underprediction.
Each month receives equal weight. For `n` months:

`mean(r_t^2) = mean(r_t)^2 + mean((r_t - mean(r_t))^2)`.

The three terms are the mean squared residual, squared mean residual and
mean centered squared residual. The denominator is `n`, not `n - 1`. The
identity is evaluated with exact rational arithmetic. Summing the three
destination mean squared residuals gives the origin's mean excess Brier,
without dividing by three. Averaging those origin totals equally recovers
the matched equal-row mean excess Brier. Blend-minus-baseline differences
retain both components, which may have opposite signs.

The mean signed residual is sometimes informally called bias, but here it
is an equal-month discrepancy in this particular development sample, not
the statistical bias of a model estimator. Centered residual variation is
not sampling variance, forecast uncertainty or irreducible error. This is
not a reliability-bin or statistical calibration decomposition.

Two forms of cancellation matter:

- Opposite signed errors can cancel across months. A zero mean residual can
  coexist with substantial mean squared error.
- Within each normalized origin row, residuals across destinations sum to
  zero automatically. Averaging those signed errors across destinations
  would always hide the discrepancy. Squared destination components, not
  signed residuals, are added to recover the row score.

The report also retains each cell's mean prediction, mean observation,
signed mean residual, positive/zero/negative month counts, and every
endpoint residual. No exposure weighting is mixed into this equal-month
decomposition. It does not replace the distinct stock-weighted or
realized-core-weighted comparisons.

## What the inspected U-origin rows show

Signed means are in percentage points below, with prediction minus
observation as the sign convention. These are conditional destination
shares among U-origin core transitions, not changes in the overall
unemployment rate or counts of particular people.

| Destination from U | Blend mean residual | Lagged mean residual | Blend minus lagged cell mean squared residual |
| --- | ---: | ---: | ---: |
| E | +0.667273 | +0.216399 | −0.000028811343 |
| U | −1.054029 | −0.254804 | +0.000140138535 |
| N | +0.386756 | +0.038404 | −0.000097463680 |

The U-to-U cell accounts for the deterioration, while the other two
destination cell scores improve. The blend underpredicts the observed
U-to-U share on average by about 1.054 percentage points, versus 0.255 for
lagged. This is not evidence that it underpredicts in every month.

| U-origin row component | Blend | Lagged | Blend minus lagged |
| --- | ---: | ---: | ---: |
| Mean squared residual / excess Brier | 0.001275822536 | 0.001261959025 | +0.000013863511 |
| Sum of squared cell mean residuals | 0.000170581025 | 0.000011322857 | +0.000159258168 |
| Sum of centered cell residual variation | 0.001105241511 | 0.001250636168 | −0.000145394657 |

Thus lower centered error variation does not guarantee lower mean error:
for this origin state, the larger squared mean residual more than offsets
that reduction. These are finite-sample accounting contributions, not
causal explanations of why the models behave differently. The report also
retains the E- and N-origin decompositions and comparisons against pooled
and identity matrices, without choosing only favorable cells or methods.

## Reproduce and verify

```sh
python -m empirical.v24.blend_residual_diagnostic --output /tmp/blend-residual.json
python -m unittest tests.test_blend_residual_diagnostic -v
python -O -m unittest tests.test_blend_residual_diagnostic -v
```

The [retained report](../validation/blend_residual/development.json) hashes
both upstream reports. The diagnostic requires the exact same complete
origin/target endpoint pairs in the matched Brier and one-month forecast
reports, one baseline matrix record per origin, and matching forecast
provenance. It never silently intersects endpoint sets. Every normalized
3-by-3 prediction and observed matrix is checked, every row score is
reconciled against the matched expected and excess Brier, and the summary
is reconciled against the existing equal-row score. The input matrices
accept bounded exact rational text or exact numbers, not floats or booleans.
The blend matrix must also equal the exact convex combination of the
baseline matrices at its retained 0.001-grid weight. A score-preserving
matrix change cannot silently reverse the residuals.

Tests reconstruct the baseline predictions and observed conditional rows
from raw CSV, reconstruct each blend using its frozen recorded weight,
independently check all destination components and paired differences,
and test constant-error and opposite-error cancellation counterexamples.
They also check ordering, input nonmutation, shape/type/probability bounds,
endpoint and provenance mismatches, retained-report reproduction and CLI
protections. The CLI verifies the source bundle locally, refuses overwrites
and protects the empirical input tree. Existing upstream reports and
sources are preserved.

## Evidence boundary

The observations are revised, rounded and seasonally adjusted aggregate
survey estimates, not true individual probabilities, unique person-trials
or independently measured outcomes. The core table excludes outside-universe
movements. Exact arithmetic does not remove source measurement error. The
24 endpoints and reused training histories are dependent, and the models
and sample were already inspected. Origin-only computation does not restore
historical unrevised information or create a pristine holdout.

E, U and N are labor states, not demographic groups. Neither signed means,
their cancellation, nor the Brier decomposition establishes demographic
fairness, individual calibration, confidence intervals, significance,
a causal institutional effect, whole-society validity or a Lean proof.
Local provenance hashes do not externally authenticate the survey.
