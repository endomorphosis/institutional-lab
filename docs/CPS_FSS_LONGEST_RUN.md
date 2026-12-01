# How long could a reported food-shortfall spell have lasted?

The [CPS adjacency audit](CPS_FSS_ADJACENCY.md) shows why a count of
days with no food does not identify a two-day streak. A model can also
agree on the number of shortfall days and disagree on the severity of
persistence. This check extends that audit to the longest spell and
several descriptive thresholds (2, 3, 5, 7 and 14 days),
without claiming that any simulated meal phase is a survey day.

## Data and estimand

Use the SHA-256-pinned published aggregate tables from the existing
[CPS audit](../empirical/cps_fss_adjacency/report.json), not newly read
microdata. The inputs are the December 2023 and 2024 HETSSHMF1 count
code frequencies and household supplement weights for one-person
civilian adult households that answered yes to HESSHM1 (went a whole
day without eating in the last 30 days for lack of money for food).
Use the published edited universes, the same within-bucket day ranges,
and [2023](https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec23.pdf)
and [2024](https://www2.census.gov/programs-surveys/cps/techdocs/cpsdec24.pdf)
field documentation. For 2024 code 7 is 6–7 days under the field-specific
dictionary. The later generic table differs. Interpreting it as exactly
7 would not change any longest-run result, but it would change the lower
bounds on the mean and prevalence of at least seven total days.

Affirmative cases lacking a follow-up stay in the denominator and can
have any count from 1 through 30. There are 9 such cases among 147
affirmatives in 2023, and 8 among 155 in 2024. The bounds are conditional
on these reports and interpret each counted occurrence as a distinct
day. Screened and nonaffirmative households are not assigned durations.
Residence tenure is observed at interview, not necessarily on each
shortfall day. No household is linked between waves.

## Sharp bounds and Lean scope

With `k` positive days in a calendar of `N` days, the `N-k` negative
days separate the positives into `N-k+1` slots (including possibly
empty end or interior slots). The least possible longest run is
`ceil(k/(N-k+1))`: a smaller run cap would not hold all positive
days, and filling the slots up to that cap suffices. The greatest
is `k`, realized by putting positives together. Both endpoints are
nondecreasing in `k`. For a reported count range `[lo,hi]`, evaluate
the lower bound at `lo` and the upper bound at `hi`. For an event
`longest >= s`, apply the indicator to each bound; sum weighted
indicators across all observed affirmative households. This gives
pointwise sharp bounds, and componentwise mean bounds, because the
survey supplies no constraints linking different households' dates.
The upper bounds for total days and longest run coincide by design:
all compatible shortfall days might be contiguous.

[Lean 4](../lean/CalendarRunBounds.lean) proves that bounded blocks
have limited capacity and constructs a list of bounded block lengths
for every count up to capacity. A calendar can be recovered by joining
these blocks with one negative day at each separator. For example,
20 positives in 30 days can avoid a three-day run, but 21 cannot;
24 can avoid a five-day run, but 25 cannot. The proofs are finite
combinatorics, not proof of truthful recall, sampling uncertainty, or
the aggregate extraction.

## Findings

Shares and means are conditional on a recorded affirmative response.
The two-day run ranges reconcile exactly to the original audit.

| December | At least 5 shortfall days, anywhere | At least 5 consecutive shortfall days | Weighted mean longest run |
| --- | ---: | ---: | ---: |
| 2023 | 46.24–53.91% | 0–53.91% | 1.16–10.21 days |
| 2024 | 39.67–43.80% | 0–43.80% | 1.19–9.27 days |

In 2024, at least 62.72% reported enough days to establish three
shortfall days somewhere in the month, but only 9.45% are guaranteed
to have had a three-day uninterrupted run. Among cash renters,
33.82–38.96% have at least five days somewhere versus 0–38.96% for
five consecutive days. These bounds are not confidence intervals,
tenure effects, or evidence of a trend. Some tenure cells are small.
No standard errors or corrections for recall or screening are applied.

**Use in the model:** Calibrate counts to count-like survey outputs,
not to adjacent meal-phase zeros or a longest-streak point target.
If a simulation has an independently justified mapping to these
30-day adult reports, a predicted longest-spell distribution can be
checked against the bounds rather than a fabricated observed curve.
Neither this calibration nor a society simulation was run here, and
these results do not compare regimes.

Reproduce the [exact aggregate report](../empirical/cps_fss_longest_run/report.json):

```sh
python -m empirical.cps_fss_longest_run.assay
python -m unittest discover -s empirical/tests -p test_cps_fss_longest_run.py -v
```
