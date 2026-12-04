# Did new FOIA appeals close faster at equal follow-up?

The [fiscal ledger](FOIA_APPEAL_BRIDGE.md) distinguishes throughput from the
number of new appeals closed by September 30. Even comparing **only** new
appeals at the fiscal cutoff can compare cases with different opportunities
to close. This benchmark uses the same length of follow-up in both years
and counts closure separately from a reversal or remand disposition.

## Cohort and clock

Use the pinned public raw CSVs and XML reports for
[DOJ FY2024](https://www.justice.gov/oip/department-justice-annual-foia-report-fy-2024)
and [FY2025](https://www.justice.gov/oip/department-justice-annual-foia-report-fy-2025).
The frame is new administrative appeals received by the Office of Information
Policy in each fiscal year, not initial FOIA requests or opening-backlog
appeals. First reconcile each year's fiscal stock/flow and disposition
counts with the XML. Then include only appeals received early enough for
180 calendar days to have elapsed by the inclusive September 30 reporting
cutoff. The eligible receipt window is October 1 through April 3 in both
years. This includes 1,218 of 2,577 new FY2024 appeals and 1,132 of 2,484
new FY2025 appeals. Late arrivals are excluded from all fixed horizons,
even if they closed quickly.

Hold each year's eligible cohort fixed at 30, 60, 90 and 180 days. Count
a recorded closure on the landmark day as closed on time **for this
descriptive threshold**; later closures and appeals with no closure date
are not closed by that landmark. Split closures into affirmed,
partial reversal/remand, full reversal/remand, other closure, and
unclassified closure. A blank outcome is not an affirmance, and makes no
contribution to the recorded reversal/remand count. No underlying request
or appeal identifier is exported.

## Observed incidence in the eligible cohorts

| Calendar days | FY24 closed | FY25 closed | FY24 reversal/remand | FY25 reversal/remand |
| ---: | ---: | ---: | ---: | ---: |
| 30 | 200 (16.42%) | 178 (15.72%) | 22 (1.81%) | 2 (0.18%) |
| 60 | 387 (31.77%) | 386 (34.10%) | 53 (4.35%) | 20 (1.77%) |
| 90 | 580 (47.62%) | 530 (46.82%) | 85 (6.98%) | 40 (3.53%) |
| 180 | 978 (80.30%) | 858 (75.80%) | 174 (14.29%) | 107 (9.45%) |

Percentages use **all** eligible appeals in the respective year, not only
the closed cases. In the all-arrival fiscal-cutoff comparison, the closure
share rose from 2,107/2,577 (81.76%) to 2,116/2,484 (85.19%). But fixed
day-180 closure among eligible early arrivals fell by 4.50 percentage
points, and recorded reversal/remand fell by 4.83 points. The day-60
closure share rose, so the fixed-horizon comparison does not give a
uniform speed ordering. In the fixed cohort no closed disposition is
unclassified at any tested horizon; one late FY2024 arrival has an
unclassified closure by fiscal year end.

The different signs for fiscal-cutoff closure and day-180 closure do
not isolate a timing effect: both the selected arrival cohort and its
measurement window differ. The year comparison does not adjust for case
mix, staffing, seasonal composition, or any other changes.

## Proof and evidence boundary

**Lean 4:** On the same supplied list, counts cannot fall when the horizon
widens and the selected disposition class expands. Recorded reversal/remand
is therefore cumulative and never exceeds all closures. The proof checks
an inclusive boundary and unclassified closure on a small fixture; it
does not verify raw data, calendar parsing, or compliance.

**Empirical:** These are descriptive, equal-follow-up counts in two
restricted agency cohorts, not estimates for all arrivals. Calendar
days from receipt are not a statutory clock. The source combines reversal
and remand labels and does not tell us if a remedy was delivered, if an
appeal was meritorious, why a decision took longer, or which institutional
arrangement performed better. No worlds or simulator settings changed.

```sh
python3 -m empirical.foia_appeal_bridge.fixed_horizon /path/to/sources
python3 -m unittest discover -s empirical/tests -p test_foia_appeal_fixed_horizon.py -v
```

Use the four same named, hash-pinned CSV/XML files as in the fiscal ledger.
