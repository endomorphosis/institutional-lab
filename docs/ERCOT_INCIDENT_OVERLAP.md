# Reported incident concurrence during the February 2021 cold event

Run 360's [coalition fixture](COALITION_READINESS.md) shows why marginal readiness rates need not identify how often actors are ready together. This historical reliability benchmark tests a related measurement choice: how much extra concurrence remains when the independent baseline preserves incident rates **within the same day**, rather than averaging over the whole event first? It does not estimate political readiness or change the simulation.

## Observational frame

The [ERCOT March 12 release](https://www.ercot.com/news/february2021) contains the [original workbook](https://www.ercot.com/files/docs/2021/03/12/Unit_Outage_Data_20210312.xlsx), pinned by SHA-256. The [PDF companion](https://www.ercot.com/files/docs/2021/03/12/Unit_Outage_Data_20210312.pdf) describes the onset-selected February 10–19 outage and derate records, entered in the Outage Scheduler by noon February 20. These preliminary, resource-reported entries may not match physical operating state; reports shorter than two hours were not required. Outages starting before February 10 are outside this release even if still active, and resources absent from the file are not assumed ready. This is not a fleet roster, generating capacity denominator, or reliability score.

Define a reported incident as an interval with a positive **listed** reduction, not one recomputed from the two capacity fields. Count distinct station-unit pairs, not tickets or megawatts. Union qualifying intervals per pair, clip them to the source-clock window from February 10 at 00:00 through February 20 at 00:00, and sample each half-open minute. A zero outside reported intervals means only that no qualifying record is active in this workbook. No asset-level results or current grid assessment are published.

## Observation versus the two baselines

Write `K` for the number of units with a qualifying report active in the same minute. `K*(K-1)/2` counts unordered jointly affected pairs without selecting a threshold. The diagnostic compares the observed mean pair count with two exact expectation calculations:

- **Pooled:** At a uniformly sampled minute, treat each reporting unit as an independent Bernoulli indicator with the unit's full-window reported fraction.
- **Day-conditioned:** Select a day by its share of minutes, then use independent indicators with that day's per-unit reported fractions. This preserves the time-varying day means. It does not condition on within-day weather, repair, reporting processes, fuel supply or other factors.

Both nulls preserve the observed mean of `K`. These are assumed comparison distributions, not data-generating models, significance tests, or estimates of what would happen without the freeze. In particular, the difference between the nulls measures the role of stratifying the baseline, not a causal attribution to temperature.

The report contains 2,599 listed rows, of which 2,525 have a positive reported reduction; these cover 583 station-unit pairs and 3,860,527 reported unit-minutes after clipping and union. Of those positive rows, 254 end beyond the window. The report also gives probabilities for a uniformly drawn distinct pair from all 585 listed keys, including two keys with only zero reports; the pair counts below are unaffected by that denominator. The observed mean number of jointly affected pairs per minute is **40,825.01**, versus **35,845.95** under pooled independence and **40,576.62** under day-conditioned independence. The excess falls from **4,979.05** to **248.39** pair-minutes per minute, about 95% smaller, without disappearing. The underlying observed rows did not change; only the null changed.

## Formal scope and calibration limit

[Lean](../lean/IncidentOverlapMoments.lean) proves a two-equal-strata accounting identity for one pair. For incident durations `a1,a2` and `b1,b2`, the difference between the conditioned and pooled nulls, scaled by four times the squared stratum length, is `(a1-a2)*(b1-b2)`. Conditioning raises the null for similarly moving rates and lowers it for oppositely moving rates. The exact historical aggregates are from Python, independently replayed, not a Lean theorem about ERCOT.

The residual is descriptive and could reflect dependence or shared within-day conditions, selection, and reporting. There is no claim about dispatch, willingness, political sanctions, or any regime's performance. For institutional calibration, observe comparable episodes in a fixed eligible roster and preserve common decision-time conditions before treating remaining concurrence as additional dependence.

## Reproduce

Run from the repository root with the unmodified [March 12 workbook](https://www.ercot.com/files/docs/2021/03/12/Unit_Outage_Data_20210312.xlsx). The workbook is not redistributed here.

```sh
python3 -m empirical.ercot_outage_overlap.build_benchmark /path/to/Unit_Outage_Data_20210312.xlsx \
  | diff -u empirical/ercot_outage_overlap/benchmark.json -
python3 -m unittest discover -s empirical/tests -p test_ercot_outage_overlap.py -v
```
