# Prior-only PUMS refit variability

This companion to the [retrospective transfer audit](PUMS_MOBILITY_TRANSFER.md)
examines a previously omitted direction of variation: refitting both 2023 DC
PUMS prediction rules while holding the 2024 target estimates fixed. It does
**not** complete a total-uncertainty calculation.

## Reproduce

```sh
python3 -m empirical.pums_mobility.training_variability
python3 -m unittest empirical.tests.test_pums_training_variability -v
```

The report is `validation/pums_mobility_training_variability/report.json`.
It reuses the hash-verified 2023 and 2024 aggregate sources and their official
verification checks described in the transfer audit. No new source or person
rows are added. Both original years' source hashes remain in the report.

## Calculation

For each prior weight column k (full plus 80 replicates), refit the age rule as
`p[a,k] = prior_changed[a,k] / prior_population[a,k]`. Refit the pooled rule as
`q[k] = sum_a prior_changed[a,k] / sum_a prior_population[a,k]`, not as an
unweighted mean of age ratios or a fixed full-sample pooled prediction.

Hold each target full-estimate share `r[a]` and each target weight `w[a]` fixed.
The weight is either the 2024 full-estimate population share or `1/15`.
The paired categorical-Brier score difference is

`D[k] = sum_a w[a] * 2*(p[a,k]-q[k])*(p[a,k]+q[k]-2*r[a])`.

Then calculate `V_prior = (4/80) * sum_(k=1..80) (D[k]-D[0])^2`.
The reference is the full estimate, **not the replicate mean**. Refitting the
rules in the same prior replicate preserves their shared-prior variation;
adding their separate variances would discard that dependence.

All 81 differences under each weighting are retained as exact rational strings.
Variance is calculated exactly and displayed to 50 decimal significant digits;
SE is a floating-point square root. The full scores agree with the preceding
transfer report. Signed replicate ratios are not clipped. This fixture has no
refitted values outside [0,1], but that is checked rather than silently assumed.

| Fixed target weighting | Full age minus pooled Brier | Prior-only refit SDR SE |
|---|---:|---:|
| Target population | -0.0298280521 | 0.0014772218 |
| Equal age bins | -0.0400144044 | 0.0012142819 |

These are nonlinear plug-in scoring-rule variability diagnostics. The target
is fixed computationally; this does **not** establish statistical coverage
conditional on the observed target. No normal-approximation MOE, confidence
interval, p-value, or significance conclusion is supplied.

## What remains unresolved

The existing transfer report varies 2024 target estimates with 2023 predictions
fixed. This report varies 2023 fits with 2024 target estimates fixed. **The two
marginal SDR variances must not be added as an estimate of total variance.**
Cross-year sample dependence is unresolved, replicate indices across years
are not matched, and nonlinear interactions are not recovered by this audit.
The two calculations do not bound total forecast uncertainty or nonsampling
error. They are not a joint bootstrap, independent-year simulation, or a new
holdout validation.

The rules and audit were selected after inspecting 2024. This remains one
state, one transition, coarse endpoint composition, and a simple age-blind
comparator. It supplies neither B07001 uncertainty nor causal policy evidence,
institutional rankings, a test of neomonarchy, or calibration of a society
simulator. No simulator default, earlier report, or Lean theorem changes.
