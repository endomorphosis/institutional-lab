# Serving charges is not the same as imposing discipline

A credible-enforcement model needs to distinguish an oversight
recommendation, the authority's procedural response, the reported
disposition, and execution of any penalty. Counting the first
observable step as an enforced sanction can exaggerate how reliably
oversight constrains a decision-maker.

The [NYC Comptroller's performance audit FK25PAR20005][audit] follows
650 serious CCRB charge-recommendation **cases**, not 650 people.
Footnote 19 (PDF p. 29, printed p. 24) describes recommendations
from January 4, 2024 through May 29, 2025, and 23 cases with no
available service information. Those dates define the recommendation
frame. The audit's broader scope (PDF p. 38) is not a common follow-up
deadline for those cases. Tables [10][t10] and [11][t11] describe
reported case dispositions, not whether a penalty was fully carried
out or justified.

| Status in the published tables | Cases | Reported discipline | Reported no discipline | Pending or without data |
| --- | ---: | ---: | ---: | ---: |
| Charges served | 541 | 69 | 11 | 461 |
| Known internally retained without serving charges | 86 | 57 | 29 | 0 |
| No service information | 23 | — | — | 23 |
| Total | 650 | 126 | 40 | 484 |

The 461 served cases pending a decision split into 375 with the
Administrative Prosecution Unit and 86 with NYPD. These 86 are not
the 86 internally retained **unserved** cases. The source counts two
closed resignations among the 11 served cases without reported
discipline. This is not a finding of no misconduct, or a claim that
resignation itself was an imposed penalty. The audit's narrative
uses 69 of 78 when those resignations are set aside. The table-based
resolved denominator here is 80. The 23 with unavailable service
information remain unresolved; neither these tables nor this audit
assigns them to a known route or supplies their dispositions here.
That does not rule out records elsewhere. No non-charges cases are
pooled here.

## What the counts do and do not establish

- **Service:** 541 of the 627 cases with service information were
  reported served (86.3%). Retaining all 650 cases gives a service
  fraction bounded by 541/650 to 564/650 (83.2%–86.8%), without
  deciding how to classify the 23 missing cases.
- **Discipline:** 126 of 650 (19.4%) had a reported discipline
  outcome in the tables. This is the confirmed share at the audit
  snapshot, **not an eventual rate**. If the reported terminal
  labels stand and each unresolved case can end either way, the
  full-case eventual share is bounded by 126/650 to 610/650
  (19.4%–93.8%). These are logical completion bounds, not a
  forecast or confidence interval. They do not measure fulfillment
  of the original recommended penalty.
- **Apparent route advantage can reverse:** among resolved cases
  only, served cases show 69/80 (86.3%) discipline, versus 57/86
  (66.3%) retained without service. Keeping all cases on those
  **known routes**, the served share could finish between 69/541
  and 530/541, while the retained share stays 57/86 under the
  fixed-terminal-label assumption. Thus the served-minus-retained
  gap can run from **−53.5 to +31.7 percentage points** rather than
  the resolved-only +20.0. Both endpoints can be attained without
  assigning any of the 23 missing cases to a route. The route and
  follow-up were not randomized, so even a narrowing of these
  bounds would not identify a causal effect of serving charges.

This example supports a measurement requirement, not a verdict on
Yarvin or a calibrated regime parameter. A deadline comparison would
need event-aligned follow-up of the same recommendation cohort,
unresolved cases, reported discipline and separate evidence of actual
penalty execution. Do not treat this selected audit frame as all NYC
misconduct cases.

## Replay and formal scope

The [frozen source](../validation/ccrb_charge_enforcement/source.json)
binds the raw PDF, printed pages and every table subrow. The
[deterministic report](../validation/ccrb_charge_enforcement/report.json)
separates service, full-frame discipline, and the known-route contrast.
The compatibility check refuses a service-to-discipline substitution,
a resolved-only denominator, a fixed deadline without fixed follow-up,
and reuse of conditional bounds as a published observation.

Lean proves that the two endpoint completions can straddle a comparator
and verifies the instantiated count reconciliation and direction
reversal. It proves neither what will be imposed nor whether the audit
counts are accurate. There is no simulation run, parameter or default
change, or fitted estimate.

```sh
python -m validation.ccrb_charge_enforcement.source_replay /path/to/ccrb-nypd-audit.pdf
python -m validation.ccrb_charge_enforcement.assay | cmp validation/ccrb_charge_enforcement/report.json -
python -m unittest discover -s tests -p test_charge_enforcement_coverage.py -v
```

[audit]: https://comptroller.nyc.gov/reports/audit-on-the-timeliness-of-civilian-complaint-review-boards-investigations-and-new-york-city-police-departments-implementation-of-the-boards-recommendations/
[t10]: https://comptroller.nyc.gov/wp-content/uploads/documents/CCRB-NYPD-Final-Report-FK25PAR20005.pdf#page=30
[t11]: https://comptroller.nyc.gov/wp-content/uploads/documents/CCRB-NYPD-Final-Report-FK25PAR20005.pdf#page=31
