# Historical NHS waiting-time bands do not identify transfer exposure

Run471 follows the [local transfer funnel](NHS_TRANSFER_FUNNEL.md)
with a separate national denominator check. The original October
2023 NHS England press notice reports **7,705,539 incomplete
referral-to-treatment pathways**, not unique people. Some people
have multiple pathways. Table 1 gives 58.2% waiting up to 18 weeks,
rounded to one decimal percentage point, and 23 treatment-function
margins that reconcile to the national total. The notice reports
377,618 pathways waiting more than 52 weeks, 107,433 more than 65,
10,506 more than 78, and 190 more than 104. This is the December
2023 release, not the later revised data.

The [source and page pins](../empirical/nhs_rtt_age_bands/sources.json)
make the extraction reproducible. The separate UHNM information
request in Run470 counts a local cohort at two sites, with a policy
trigger of at least 40 weeks and additional eligibility checks.
Matching the date does not align its geography, clinical criteria,
unit, or linked pathway identifiers with the national release.

## What the public count margins imply

If n is the pathway count and p is the printed percent in tenths
(e.g. 582 for 58.2%), the reported value defines
`(2p−1)n ≤ 2000x ≤ (2p+1)n` for the hidden within-18 count x,
assuming nearest-tenth rounding and retaining either endpoint tie.
Use integer ceilings and floors. Treatment functions partition
the published total; the sum of their integer margin intervals
intersects the national interval.

| Constraint | Compatible pathways within 18 weeks |
|---|---:|
| National rounded percentage alone | 4,480,771–4,488,476 |
| Sum of treatment-function rounding intervals | 4,478,827–4,486,509 |
| Both simultaneously | 4,480,771–4,486,509 |

The sharper intersection affects only the upper within-18 bound.
It leaves the sharp range for **at least 40 weeks**, under these
count and rounding margins alone, unchanged:
**377,618–3,224,768 pathways**. All greater-than-52 pathways must
be included; none of those within 18 weeks may be included. For
the two endpoints, keep 4,480,771 early pathways and all observed
long-tail bins the same. Put the remaining 2,847,150 pathways
at 19 weeks for the low endpoint or at 41 for the high endpoint.
Intermediate integer counts are attainable by moving any number
of those pathways between the two bins. These are constructed
count allocations, not reconstructions of the actual distribution
or of any patient's eligibility. The independently checked
per-specialty assignments preserve all published rounded margins.

The notice also reports an estimated 92nd percentile of 45.8 weeks
from grouped data. In a separate sensitivity, **if** that estimate
implies the true pathway cumulative share at 40 is strictly below
92%, then strictly more than 8% wait longer than 40. The resulting
lower bound on at-least-40 pathways is **616,444**, with the same
upper bound. This uses only the 40-week cut implication, not the
exact 45.8 value as an observed order statistic, and does not
assert sharpness with the full weekly histogram or percentile
estimator imposed. Using the full published provider-age table
would require separate verification of vintage, bin boundaries,
scope, and linkage. No acceptance or completed-exit rate is
calculated using the national interval or the local contact count.

## Replay and limits

From checkout root with the exact notice in `../source`:

```sh
python3 empirical/nhs_rtt_age_bands/report.py --sources ../source --output /tmp/nhs-rtt-age.json
cmp /tmp/nhs-rtt-age.json empirical/nhs_rtt_age_bands/report.json
python3 empirical/nhs_rtt_age_bands/independent.py --source ../source/nhs_oct2023_press.pdf | diff -u empirical/nhs_rtt_age_bands/INDEPENDENT.txt -
python3 -m unittest discover -s empirical/tests -p test_nhs_rtt_age_bands.py -v
bash lean/check.sh
```

Lean proves interval, containment, sharp count construction and
strict-tail arithmetic statements under their hypotheses, not
that the source captured unique people or a causal exposure.
Original provider-file downloads were not obtained. No society
worlds ran and no simulation parameters or defaults changed.
