# An appeal disposition mix is not a remedy rate

The Merit Systems Protection Board's annual reports tabulate **appeals
decided by regional and field offices**, not filings, people, petitions
for review or all Board decisions. Table 2 in
[FY2024](https://www.mspb.gov/About/annual_reports/MSPB_FY_2024_Annual_Report.pdf#page=6)
and [FY2025](https://www.mspb.gov/about/annual_reports/MSPB_FY_2025_Annual_Report.pdf#page=7)
reports the same 17 case-type labels (treating the expanded RIF name as
the same label). "Other" is a reporting bucket, not one kind of case.
Neither settlement terms nor the direction of adjudication are in this table.

| Disposition | FY2024, count / 4,182 | FY2025, count / 9,048 | Change in share (pp) |
| --- | ---: | ---: | ---: |
| Dismissed | 2,951 | 7,632 | +13.79 |
| Settled | 738 | 702 | −9.89 |
| Adjudicated | 493 | 714 | −3.90 |

The adjudicated **count rose** while its **share fell**. Use counts
rather than the printed rounded rates. For instance 702/9,048 is about
7.7586%, while the FY2025 total row displays 7.7%. All count rows and
columns reconcile.

## Separate changes in mix and changes within reported types

For each disposition, compute four shares by crossing FY2024 or FY2025
case-type composition with FY2024 or FY2025 within-type disposition
shares. Compare the two paths that replace the old weights and shares
in opposite order. The symmetric decomposition averages those paths.
The exact contribution of a type to case mix is its change in weight
times its mean share. Its within-type contribution is its change in
share times its mean weight. Within-type changes can still reflect
differences in the cases inside a label.

| Scope and disposition | Observed change (pp) | Mix (pp) | Within type (pp) |
| --- | ---: | ---: | ---: |
| All types, dismissed | +13.79 | +5.87 | +7.91 |
| Excluding probationary terminations, dismissed | +8.64 | −0.73 | +9.37 |
| Excluding Other, dismissed | +15.31 | +6.74 | +8.56 |
| Excluding both, dismissed | +9.15 | −1.34 | +10.49 |
| All types, settled | −9.89 | −2.47 | −7.42 |
| All types, adjudicated | −3.90 | −3.40 | −0.49 |

Display percentages are rounded separately. Excluding a type
renormalizes each year's weights and changes the estimand; this is not
subtraction of that type's contribution from the all-types result.
Probationary termination went from 622 to 3,535 decided appeals,
and 3,498 of the later group were dismissed. The dismissal share
still rose when those cases were left out. In fact, the remaining
case mix moved toward **lower** dismissal, by 0.73 points in the
symmetric accounting, while the within-type increase was 9.37.
For all types, holding FY2024 within-type shares fixed and substituting
FY2025 composition gives a 76.60% dismissal share, between the observed
70.56% and 84.35%. These are accounting standardizations, not predictions.

## Verification and limits

The [fixture](../empirical/mspb_appeal_case_mix/cases.json) pins both
official PDFs and the [report](../empirical/mspb_appeal_case_mix/report.json)
retains exact shares, four corners and per-type contributions for all
four scopes and all three dispositions. Independent replay extracts
the source counts and derives the same identity by a separate formula.
Lean checks the accounting identities and the fact that a higher
count can have a lower share in the exact example. It does not verify
the source or provide a causal decomposition.

For a governance model, use this to avoid reading aggregate appeal
dispositions as changes in institutional responsiveness. Denial,
withdrawal, merits, payouts, reinstatement and actually delivered
relief are not recoverable from the three categories. Decided cohorts
may vary in eligibility, age, selection and timing. No default
parameter, world, prospective run or regime ranking changes.

```sh
python -m empirical.mspb_appeal_case_mix.replay
python -m empirical.mspb_appeal_case_mix.independent
python -m unittest empirical.tests.test_mspb_appeal_case_mix -v
bash lean/check.sh
```

Supply the exact annual report PDFs via `--fy24` and `--fy25` for raw replay.
