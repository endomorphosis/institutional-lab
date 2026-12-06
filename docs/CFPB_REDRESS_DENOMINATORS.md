# A high claim rate on sent redress can hide low delivery of the allocation

An institution can authorize compensation without getting it to the
intended recipients. The [appeals cohort bridge](EEOC_APPEALS_COHORT_BRIDGE.md)
distinguishes case resolutions from remedies. Here the Consumer Financial
Protection Bureau's Civil Penalty Fund separates dollars allocated, sent,
and claimed. This benchmarks the measurement of redress, not the rate of
punishment of offending firms. The fund can use pooled penalties;
its allocations are not the defendants' case-specific payments.

## Two observed conclusion cohorts

The complete official tables are [FY2024 financial report, Table 15](https://files.consumerfinance.gov/f/documents/cfpb_financial-report-fy-2024.pdf#page=32)
(five rows) and [FY2025 CPF/BAR report, Table 9](https://files.consumerfinance.gov/f/documents/cfpb_fy2025-cpf-bar-annual-report_2026-03.pdf#page=14)
(six rows). The fiscal year is when the distribution concluded in each
table, not when wrongdoing occurred or all these dollars were sent.
The first table labels counts checks mailed and percentages of distributed
funds cashed; the second labels counts payments made and percentages
claimed. Do not pool these counts as unique people, or treat displayed
percentages as a fraction of people paid.

Let `A` be displayed dollars allocated, `D` displayed dollars sent
(the table's amount distributed), and `C` dollars claimed implied by
the displayed whole-percent ratio. The PDFs do not specify a rounding
rule. At reported dollar precision, report a conditional envelope of
±0.5 percentage point around each displayed share, clipped to [0,100],
plus a wider ±1 point sensitivity. Multiply each case's bound by its
own `D`, then sum; do not average displayed rates equally across cases.
These are accounting sensitivity ranges, not sampling intervals.

| Cohort | Allocated | Sent (% allocated) | Claimed (% sent), half-point band | Claimed (% allocated), half-point band |
| --- | ---: | ---: | ---: | ---: |
| FY2024 closures | $184,063,323 | $169,512,609 (92.09%) | 74.15–75.15% | 68.29–69.21% |
| FY2025 closures | $80,288,827 | $35,805,076 (44.60%) | 61.10–62.10% | 27.25–27.69% |

FY2025's allocation exceeded reported sent dollars by **$44.48M**.
Reported sent dollars in turn exceeded implied claimed dollars by
**$13.57–13.93M** under the half-point band. Distinguish the two gaps;
neither measures uncompensated harm in the underlying population.

Two FY2025 cases reported **99% of sent dollars claimed**: Siringoringo
and Certified Forensic Loan Auditors. The same claimed dollars represent
only **11.02–11.13%** and **5.73–5.78%** of their allocations,
respectively. Under the wider ±1 point rule, both still rank below
each of the other four FY2025 cases by share of allocation, while
ranking above them by share of sent dollars. That gives **eight**
strict pairwise denominator reversals, not merely a rounding tie.

## Proof, evidence and limits

Lean 4 proves the two-gap decomposition and a cross-multiplied
strict order when case bounds are separated; kernel regressions check
two FY2025 comparison witnesses. It does not validate the PDF,
collection rates, or rounding convention. The executable replay
reconciles every table total, uses exact rational arithmetic and
records which comparisons survive the wider sensitivity.

These are different closed case cohorts, not a fixed panel or a
causal year-to-year program trend. Later direct payments, reissues
or redistributions can follow conclusions; the reports mention
examples. Do not treat a conclusion row as a lifetime ceiling, add
follow-up amounts to this snapshot, or infer why dollars were not sent
or claimed. The rows establish neither defendant-side deterrence nor
regime performance. Model integration would require stage-specific
observations rather than a single enforcement or collection rate. No
simulation parameters change.

## Reproduce

Download the two official PDFs named in [the source manifest](../empirical/cfpb_redress/sources.json).
The CLI verifies their hashes and extracts only the relevant table pages
using Poppler's `pdftotext`; it emits the [aggregate report](../validation/cfpb_redress/report.json).

```sh
python3 -m empirical.cfpb_redress.benchmark /directory/with/named/pdfs
python3 -m unittest discover -s empirical/tests -p test_cfpb_redress.py
```

For a separate enforcement and custody comparison, see the
[SEC sanctions ledger](SEC_ENFORCEMENT_LEDGER.md). It distinguishes
year-end receivable valuations from current collections and later
disbursements, without inferring which orders ultimately paid out.
