# Appeals throughput does not measure new filers' access to timely redress

An independent appeals channel can discipline an institution only insofar as
people can use it and decisions are timely and effective. A model should not
calibrate that channel by dividing one year's completed appeals by the number
filed in the same year. The numerator can include cases filed in prior years.

## Two official views of the workload

The frozen source transcribes FY 2023–25 **actuals** from [EEOC's FY 2027
Congressional Budget Justification, Table 10, printed page 29](https://www.eeoc.gov/sites/default/files/2026-04/Fiscal_Year_2027_Congressional_Budget_Justification_-_508.pdf#page=34)
and selected cells from [EEOC's No FEAR appeals tables](https://www.eeoc.gov/no-fear/equal-employment-opportunity-data-posted-pursuant-no-fear-act-appeals)
as read December 2, 2026. No live download is needed to replay. The budget
table describes a broader appellate program, including certain grievance
and MSPB matters. The No FEAR regulation's posting requirement, [29 CFR
1614.707(b)](https://www.ecfr.gov/current/title-29/subtitle-B/chapter-XIV/part-1614/subpart-G/section-1614.707),
describes Part 1614 appeals; the EEOC web table labels the cells 706.
Do not assume the universes, revision dates, or inventory rules match.

FY 2025's budget table reports 5,292 resolutions and 3,779 receipts, a
throughput-to-inflow ratio of **140.04%**. That ratio is valid arithmetic,
but not a chance that a new filer received a decision. The same table lists
5,186 opening, 8,972 total workload and 3,680 pending. Opening plus receipts
is 8,965, seven fewer than the reported workload. We preserve that positive
seven as an unexplained arithmetic difference, not seven identified transfers
or reopened cases. The published workload minus resolutions matches published
pending.

## What the posted filing-year split adds, conditionally

The descriptive preamble to No FEAR's last table refers to cases filed before
the reporting year, but its row label literally says **“Pre-FY 2025 pending
Appeals”** under every year column. Only FY 2025 agrees with both readings.
FY 2023 and FY 2024 reconstructions in the JSON are sensitivity to reading the
preamble as a moving cutoff, not established year-specific subgroup counts.
The regulation describes appeals pending for any length of time during the
fiscal year; that does not itself establish that the published cells are
comparable year-end inventory snapshots. The following bridge assumes
closing-stock semantics, an aligned accounting frame across snapshots, and
no other inflows, reclassifications or revisions. It does not identify cases.

Under those assumptions, use the No FEAR FY 2024 pending total (5,212) as
FY 2025 opening stock. FY 2025 reports 3,779 filed and 3,680 pending, including
1,183 older appeals. The implied partition is:

| No FEAR FY 2025, conditional | Starting count | Pending at close | Absent from closing stock |
|---|---:|---:|---:|
| Opening cohort | 5,212 | 1,183 | 4,029 (77.30%) |
| Newly filed | 3,779 | 2,497 | 1,282 (33.92%) |
| Combined | 8,991 | 3,680 | 5,311 (59.07%) |

Without the closing filing-year split, those same aggregate No FEAR margins
permit **99 to 3,779** new filings absent from closing stock (2.62%–100%).
Both endpoints are attainable: put the maximum possible number of new filings
in closing stock, or put all closing cases in the opening cohort. The
conditional split is more informative than the aggregate, but still does not
identify days since filing. Appeals filed early and late in the year get
different time at risk. An appeal absent from an inventory is not necessarily a
merits decision, a favorable ruling, a paid award, or executed relief.

The FY 2025 conditional No FEAR residual of 5,311 exceeds budget-table
resolutions by 19. The signed difference reconciles arithmetically: +26 in
opening stock and −7 for the budget workload difference; receipts and closing
totals match. This is **not** reconciliation of case records or attribution
of the difference to a particular administrative process. No FEAR also
reports an all-appeals mean processing time of 452 days in FY 2025 and 313
in FY 2024; those are separate published measures, not durations for the
new filers above.

## Verification and model use

Lean 4 proves the sharp integer bounds with a witness for every feasible
value and checks the cohort and signed source balances. Python replays
the transcription with exact fractions, preserves the source differences,
and tests the bounds against exhaustive small stock partitions. Neither
establishes the premises for actual EEOC cases.

For calibration, record opening-aged and newly filed cases separately,
then seek linked filing, decision, and executed-remedy dates before estimating
a delay or success probability. These administrative margins do not identify
procedural versus merits resolution, a queue discipline, or causal
governance effects. No simulator default or political-regime ranking changes.

```sh
python3 -m empirical.eeoc_appeals.cohort_bridge
python3 -m unittest discover -s empirical/tests -p test_eeoc_appeals_cohort_bridge.py
```

For a distinct recipient-side benchmark after remedies are allocated, see the
[CFPB redress denominators](CFPB_REDRESS_DENOMINATORS.md).
