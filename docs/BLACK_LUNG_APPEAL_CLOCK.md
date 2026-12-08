# Cumulative appeal medians are not paired waits

[GAO-26-107612, Figure 9](https://files.gao.gov/reports/GAO-26-107612/index.html#TOC_FIGURE_8)
shows cumulative time **from filing**, separately for closed miner
claims reaching each stage. The claims were filed from January 2013
through mid-August 2024. The report's methodology uses the first
instance of a stage for timeframe analysis; closure includes
stage-specific 30/60/90-day rules and withdrawals. The figure is
not an event-level extract and does not measure when a claimant
received a notice, accessed a payment, or had a chance to act.

| Stage (first occurrence) | Claims at stage | Printed cumulative median (years) |
| --- | ---: | ---: |
| Proposed Decision and Order issued | 52,256 | 0.7 |
| Administrative Law Judge decision | 3,876 | 3.4 |
| Benefits Review Board decision | 1,276 | 4.9 |
| Court of Appeals decision | 59 | 6.7 |

## Pairwise identification check

The figures 2.7, 1.5 and 1.8 years are arithmetic differences of
consecutive printed cumulative medians. A within-claim median wait
would require **paired timestamps for the same claims**. For the
bounds we treat the later-stage claims as a subset of the earlier
ones. In each comparison that subgroup is smaller than half of
the earlier cohort, so its earlier dates can vary without changing
the earlier-cohort median.

For example, hold each of the 3,876 later cumulative times at 3.4
years and the other 48,380 earlier times at 0.7. Assign those
3,876 earlier times all to 3.4, or all to zero. Both hypothetical
panels have the printed counts and medians and respect nonnegative
ordered dates, but their paired median lags are zero and 3.4 years.
The zero is an endpoint of this information set, not a claim that a
real appeal can happen instantly. Additional minimum processing
intervals or linkage would narrow the information set.

More generally, lag lies between zero and each person's later
elapsed time. Pointwise order is preserved by sorting into order
statistics, so the matched median lag cannot exceed the later
cumulative median. Exact endpoint panels make the bounds sharp
under these assumptions. The three **pairwise** intervals are
[0, 3.4], [0, 4.9] and [0, 6.7] years. In each pair, the fraction
with a lag strictly above the displayed difference ranges from
0 to 1 under the same information. These are endpoint witnesses
for each pair separately, not a reconstructed joint four-stage
history. Treating the rounded labels as exact is a sensitivity
convention; it does not recover the unrounded medians.

## What to use in the model

Use the reported margins to distinguish reach from time since filing.
Do not use the reported differences as direct estimates of feedback
latency, cohort-specific paired waits, actual appeals options,
payment exposure or the effect of getting feedback earlier. In
particular, closure conditioning, access to later stages and case
mix are not randomized. The Lean proofs check conditional
chronology, middle-rank indices and midpoint ordering, not the
source, the synthetic panel construction or a political regime.

The [fixture](../empirical/black_lung_appeal_clock/stages.json)
records both official source hashes. The
[report](../empirical/black_lung_appeal_clock/report.json)
contains collapsed synthetic endpoint panels, not claimant rows.
No simulation engine, default, or prospective run changes.

```sh
python -m empirical.black_lung_appeal_clock.replay
python -m empirical.black_lung_appeal_clock.independent
python -m unittest empirical.tests.test_black_lung_appeal_clock -v
bash lean/check.sh
```

Supply the exact HTML and Figure 9 PNG via `--html` and `--figure`
to check the official bytes as well.
