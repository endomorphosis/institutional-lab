# Can an older correction recover turnover from sparse snapshots?

The [calendar replay](ARCHIGOS_CALENDAR_OBSERVATION.md) compared sparse
snapshots with spell ends in Archigos. Here we ask a different question:
does an estimated correction transport to a later period, and does the
answer change if the target is a state total rather than an interval?

## Design

Construct quarter-start snapshots with the same strict coverage rules as
the replay. Train from January 1950 to January 1980 and evaluate from January
1980 to January 2010. The bookend at 1980 is shared, but events on this date
belong to only one side according to the chosen boundary rule. We use all
source spells to reconstruct coverage, including incumbents already in
office at the first anchor. The held-out windows reproduce the earlier
quarter-start panel. This is a chronological holdout in a single
retrospective archive, not a prospective forecast.

Compare three frozen estimates of the total spell ends in an eligible
state-quarter. Raw counts one if the two incumbents differ and zero
otherwise. Pooled adds the training mean number of missed ends to every
eligible quarter. Endpoint-specific adds one of two training means
depending only on whether the observed people differ. Fit separately under
the two boundary conventions. Neither estimator sees a holdout label,
archive cause, state-specific rate, or regime classification at prediction
time. Coverage is evaluated with the archive: these are **conditional**
tests on windows the archive itself says are covered. Bookends alone do
not supply that guarantee. The correction does not impute archive gaps.

## Findings

Under the main (after-change) boundary convention the training add-on was
0.0030 pooled, or 0.00029 for same-person bookends and 0.08590 for different
bookends. In 19,355 eligible holdout quarters across 176 state codes:

| Frozen estimate | Predicted ends (768 archived) | Squared error per quarter | Sum of absolute state-total errors |
| --- | ---: | ---: | ---: |
| Raw count | 726.00 | .002790 | 42.00 |
| Pooled | 784.74 | .002786 | 80.48 |
| Endpoint-specific | 793.80 | .002765 | 74.81 |

Both corrections reduce absolute **pooled** count error and slightly improve
per-quarter squared error over the whole holdout. But both **increase**
the sum of absolute state-total errors, and both worsen interval squared
error in the 1980s slice. Endpoint-specific alone overpredicts state totals
in 146 of 176 state codes. The alternate boundary convention gives the same
qualitative result: raw 728 against 771; pooled 788.16 and endpoint-specific
797.72. The file also shows states with and without eligible training
windows, scored under exactly the same frozen predictions.

By construction, both estimated corrections get the pooled training
total right. They need not get the state totals right, and over- and
under-counts cancel at the pooled level. A lower interval loss is not
evidence that correction improves cross-state comparisons. The estimates
are fractional expected counts, not recovered integer spell counts.
No bootstrap, assumptions about independence, or parameter optimization
against the holdout were used.

**Lean 4:** For a group with common correction p/q (q > 0), uncorrected
misses summing to H in n intervals give a scaled reduction in squared
loss of p × (2qH − np). For p > 0 it is positive exactly when twice the
realized mean miss exceeds the correction (for a nonempty group).
Lean proves the exact accounting and sign criterion; it does not prove
that a particular forecast transports or validate the archive or Python.

**Use in the Lab:** Keep raw turnover and the full simulator event count
separate. If fitting a measurement correction, validate it at the
aggregation level used for the regime comparison instead of selecting it
on a marginal score. No simulation was rerun and no simulator defaults,
ownership or hereditary outcomes, or institutional rankings were changed.

Reproduce with Python and pandas 2.2.3:

    python3 -m empirical.archigos_snapshot_calibration.assay /path/to/Archigos_4.1_stata14.dta
