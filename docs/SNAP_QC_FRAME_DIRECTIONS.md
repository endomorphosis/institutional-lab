# Better payment accuracy does not imply better decisions on denied cases

A society model can improve payment accuracy for people receiving benefits
while worsening how it handles applications or continued eligibility.
Scoring only the first outcome can reward the model for hiding errors
outside the payment ledger. This benchmark checks that distinction
against published SNAP quality-control rates instead of combining the
rates into a single administrative-quality score.

## Two official audit frames

- **Payment error rate (PER)** uses active cases to assess the accuracy of
  eligibility and benefit allotments. The reported total includes both
  overpayments and underpayments. The FY2024/FY2025 reports specify
  active-case dollar tolerances of **$56/$57** respectively, and note
  that the printed components don't always sum to the printed total
  because of rounding. The audit preserves all three lines.
- **Case and procedural error rate (CAPER)** uses negative actions, such
  as denials, suspensions and terminations. These reviews check the
  action, reason, and notice or procedural requirements. A finding is
  not always proof that a household was denied benefits it should have
  received: the error can be in documentation or procedure.

Source: USDA's [payment error reports](https://fns-prod.azureedge.us/snap/qc/per),
[case and procedural error reports](https://www.fna.usda.gov/snap/qc/caper),
and [QC Handbook, chapter 13](https://snapqcs.fns.usda.gov/Welcome/Doc/FNS310Handbook.pdf#page=273).
The replay pins the four FY2024/FY2025 PDF tables. It matches the same
53 jurisdictions (50 states, DC, Guam and U.S. Virgin Islands) and
holds the published U.S. row aside, not as a 54th jurisdiction or
an unweighted average of the states.

## Matched year-to-year observations

| FY2024 → FY2025 | Overpayments | Underpayments | Reported PER | CAPER |
| --- | ---: | ---: | ---: | ---: |
| U.S. published | 9.26% → 9.28% | 1.67% → 1.33% | 10.93% → 10.62% | 43.81% → 38.34% |
| Ohio | 7.67% → 5.10% | 1.34% → 1.66% | 9.01% → 6.76% | 33.28% → 50.21% |
| Oregon | 12.66% → 13.88% | 1.40% → 0.26% | 14.06% → 14.14% | 28.86% → 25.26% |

PER and CAPER moved in **opposite directions in 25 of 53 jurisdictions**:
four had lower PER and higher CAPER (Maryland, Ohio, Pennsylvania, and
Wyoming); 21 had higher PER and lower CAPER. Both fell in 21, and both
rose in seven. Separately, six jurisdictions had higher underpayment
rates despite falling total PER. Ohio illustrates both distinctions:
PER fell 2.25 percentage points while CAPER rose 16.93 points and
underpayments rose 0.32 points.

Each published rate is printed to two decimal places. Under the
explicit sensitivity assumption that each underlying table cell is
within ±0.005 percentage point of its displayed value, a displayed
year-to-year change must exceed one basis point in absolute size for a
strict sign throughout the interval. All 53 PER/CAPER pairs preserve
their direction classifications under this rule. This is not a
confidence interval, a significance test, or a common-tolerance
reconstruction across years. The published changes can reflect
changes in case mix, rules, thresholds, or review, not just delivery.

## Proof, diagnostic, and evidence

**Formal result.** Lean 4 proves the exact sign criterion under the
stated display envelope and verifies an opposed-direction witness.
It does not prove that these are USDA's unrounded values or establish
that sampling variation is small.

**Model diagnostic.** Keep active overpayment, active underpayment,
and validity of negative actions separate. Do not use one as a proxy
for another or average them as if they had a common denominator.
To calibrate a unified delivery pipeline would require linked case
transitions, defensible exposure weights, and comparable audit rules.

**Empirical evidence.** These are published audit measurements, not
fraud rates, estimates of forgone benefits due to denials, or causal
measurements of state management. They say nothing directly about
which regime governs better. No society worlds or simulation settings
changed.

## Reproduce

Download the four PDFs as named in the
[source manifest](../empirical/snap_qc_frames/sources.json). The
benchmark checks each file before extracting its table with Poppler
and emitting the [matched report](../empirical/snap_qc_frames/report.json).

```sh
python3 -m empirical.snap_qc_frames.benchmark /path/to/source-directory
python3 -m unittest discover -s empirical/tests -p test_snap_qc_frames.py
```
