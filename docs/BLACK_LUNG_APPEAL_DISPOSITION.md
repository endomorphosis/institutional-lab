# Stable approval shares can conceal two-way changes

[GAO-26-107612, Figure 8](https://files.gao.gov/reports/GAO-26-107612/index.html#TOC_FIGURE_7)
reports the proposed and final dispositions of closed federal black
lung miner claims filed from January 2013 through mid-August 2024.
At the first status, it displays 5,633 approved, 23,871 denied,
22,781 withdrawn and 9 other. The 52,294 total here is the sum of
these **displayed status counts**, not the 52,256 count at the
proposed-order-issuance stage in [Figure 9](BLACK_LUNG_APPEAL_CLOCK.md).
No claimant-level reconciliation is assumed.

| Initial disposition | Not appealed | Appealed | Final approved | Final denied | Final withdrawn | Final other |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Approved | 3,395 | 2,238 | 1,742 | 390 | 35 | 71 |
| Denied | 22,503 | 1,368 | 305 | 529 | 427 | **127** |

The four final columns apply **only to appealed claims**. The second row's
final labels sum to 1,388, twenty more than the displayed appeal
header of 1,368. The chart pairs the 127 with 8%, whereas 127/1,368
is 9.28%. We preserve the discrepancy instead of silently assigning
those twenty cases to a category.

Taking the two displayed binary transition counts as reported, on
the appealed denominator 390/2,238 (17.43%) moved from approved to denied, while
305/1,368 (22.30%) moved from denied to approved. Use all claims with
the relevant initial status instead and the ranking reverses:
390/5,633 (6.92%) versus 305/23,871 (1.28%). The reason is the
different appeal incidence: 39.73% of initial approvals versus
5.73% of initial denials. These are descriptions of completed paths,
not estimated effects of either appealing or allowing appeal.

## Gross movement, net movement and the carry-forward assumption

The two displayed opposite binary labels sum to **695**: 390 losses
and 305 gains of approval. Treat the sum as conditional on those
two counts, not a fully reconciled total. The resulting signed binary change is
−85. Counting only the net change hides movement in both directions.
The gross count is 19.27% of the 3,606 displayed appealed binary
claims, 2.36% of the 29,504 initial binary dispositions, or 1.33%
of all 52,294 displayed initial statuses. These are different
questions. We do not infer which denominator or additional categories
the report used for its prose description of approximately 2%
reversed.

If cases outside the displayed appealed branches retain their initial
status, there would be 5,442 final approvals, down 191 from 5,633.
That is the net binary change (−85) less 35 initially approved
claims later withdrawn and 71 with other final labels. The
carry-forward step is an accounting assumption, not a row-level
observation of all nonappealed cases. It also treats the displayed
binary counts as correct.

## Sensitivity to the inconsistent row

If exactly one denied-appeal terminal count changes, total 1,368 is
fixed and every printed share is rounded to the nearest whole percent,
only changing Other to **107** closes the row and fits all four
percentages. This is a hypothetical repair, not a source correction.
Without restricting the change to one cell, 1,638 integer tables fit
the same rounding rule and header. Denied-to-approved ranges from
295 to 307. Holding the initially approved row fixed, gross binary
changes range from 685 to 697 and the signed binary change from −95
to −83. The reversal of the rate ranking survives all those tables.
None of these bounds survives arbitrary errors in the header or
published percentage labels.

## Verification and limits

The [fixture](../empirical/black_lung_appeal_disposition/disposition.json)
pins the official HTML and graphic. Exact Python arithmetic preserves
four statuses and three denominators. A separate replay transcribes
the figure and reconstructs the totals independently. Lean checks
gross versus net arithmetic, the conditional approval bridge and
the exact rate-order reversal and its endpoint robustness by cross multiplication. Lean does
not verify the official data or identify a cause.

A real allocation or governance model should report direction,
eligible denominator and take-up before treating an unchanged
aggregate as evidence of stable outcomes. This figure does not
identify appeal initiation, relief delivery, benefit receipt,
claimant welfare, or any political regime effect. No simulation
engine, default, or prospective run changes.

```sh
python -m empirical.black_lung_appeal_disposition.replay
python -m empirical.black_lung_appeal_disposition.independent
python -m unittest empirical.tests.test_black_lung_appeal_disposition -v
bash lean/check.sh
```

Supply the exact HTML and Figure 8 PNG via `--html` and `--figure`
to verify the official bytes as well.
