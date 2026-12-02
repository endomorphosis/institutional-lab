# Fast closure and grant decisions are distinct FOIA outcomes

A transparency mechanism needs more than an administrative closure
clock. Use the exact joint distribution of time and disposition in
the Justice Department's published fiscal year 2025 request rows as a
benchmark for that distinction.

## Empirical replay

The [DOJ FY2025 FOIA report](https://www.justice.gov/oip/department-justice-annual-foia-report-fy-2025)
provides a [raw CSV](https://www.justice.gov/oip/media/1437261/dl?inline=)
and [annual XML](https://www.justice.gov/oip/media/1437156/dl?inline=).
Select non-consultation rows with a completed date from October 1,
2024 through September 30, 2025, inclusive. Of 192,814 data rows,
2,189 are consultations and 43,038 non-consultations lack a completed
date; no other non-consultation completions fall outside the window.
All 147,587 retained rows have valid nonnegative elapsed time and
distinct component/request keys. No request keys or raw rows are
retained here.

The [raw-data field guidance](https://www.justice.gov/oip/media/1370606/dl?inline=)
defines initial receipt, closure and the recorded tracks. The disposition
coding is cross-checked against the annual report totals.

"Fast" means no more than 30 calendar days from initial receipt to
completion; it is not the statutory response clock. "Grant" means a
full or partial grant disposition (CSV code 1 or 2), not proof of
receipt of documents. Compare both disposition totals and all
completed rows with the XML section on request dispositions. The
annual XML and the sum of its 32 components both have one more
partial grant (and one more closure) than the CSV. The difference is
in Civil Rights: 133 partial grants and 631 closures in XML versus
132 and 630 in CSV. Full grants agree. The difference is preserved,
not imputed or discarded by forcing the frames to reconcile.

| Recorded track | Fast with grant | Fast without grant | Slower with grant | Slower without grant |
| --- | ---: | ---: | ---: | ---: |
| Simple | 35,600 | 58,531 | 24,441 | 3,149 |
| Complex | 1,911 | 7,537 | 6,660 | 7,390 |
| Expedited | 1,180 | 65 | 227 | 65 |
| Unrecorded | 0 | 589 | 0 | 242 |
| Total | 38,691 | 66,722 | 31,328 | 10,846 |

71.42% closed by the descriptive cutoff, but only **26.22%** both
closed by then and recorded a grant. Of fast closures, **36.70%**
recorded a grant. The grant share of faster closures is lower than
among slower closures within the simple and complex tracks, but
higher within the expedited track. These comparisons do not
identify effects of granting, speed, or track. The report repeats
the aggregate calculation at 14, 60 and 90 days.

## What the published margins alone cannot tell us

If only the raw frame size, fast count and grant count were known at
day 30, the joint count could be anywhere from **27,845 to 70,019**.
Knowing those margins within each recorded track narrows the sharp
integer endpoints to **33,566 and 69,857**. Assuming independence
within tracks instead gives about **51,018**, still over 12,000 above
the observed cross-tab count. That estimate is a hypothetical
calculation from marginals, not a data substitute.

Lean 4 proves the sharp two-by-two feasibility characterization,
checks the pooled endpoints and observed cell, and proves how
separate strata's bounds add. It does not verify the CSV, the XML
mapping, the legal clock or the meaning of a decision.

## Model use and limitations

This is a closed-case benchmark, not a cohort of arrivals. It excludes
unfinished requests, uses calendar days rather than business days from
perfection with adjustments or tolling, and does not establish
timeliness under law. It does not measure whether a denial was
justified, whether disclosure was complete or useful, actual delivery,
how other agencies behave, or the effect of any political regime.
For a simulation, keep request completion, a positive disposition,
and delivery distinct. No simulation parameters or political outcomes
are changed in this assay.

```sh
python3 -m empirical.foia_closure.replay raw.csv annual.xml
python3 -m unittest discover -s empirical/tests -p test_foia_closure.py
```

The CLI checks both source hashes. See the
[retained aggregate](../empirical/foia_closure/report.json).
