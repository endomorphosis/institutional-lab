# DC PUMS logarithmic-score sensitivity

The [retrospective transfer comparison](PUMS_MOBILITY_TRANSFER.md) originally
used categorical Brier loss. This diagnostic asks whether its ranking survives
a different scoring rule, expected natural-log loss. It uses exactly the same
fixed 2023 age-specific and pooled predictions and the already inspected 2024
DC PUMS target, not a fresh holdout or refit.

| Target weighting | Age-specific log loss | Pooled log loss | Age minus pooled | Target-only SDR SE of difference |
|---|---:|---:|---:|---:|
| Population | 0.458107 | 0.500346 | −0.042239 | 0.007045 |
| Equal age-bin | 0.442443 | 0.497508 | −0.055065 | 0.010260 |

Lower is better. The age-specific rule's aggregate advantage persists under
this scoring rule and both weighting conventions. Scores are in **nats per
person**, not percentage points, and their magnitude cannot be compared
directly with Brier losses. This does not establish dominance under every
scoring rule or in every age bin. The pooled rule is better in two bins:
ages 35–39 (age-minus-pooled +0.000295 nats) and ages 50–54 (+0.009015
nats). These are full-estimate contrasts, not bin-level significance claims.

## Calculation

For prediction p and target changed-residence share q, expected log loss is
`−q*ln(p)−(1−q)*ln(1−p)`. All retained predictions are strictly inside (0,1).
The implementation rejects endpoint/out-of-range predictions rather than
silently adding smoothing or clipping. This is an intentionally restricted
comparison, not a general extended-real log-score implementation.

For each of the 80 target replicates, recompute q and the population weights
from that replicate's weighted counts. Equal-age weights remain 1/15. Prior
predictions are held fixed throughout. Compute the paired age-minus-pooled
contrast first, then SDR variance `4/80 * sum((replicate−full)^2)`. This
preserves the pairing of methods within each target replicate; it does not
pair any prior-year and target-year replicate indices.

Signed target replicate ratios, if present, are used without clipping. They
are estimator replicates, not probability distributions; their algebraic
score evaluations need not share ordinary expected-loss bounds. The retained
inputs have zero full/replicate ratios outside [0,1].

Logs, weighted scores and variance use a local 50-significant-digit Decimal
context. The report preserves decimal strings. These are high-precision
numerical calculations, **not exact rational identities or certified numerical
error bounds**. Tests independently reconstruct scores with ordinary float
log/log1p, check all target replicate contrasts and variance, verify zero
contrast for identical predictions, and check endpoint rejection, signed
replicates, input preservation and caller-context independence.

## Reproduce

```sh
python3 -m empirical.pums_mobility.log_score
python3 -m unittest empirical.tests.test_pums_log_score -v
```

Report: `validation/pums_mobility_log_score/report.json`. The validated loaders
and source hashes are reused; fitting occurs before target inputs are read.
No new external dataset or person rows are added. Earlier reports are unchanged.

## Limits

SEs describe target-estimator sampling variability conditional on fixed prior
predictions. They omit prior-estimation uncertainty and cross-year covariance;
no independence assumption, combined uncertainty estimate, confidence interval
or significance test is supplied. The scoring rule was added after target
inspection, so this is retrospective sensitivity evidence, not untouched
forecast validation. DC alone cannot establish geographic generalization,
individual departure hazards, institutional effects or causal mechanisms.
No simulator parameter/default is calibrated or changed, and no new Lean proof
or general conclusion about neomonarchy is claimed.
