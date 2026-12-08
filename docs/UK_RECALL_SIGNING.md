# UK recall: the trigger, valid signatures, and a vacancy are different events

This audit uses two completed 2023 House of Commons recall petitions. It
asks whether the accepted signatures from either delivery channel alone
could have cleared the legal threshold, holding the submitted signatures
fixed. This is a measurement check for a model in which replacement is
actually enforceable. It is not a prediction of who would sign without a
postal or nonpostal option.

## Source and denominator checks

Use the petition officers' formal notices for final eligible and valid
counts: [Rutherglen and Hamilton West](https://commonsbusiness.parliament.uk/Document/81730/Pdf?subType=Standard)
and [Wellingborough](https://commonsbusiness.parliament.uk/Document/83956/Pdf?subType=LargePrint).
Use the [Electoral Commission's report](https://www.electoralcommission.org.uk/cy/node/28299)
for postal stages, registration error, and the separate terminated petition.
The [Recall of MPs Act 2015, section 14(3)](https://www.legislation.gov.uk/ukpga/2015/25/crossheading/outcome-of-recall-petition/data.htm)
requires *at least* 10% of the eligible registered electors. For final
eligible count `N`, the smallest whole number of valid signers is
`(N + 9) // 10`, not rounding to the nearest integer or comparing rounded
percentages.

| Completed petition | Eligible (formal) | Valid | Final sheets rejected | Exact threshold | Margin |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rutherglen and Hamilton West | 81,123 | 11,896 | 37 | 8,113 | +3,783 |
| Wellingborough | 79,402 | 10,505 | 82 | 7,941 | +2,564 |

The Commission correctly reports both successes, but its signing text
prints **7,940** as the Wellingborough threshold. At that count
`10 × 7,940 = 79,400 < 79,402`; the true minimum is one higher. The
headline percentage 13.2% is rounded and cannot select a boundary rule.
The report's background gives 81,124 as able to sign in Rutherglen and
Hamilton West, one above the formal count and signing section; either
value gives 8,113. These are retained source discrepancies, not corrected
historical declarations.

## Both observed channels were needed, if nothing else changed

| Petition | Postal packs returned | Postal signing sheets included in count | Valid postal | Valid nonpostal remainder |
| --- | ---: | ---: | ---: | ---: |
| Rutherglen and Hamilton West | 6,869 | 6,807 | 6,770–6,807 | 5,089–5,126 |
| Wellingborough | 5,552 | 5,270 | 5,208 | 5,297 |

For Rutherglen and Hamilton West, 62 packs were excluded before the count.
The 37 final rejected sheets have no postal allocation in these sources.
With the two published count stages aligned, either all 37 were counted
postal sheets, none were, or any intermediate allocation fits. The
nonpostal remainder uses `total valid − valid postal`; it should not be
relabeled as direct in-person signing because it can include proxy routes.
For Wellingborough, the Commission says 62 of the 5,270 included postal
sheets were subsequently rejected, leaving 5,208 valid postal. Of 5,552
returned packs, 282 did not enter the count; their detailed causes are not
imputed. The reported postal 49.8% uses counted sheets: 5,270 of 10,587,
not the share of final valid signatures. The equivalent Rutherglen and
Hamilton West calculation is 6,807 of 11,933, about 57%.

Even using each channel's most favorable admissible count, it falls
short alone. The Rutherglen and Hamilton West total needed at least 2,987
postal signatures beyond the highest possible nonpostal tally, and at
least 1,306 nonpostal beyond the highest possible postal tally. The
Wellingborough totals needed at least 2,644 postal beyond the observed
nonpostal tally and 2,733 nonpostal beyond the observed postal tally.
The separate extrema in Rutherglen and Hamilton West need not occur
together. This deletion cannot tell what people would have done if a
signing channel had never existed. It does not estimate channel effects.

## Registration and early termination

The Commission reported 121 erroneous register entries in Rutherglen
and Hamilton West. Under a deletion-only sensitivity, removing those
entries moves the eligible count to 81,002 and the threshold to 8,101.
Without knowing how many of those entries had valid signatures, dropping
between zero and 121 puts the adjusted margin at **+3,674 to +3,795**.
The arithmetic stress case does not change the result. It does not infer
a participation count for those electors, legally revise the declaration,
or allow for other register changes.

The Commission reports that the **Blackpool South** petition opened on
12 March 2024 and ended on 25 March after resignation. A vacancy and a
later by-election are not evidence of a successful (or failed) signature
threshold. [Section 13](https://www.legislation.gov.uk/ukpga/2015/25/section/13)
provides for early termination after a vacancy and section 14 excludes
an already terminated petition from the normal determination. In the
audit this is a distinct exit route with no imputed final eligible count,
valid count, or threshold outcome. Nor do the Commission's early signing
figures establish a verified day of crossing: returned packs and sheets
signed before validation are not final valid signatures. No shorter
petition is simulated.

**Evidence boundary:** published counts and administrative stages are
observed. The allocations, register sensitivity, and fixed-tally channel
deletions are exact conditional calculations. Lean verifies the threshold,
the integer allocations and the two-channel arithmetic, not the source
readings, statute interpretation, causal participation, removal hazard,
replacement timing, or any governance-regime claim. The audit changes no
model defaults and starts no simulation worlds.

The [replacement benchmark](UK_RECALL_REPLACEMENT.md) separately follows the
threshold outcomes to immediate selection and checks two party baselines.

## Reproduce

See the [source manifest](../empirical/uk_recall_signing/sources.json).
The raw replay requires the exact pinned files and rejects changed bytes.
The retained rows can also be replayed without the files by omitting
`--source-dir`; that checks arithmetic only, not current source content.
```sh
python3 -m empirical.uk_recall_signing.benchmark --source-dir /path/to/official/files > /tmp/uk-recall-signing.json
cmp /tmp/uk-recall-signing.json empirical/uk_recall_signing/report.json
python3 -m unittest discover -s empirical/tests -p test_uk_recall_signing.py
```
