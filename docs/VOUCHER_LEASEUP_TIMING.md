# Matching the year-end voucher rate does not match the timing

The [agency coverage audit](VOUCHER_PHA_LEASEUP.md) bounded the 2018–2022
decline in one-year lease-up using a public agency workbook. That
workbook has no 60-, 90-, or 180-day rates. This separate benchmark uses
only [Exhibit 5 of the Furman Center report](https://furmancenter.org/files/Success_Rates_in_the_Housing_Choice_Voucher_Program_508.pdf#page=11),
not a combination of workbook and report denominators. The report
measures elapsed time from new voucher search issuance to lease-up;
lease-up need not involve moving to a different home.

## Observed checkpoints

| Within elapsed days | 2018 | 2022 |
|---|---:|---:|
| 60 | 33.6% | 22.4% |
| 90 | 46.6% | 32.6% |
| 180 | 62.6% | 50.1% |
| 365 | 65.7% | 57.3% |

Among searches that succeeded within 365 days, the share that did so by
day 90 fell from **70.93% to 56.89%**. The share succeeding on days
181–365 rose from **4.72% to 12.57%**. These are ratios of the published
checkpoint rates, not separate microdata estimates.

## Test a fixed timing shape

Hold the 2018 distribution of timing **among within-year successes**
fixed. Rescale by the *observed* 2022 annual rate, giving the model
the right year-end level by construction. Even with that advantage,
the model overpredicts all three earlier milestones:

| Elapsed day | Predicted 2022 cumulative lease-up | Predicted minus observed | With display rounding |
|---|---:|---:|---:|
| 60 | 29.30% | +6.90 pp | +6.76 to +7.05 pp |
| 90 | 40.64% | +8.04 pp | +7.88 to +8.20 pp |
| 180 | 54.60% | +4.50 pp | +4.31 to +4.68 pp |

If instead the day-90 lease-up rate were the only observation, the same
2018 clock would imply **45.96%** by year-end, not **57.3%**. Its error
would be **−11.54 to −11.13 percentage points** after allowing rounding.
No early warning threshold or prediction rule was fitted or validated:
these are inspected cohorts and retrospective diagnostics.

## Rounding and formal boundary

Treat each reported percentage as lying within a closed half display unit
(±0.05 percentage points), independently except that every contrast uses
the same value everywhere a given checkpoint appears. The bands are
disjoint within each year, so every box corner is an ordered cumulative
series. Each reported ratio or anchored residual is monotone or
linear-fractional in each coordinate with others fixed and positive
denominators; extrema occur at corners. The 256-corner replay retains
exact fractions and no invented number of searches.

The first two elapsed bins lose conditional mass and the last two gain
for every allowed rounded series. Thus the **four-bin total variation
distance** (half the sum of absolute changes in bin shares) equals the
day-90 conditional share gap: **14.03 points**, with an exact rounding
envelope displayed to two decimals as **13.77–14.30**. It lower-bounds
the distance for any compatible finer timing distribution because
grouping cannot increase total variation. It does not imply that a
specific set of people was delayed or that each deadline had an effect.

[Lean 4](../lean/VoucherLeaseupTiming.lean) proves the four-bin identity,
the day-90 sign under the stated rounded integer grid, and the relation
between the forward and inverse residual signs after clearing positive
denominators. Lean does not verify the source data, the extraction, or
the causes of the timing difference. Exposure, viable destinations,
rules, reporting and search cohorts can all change. No timing within a
bin or outcomes beyond one year are inferred. These empirical
measurements can reject a fixed timing assumption for this benchmark;
they are not a fitted society-model clock, a welfare comparison, or
evidence for or against a regime. No simulations were run or changed.

```sh
curl -fL https://furmancenter.org/files/Success_Rates_in_the_Housing_Choice_Voucher_Program_508.pdf -o /tmp/furman.pdf
python3 -m empirical.voucher_pha_leaseup.timing /tmp/furman.pdf > /tmp/furman-timing.json
cmp /tmp/furman-timing.json empirical/voucher_pha_leaseup/timing_report.json
python3 -m unittest discover -s empirical/tests -p test_voucher_leaseup_timing.py -v
```
