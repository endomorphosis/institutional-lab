# FOIA appeal throughput is not the resolution rate of new appeals

The [FOIA closure benchmark](FOIA_CLOSURE_GRANTS.md) separates closing an
initial request from granting it. This separate benchmark asks what the
same agency's published administrative appeal records say about follow-up:
do headline appeal closures count new appeals resolved, and do recorded
reversals represent completed remedies?

## Empirical stock and flow

Replay the Department of Justice's fiscal year [2024](https://www.justice.gov/oip/department-justice-annual-foia-report-fy-2024)
and [2025](https://www.justice.gov/oip/department-justice-annual-foia-report-fy-2025)
raw CSV and XML releases. Scope is appeal rows handled by the Office of
Information Policy (OIP). Use the appeal receipt and closure dates, not
the initial request dates. Match reported processing and disposition
totals separately. The [raw-data guide](https://www.justice.gov/oip/media/1370606/dl?inline=)
describes the reporting-period boundary and disposition fields. No appeal
identifier, underlying request row, or raw reason text is retained here.

| Fiscal year | Opening pending | Received in year | Closed in year | Ending pending |
| --- | ---: | ---: | ---: | ---: |
| 2024 | 372 | 2,577 | 2,479 | 470 |
| 2025 | 470 | 2,484 | 2,586 | 368 |

Both years reconcile to the XML processing sections. In FY2024,
2,479 appeal rows have a closure date but only 2,477 have a recorded
disposition, consistent with the distinct XML disposition total. The
two blanks remain unclassified rather than being treated as affirmances
or other closures.

FY2025 reports closures equal to **104.1% of new receipts**, because it
closed all 470 records in the opening frame plus 2,116 of that year's
2,484 receipts. Thus **85.2% of newly received appeals** closed by the
fiscal cutoff. The 368 remaining were pending. Cases filed late had
less time to close, so this is not a fixed follow-up horizon.

Among FY2025 closures, 132 of the 470 opening-frame cases recorded a
partial or complete reversal/remand, versus 324 of 2,116 that arrived
that year (28.1% vs 15.3%). These are different observed case sets;
the comparison does not establish an effect of waiting or a change in
review standards. Among all new FY2025 receipts, 324/2,484 (13.0%)
had recorded a reversal/remand by the cutoff, not their eventual rate.

## Matched carry-in and its limitation

Equal end/start stocks across releases do not prove equal membership.
The join on exact office, appeal tracking number, and receipt date
matches **469 of 470** prior pending appeals to FY2025 carry-in. All
matched appeals close in FY2025; 131 record a partial or full
reversal/remand. The one unmatched FY2025 opening record is a complete
reversal/remand, but that does not establish the identity or outcome
of the unmatched FY2024 pending record. Counting only verified matches,
**131 to 132** of the 470 prior pending appeals could have recorded a
reversal/remand in the follow-up classification. No fuzzy identifier
link is made. The matching uses only the public appeal reporting fields
and does not link these appeals to initial decisions.

## Formal result and limits

Lean 4 proves the ledger identity for new-case closures when carry-in
closures are removed and proves the sharp possible count of reversals
when outcomes for missing or unresolved records are unconstrained.
These are mathematical results conditional on the measurements, not
verification of the official data, identity linkage, or outcomes.

A [remand](https://www.justice.gov/oip/oip-guidance/oip-guidance-adjudicating-administrative-appeals-under-foia)
can require a new search or further processing. The raw class combines
remands and reversals and does not show implementation, delivery,
requester welfare, rightful resolution, or legal timeliness. Use this
as a benchmark for review timing and outcomes, not an estimate of
enforcement or regime performance. No simulation defaults change.

Download the CSV and XML from each annual page as `24.csv`,
`24.xml`, `25.csv`, and `25.xml`. The CLI checks all four source hashes.

```sh
python3 -m empirical.foia_appeal_bridge.replay /path/to/sources
python3 -m unittest discover -s empirical/tests -p test_foia_appeal_bridge.py
```

[Retained aggregate replay](../empirical/foia_appeal_bridge/report.json).

The [fixed-horizon appeal benchmark](FOIA_APPEAL_FIXED_HORIZON.md) holds
each eligible cohort fixed across four equal calendar-day follow-up
windows and separates closure from reversal or remand.
