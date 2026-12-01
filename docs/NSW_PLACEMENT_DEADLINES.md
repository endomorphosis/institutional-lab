# Do reported housing wait medians identify placement by a deadline?

The [NSW register benchmark](NSW_HOUSING_REGISTER_BENCHMARK.md)
separates active applicants, new entries and tenancies. The
[Audit Office's 2023–24 report](https://www.audit.nsw.gov.au/our-work/reports/social-housing)
also gives median waits for the people who obtained housing: 20.1 months
for 1,979 general placements and 3.5 months for 6,278 priority placements.
How tightly do even these **placement-conditioned** summaries constrain a
simulator's deadline counts? No applicant-level data or additional outcomes
are imputed.

Treat the reported medians as exact and durations as nonnegative real
values. Use the middle observation for odd counts, and the average of
the two central observations for even counts. A deadline includes waits
equal to it. These are compatibility bounds, not an estimate of the
conditional timing distribution or confidence intervals.

| Deadline | General: compatible count | Priority: compatible count | Pooled share of 8,257 placements |
| --- | ---: | ---: | ---: |
| 6 months | 0–989 | 3,139–6,278 | 38.02–88.01% |
| 12 months | 0–989 | 3,140–6,278 | 38.03–88.01% |
| 24 months | 990–1,979 | 3,140–6,278 | 50.02–100.00% |

For an odd sample with central rank k+1, a deadline below the median
permits at most k timely waits; at or above it at least k+1 are timely.
For an even sample of size 2k and median m, below m at most k are
timely. A deadline at or above m includes at least k. At or above
2m, even the upper central wait must be timely: its sum with a
nonnegative lower central wait is 2m. Thus at least k+1 are timely.
If the published even-sample median need only split the sample in
half rather than average the two central waits, the 12- and 24-month
lower bounds drop by one household. The substantive range is unchanged.
Modest rounding of either published median to one decimal place
does not cross any cutoff used in this table.

The endpoints are sharp for the stated duration and median constraints.
For example, a priority sample with 3,139 at zero, one at 7 months,
and 3,138 at 13 months has median 3.5 and just 3,140 timely at
12 months. Another has everyone at 3.5 months. General placements
can all be at 20.1 months or have 989 at zero with 990 at 20.1.
Combining the group endpoints yields the pooled extremes. These
are mathematical witnesses, not reconstructed household histories.

[Lean 4](../lean/PlacementMedianDeadline.lean) proves the scaled
central-duration inequalities and the integer rank implication.
Python constructs and verifies attaining histograms, with an exhaustive
small-roster test. Neither calibrates placement from waitlist entry,
identifies queue delays for people still waiting, or measures the
causal effect of priority. A simulator could match these published
medians and still disagree sharply on the fraction placed within a year,
even among placements. A full calibration needs dated entry cohorts
and their dispositions, including still waiting or removed. No
simulator defaults changed and no worlds ran.

Reproduce: `python3 -m empirical.nsw_housing_register.deadlines`.
[Exact report](../empirical/nsw_housing_register/deadline_report.json).
