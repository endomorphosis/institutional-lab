# Age-specific DC PUMS mobility and joint sampling covariance

This extends the separate 2024 District of Columbia PUMS pilot, **not** the
B07001 estimator. It uses the same public source archive, variable definitions
and 80 person replicate weights. No new person data are acquired.

## Reproduce

From repository root:

```sh
python3 -m empirical.pums_mobility.age_profile
python3 -m empirical.pums_mobility.age_profile --source-zip /path/to/csv_pdc.zip
python3 -m unittest empirical.tests.test_pums_age_profile -v
```

The retained report is `validation/pums_mobility_dc_age/report.json`.

## Selected descriptive results

All 15 bins, including unfavorable or imprecise estimates, remain in the report.
These three examples illustrate scale, not a subgroup selection rule:

| Age | Sample records | Changed-residence share | Sampling SE, percentage points |
|---|---:|---:|---:|
| 18–19 | 242 | 57.9166% | 6.4008 |
| 20–24 | 586 | 46.1744% | 3.4402 |
| 75+ | 502 | 5.7250% | 0.9403 |

Sample-record counts are not independent or effective sample sizes.
These are descriptive current-resident age differences, not causal effects of
age, policy or institutions. No significance test for their differences is
performed here.

## Estimand

For each of 15 disjoint current-age bins (1–4, 5–17, 18–19, five-year groups
20–24 through 70–74, and 75+), estimate the weighted share with MIG=2 or 3.
Children below one are outside every denominator. MIG=1 is the complementary
same-house category. The geographic universe includes household and
group-quarters DC residents represented by PUMS.

Matching age-bin labels does not make these estimates or their covariance
interchangeable with B07001: PUMS has additional subsampling and disclosure
processing, and this outcome combines all changed-residence categories.
The source documentation and caveats remain those in the
[pooled pilot](PUMS_MOBILITY_DC_PILOT.md).

## Joint uncertainty, not independence

For each age bin, recompute both the numerator and denominator under each of
the same 80 replicate weights. For bins i,j the SDR covariance is

`(4/80) * sum_r((theta_i,r-theta_i)*(theta_j,r-theta_j))`.

Deviations are centered on the full-sample estimator, not on the replicate mean.
This matrix retains the joint sampling structure supplied by the replicates.
Age bins are not asserted to be independent. The exact rational calculation is
a sum of outer products and therefore has a nonnegative quadratic form.
Displayed matrix entries are rounded binary64 values; do not infer exact rank
or strict positive definiteness from them. This is executable algebra, not a
new Lean theorem.

Diagonal square roots give standard errors; individual approximate 90% margins
of error use 1.645 times the standard error. These are neither simultaneous
intervals nor complete nonsampling-error bounds. Large margins in small groups
are preserved, not used to exclude inconvenient bins.

## Reconciliation and reproduction

Only aggregate weighted sums, sample counts and replicate ratios enter the
repository. Every bin's source sums retain signed replicate weights without
clipping. Summing all bins exactly recovers the original pilot's age-one-plus
denominator and changed-residence numerator for the full estimate and all
80 replicates. The pooled ratio is recomputed from summed counts; it is not
an unweighted average of age shares, nor an average with fixed full-sample
weights under every replicate.

The new derived-source manifest anchors the aggregate file. The original
source manifest remains unchanged. The optional original-archive route checks
its recorded hash, validates the source through the pooled extractor, then
reproduces the age aggregate from those same archive bytes.

Nonpositive replicate denominators or malformed/missing bins are rejected
rather than silently omitted. Tests check age boundaries, full partition
reconciliation, diagonal variance agreement and contrast quadratic-form
identities in addition to source/report reproduction.

This is one-state descriptive sampling uncertainty. No temporal forecast,
geographic generalization, simulator calibration, policy response, institutional
comparison or governance conclusion is established. Existing baseline reports
and defaults are unchanged.

## Retrospective prior-year transfer

The [2023-to-2024 transfer audit](PUMS_MOBILITY_TRANSFER.md) compares prior age
and pooled profiles, retaining target-only SDR variability with predictions
fixed. It does not assume cross-year replicate correspondence or estimate
total training-plus-target forecast uncertainty.
