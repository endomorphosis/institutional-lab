# One case category can reverse the trend in aged civil cases

The [district burden benchmark](CIVIL_DOCKET_BURDEN.md) separates a count
of old cases from their share of the pending docket. This follow-up isolates
a different problem: even exact counts can give opposite impressions of the
trend when a large case category dominates the aggregate.

## Source and comparison

The Administrative Office of the U.S. Courts' [Table C-12](https://www.uscourts.gov/sites/default/files/document/jb_c12_0930.2025.pdf)
counts civil cases pending at least three years on September 30, 2024 and
September 30, 2025. The local projection transcribes selected rows of the
first two numerical columns, not the later jurisdiction columns. Page 1
contains the total, broad categories and six product liability subcategories;
the main civil rights figures and prisoner petitions subtotal are on page 2;
the prisoner civil rights row continues on page 3. The report records the
SHA-256 of the local projection, not of the PDF.

These are the two September C-12 stocks, not the separate June snapshots,
not all pending cases, and not the same filing cohort. The source includes
cases transferred under multidistrict litigation (MDL) orders and notes
that 128 land-condemnation cases were omitted. Neither these aggregates
nor the category called “Other” identify a specific mass-tort docket, the
number of individual claimants, or the disposition of particular cases.

## Reproducible empirical result

| September pending at least three years | 2024 | 2025 | Change |
| --- | ---: | ---: | ---: |
| All reported cases | 210,747 | 122,605 | −88,142 |
| Personal injury / product liability | 179,736 | 91,186 | −88,550 |
| Excluding that entire category | 31,011 | 31,419 | +408 |
| Product liability's “Other” subcategory | 103,123 | 12,571 | −90,552 |
| Excluding only that subcategory | 107,624 | 110,034 | +2,410 |

The headline decline decomposes into −90,552 in that one subcategory, +2,002
in the other five product liability subcategories, and +408 in all other
reported cases. Among the six product liability subcategories, only excluding
“Other” by itself flips the sign; the other five exclusions leave a decline.
The main civil rights subtotal rose by 14, including a rise of 14 in housing
and accommodations and a fall of 22 in employment. The separately classified
civil rights row under prisoner petitions rose by 79; it is not a component
of the main civil rights subtotal.

## Calibration boundary

For any regime, a decline in aggregate old cases is not a sufficient check on
general access to redress. Report the total, case-category contributions and
leave-category-out sensitivity alongside it. Keep the rates and time to relief
as separate outcomes that require denominators and outcomes not available in
this table. The exclusion is a descriptive accounting check, not a claim
about what would have happened without product liability cases or an MDL.
The snapshots do not distinguish aging into the stock, reopening,
reclassification, transfer or termination and do not measure delivered relief,
court productivity, or a causal regime effect. No simulator default or
scientific world run changes here.

Lean 4 proves that the remainder's change is the total change minus the
excluded change, gives the condition for the remainder to rise, and checks
the nested partition on exact integers. Arithmetic regressions use the
printed figures, but do not prove the source, transcription or case labels
correct or determine any real-world mechanism.

Replay with `python3 -m empirical.civil_docket.case_mix`.
