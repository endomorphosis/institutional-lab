# A change of operator is not a change of service measure

For models of accountable replacement, keep the date control changes
separate from the period in which users receive service and from the
definition of failure. This benchmark measures both distinctions around four
British rail operating transfers. It does not identify a causal effect of
public ownership or compare political regimes.

## Authority clock and observation clock

The [Office of Rail and Road (ORR) factsheet, page 20](https://www.orr.gov.uk/sites/default/files/2026-02/access-rights-planning-and-use-factsheet-december-2025.pdf#page=20)
records four transfers into public ownership and describes advance licence
conditions. The events are transfers of service operation, not evidence that
riders switched operator by choice, and do not imply that individual journeys
were unchanged. The factsheet omits the year after c2c's July date; the
chronological 2025 grouping agrees with the [Department for Transport's stated c2c date](https://www.gov.uk/government/speeches/public-ownership-railway-passenger-services).
The [ORR calendar](https://dataportal.orr.gov.uk/media/2250/railway-period-dates.ods)
independently supplies each reporting period's start and inclusive end date.

| Reported service series | Transfer, first new-operation day | Last/first official reporting periods | Transfer quarter old/new days |
|---|---|---|---:|
| South Western Railway | 25 May 2025 | 02/03 | 54/37 |
| c2c | 20 July 2025 | 04/05 | 19/73 |
| Greater Anglia | 12 October 2025 | 07/08 | 11/81 |
| West Midlands Trains | 1 February 2026 | 11/12 | 31/59 |

All four transfers are exactly at a period start. The immediately adjacent
periods are 28 days each, so assigning the operation label at this frequency
does not mix the transition day with prior operating days. All four calendar
quarters straddle the transition. A hypothetical one-day delay would already
mix each first period (1 old / 27 new days); there is no evidence such a
delay occurred. The [quarterly methodology, pp. 11–12](https://dataportal.orr.gov.uk/media/w0bg30gk/performance-stats-release-2025-26-apr-jun.pdf#page=11)
uses calendar-day splits when deriving quarterly data from periods, not
counts of each train on each day.

For South Western, the pinned sub-operator table has 84,528 planned trains
in whole pre-transfer periods, 43,035 in the whole post-transfer period,
and 44,004 in the next period, only 9 of whose 28 days fall in the quarter.
A day-prorated **sub-operator illustration** puts 40.35% of quarterly
planned entries after transfer. With no daily train counts or constraints
on how trains are spread over the last period, allocating between zero and
all of that period's entries to its first nine days gives 33.74%–50.73%.
These are assumption-based extremes, not a reconstruction of actual rail
schedules, measured passenger exposure, or the published quarterly
operator aggregate. The ORR says revised operator totals and sub-operator
sums may differ.

## What counts as a cancellation?

Use [ORR Table 3167](https://dataportal.orr.gov.uk/statistics/performance/passenger-rail-performance/table-3167-disaggregated-train-punctuality-and-reliability-performance-by-sub-operator-periodic/)
in a single pinned API snapshot. Keep the four transfer pairs and two
neighboring periods for each, 44 sub-operator records. Pool planned
denominators and full/partial counts; do not average the printed percentages.
The reported series use consistent sub-operator labels inside each
comparison, not necessarily identical train schedules. ORR's usual
cancellations measure scores a full cancellation as 1 and a partial as
1/2. It uses the timetable finalized at 22:00 the previous evening and
excludes services removed before that cutoff. A lower score is better on
this measure, not necessarily better overall. Station-stop counts are
retained as separate context and are never the cancellation denominator.

| Service | Adjacent-period weighted rate, old → new | New minus old, percentage points | Two periods per side, change |
|---|---:|---:|---:|
| South Western Railway | 1.956% → 3.529% | +1.573 | +1.757 |
| c2c | 1.341% → 1.726% | +0.386 | +0.007 |
| Greater Anglia | 2.323% → 2.316% | −0.007 | −0.218 |
| West Midlands Trains | 5.560% → 2.955% | −2.604 | −1.383 |

The two-period rows pool train counts, not daily rates; SWR's first and
West Midlands' last periods are 26 and 31 days, respectively. No estimates
are discarded for going in opposite directions.

For Greater Anglia, full cancellations rose from 586 of 34,346 planned
to 622 of 34,386, while partial cancellations fell from 424 to 349.
At an illustrative weight 0 on a partial cancellation the change is
+0.103 points; at the ORR half-weight it is −0.007 points; at weight 1
it is −0.117. The exact sign reverses at weight 606508/1296455, about
0.468. This interior crossing does not persist in the wider two-period
comparison. The two alternative weights test the measurement definition,
not which severity weight riders prefer. No significance inference is
made from the small adjacent difference.

## Proof and model boundary

[Lean 4](../lean/RailTransfer.lean) checks half-open date partitions,
the boundary and one-day-slip cases, and the Greater Anglia cross-multiplied
sign and tie arithmetic. It also checks the conditional count bounds,
not source truth, regulatory authority or a counterfactual service
outcome. The exact replay compares observational counts. The hypothetical
delay and alternative scoring weights are sensitivity cases, not historical
events. No society model defaults, regime predictions or calibration
parameters changed.

For testing executive replacement, log control dates, actual operations
and the observation denominator separately. Score partial loss using
an explicit, common rule. These adjacent comparisons have no untreated
counterfactual, cannot isolate ownership from timetable, season, disruptions
or service mix, and do not measure passengers' ability to exit.

## Reproduce

```sh
python -m empirical.rail_transfer.replay --output /tmp/rail-transfer.json
cmp /tmp/rail-transfer.json empirical/rail_transfer/report.json
python -m unittest discover -s empirical/tests -p test_rail_transfer.py -v
```

For raw replay, save the four public URLs under the names in
[sources.json](../empirical/rail_transfer/sources.json), and run replay
with `--sources /path/to/sources` or set `ORR_TRANSFER_SOURCE_DIR` for the
test. It verifies size and SHA-256 before extraction and uses optional
Poppler `pdftotext`. The mutable API may later revise; a mismatch is a
new snapshot and does not replace the pinned values.
