# The same paid invoices can tell two different timeliness stories

A model of institutional performance should distinguish getting more
obligations paid on time from getting more money paid on time. Large
invoices carry more weight under the money measure. Neither measure
alone counts distinct suppliers, or everyone still waiting to be
paid.

The [FY2025/26 annual report][current] for Sherwood Forest Hospitals
NHS Foundation Trust publishes both measures in its Better Payment
Practice Code disclosure. The denominator is trade invoices **paid
during the reporting year**. The Trust describes the target as 30 days
after the later of goods receipt and valid invoice receipt, unless
other terms were agreed. The outcome is the Trust's report of paying
within that target, not independently observed bank credit or a count
from a universal 30-day clock.

| Year and counterparty | Timely / paid invoices | Timely / paid value (£ thousands) | By count | By value |
| --- | ---: | ---: | ---: | ---: |
| 2024/25 non-NHS | 17,790 / 66,694 | 235,856 / 324,466 | 26.67% | 72.69% |
| 2025/26 non-NHS | 35,241 / 68,055 | 253,161 / 320,083 | 51.78% | 79.09% |
| 2024/25 NHS | 632 / 2,250 | 24,196 / 30,258 | 28.09% | 79.97% |
| 2025/26 NHS | 833 / 1,759 | 20,494 / 28,059 | 47.36% | 73.04% |

Among non-NHS invoices paid in FY2025/26, reported on-time value
exceeded the on-time count share by **27.31 percentage points**.
The average reported amount was about £7.18k for a timely invoice
and £2.04k for one reported outside its target. This describes the
bills paid, not a policy of deliberately prioritizing large bills. Among NHS invoices
paid, the year-on-year direction depends on the measure: **+19.27
points by count, −6.93 by value**. Non-NHS improved by 25.11 points
by count and 6.40 by value. These are changes between different
annual paid cohorts, not effects of a change in institutional rules.

## Source and computation checks

Use PDF page 26 (printed page 22) of the [FY2025/26 report][current]
for current values. Two prior-year non-NHS monetary amounts wrap
across rows in that PDF, and the NHS numeric rows do not align with
both labels. The [original FY2024/25 disclosure][prior], PDF/printed
page 29, supplies the intact amounts. We verify the split digit
fragments, reprinted counts and rounded percentages against the
original and visually verify the current labels and displaced values.
The 2023/24 column is not used. Annual report figures are disclosure
aggregates; this audit does not authenticate underlying ledger entries.
The separate year-end trade-payables stock is not a complementary
count of invoices received, valid, due and still unpaid in this cohort.

For positive paid totals, if (T,L) are the timely and late invoice
counts and (V_T,V_L) the corresponding reported amounts, the
difference between value and count shares has the sign of
(V_T L-V_L T). With both groups nonempty, this is a comparison
of average invoice amounts for timely vs late payment. Lean checks
the cross-product identity and its sign equivalence, and verifies
the two non-NHS level comparisons and opposite NHS year directions
on the printed inputs. It does not verify the source data. The
Python replay distinguishes count, amount, paid-in-year coverage,
and the target clock in the receipt calibration guard; even an exact
published descriptor match cannot authorize fitting.

Both PDFs and the four transcribed rows are hash-pinned in
[`source.json`](../validation/nhs_invoice_weights/source.json).
[`report.json`](../validation/nhs_invoice_weights/report.json) records
the fractions exactly **in the printed units**, not with unreported
pound-level precision. With the two source PDFs saved under the
specified filenames, replay:

```sh
python -m validation.nhs_invoice_weights.source_replay /path/to/pdfs
python -m validation.nhs_invoice_weights.assay | cmp validation/nhs_invoice_weights/report.json -
python -m unittest discover -s tests -p test_paid_invoice_weights.py -v
```

This single-trust example was selected to inspect a known distinction,
not to estimate how often it occurs. There is no model run, fitted
parameter, causal comparison, or verdict on a regime. To test
whether suppliers could act on their cash by a deadline, use the
full cohort of valid owed invoices, supplier identity if the unit
is suppliers, and usable receipt evidence through the actual cutoff,
including missing or unpaid obligations.

[current]: https://www.sfh-tr.nhs.uk/media/qmiharsp/sfh-ft-final-annual-report-and-accounts-2025-26-laid-in-parliament-13072026pdf-1.pdf#page=26
[prior]: https://www.sfh-tr.nhs.uk/media/gd4g2uu5/annual-report-and-accounts-2024-2025.pdf#page=29
