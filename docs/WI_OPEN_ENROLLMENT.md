# Wisconsin open enrollment: a move is not a flat-rate payment

This is a historical, descriptive calibration check for exit pressure. Under Wisconsin's
inter-district public school program a household can change its service provider without
necessarily changing its residence. The state can attach a fiscal transfer to that choice.
This is a useful case for the strongest exit-discipline mechanism, not a comparison of
democratic and monarchical regimes.

## Observed sources and units

The [DPI 2022–23 annual report](https://dpi.wi.gov/sites/default/files/imce/open-enrollment/pdf/2022-23_oe-annual-report.pdf)
defines applications as applications, not unique pupils. Table 2 reports 41,242 applications
and 73,280 transfers, of which 51,449 were continuing from a prior year. New transfers are
9,695 regular and 12,136 alternative. Appendix A gives direction-specific district
headcounts; these are neither matched routes nor denominators for application success.
Table 1 reports an $8,224 regular amount, a $13,076 standard special-education amount and
$586,111,512 statewide transferred. The report also describes a separate actual-cost route.

The [DPI workbooks](https://dpi.wi.gov/sfs/finances/aids-register/aid-payment-adj-exp) are a
second agency reporting view, not an independent sample. The June reconciliation's DATA
sheet gives expected state-aid accounting entries for general Fund 10 and special-education
Fund 27. The June 14 Withholding sheet calls its own entries projected; its gross OE
columns equal the sum of the **original** F10 and F27 OE lines in the reconciliation for
all 421 district codes. That equality does not turn a projection into a receipt.
Neither the total cash lines in the workbook nor gross entries here are an independently
observed OE-only bank deposit. Alternative-program corrections tagged in the reconciliation
are already reflected in adjusted F10 expense; subtract that column and do not add the
correction a second time. Tuition waivers are separate and excluded.

Raw replay parses PDF pages 12–13 and 16–23, and the two pinned workbook versions.
District codes join the workbooks; cross-source link to the annual report uses unique
normalized district names, explicit aliases, and a one-to-one coverage check. It retains
24 rows with redactions, including one appendix row with numeric tokens marked with
asterisks in the text layer; those values are kept suppressed. Fully disclosed count
sign comparisons use 397 rows. Separately, 21 one-sided redactions identify only a
sign because their other side is at least 20; the remaining three signs are unknown.
No suppressed numerical count is filled in.

## Exact empirical replay

* Gross F10: **$584,666,815** per side. Gross F27: **$1,444,697** per side. Their sum
  matches the reported statewide transfer exactly, with zero signed statewide balance.
  Separate tuition-waiver gross is $1,649,745 and is not included.
* Eight district entries change under the alternative-application adjustment, with
  +$1,505.45 and −$1,505.45 on opposite sides. Distinguish the gross flow between
  districts from the zero statewide signed sum.
* Multiplying the statewide transfer headcount by the flat $8,224 rate gives
  $602,654,720, **$16,543,208 above** reported gross. This arithmetic does not
  explain the difference or identify equivalent billed units.
* Among the 397 districts with a fully disclosed net headcount, 386 have the same
  sign as booked net aid, ten have **opposite nonzero signs** (six net outward with
  positive booked aid, four net inward with negative booked aid), and one has
  a zero count balance with negative booked aid. One more opposite sign follows
  from the separate 21 one-sided suppressed-count cases.
* Mosinee reports 199 incoming and 207 outgoing; a flat rate maps that to
  −$65,792. Its F10 net is −$5,555 but F27 adds $13,744, yielding **+$8,189**
  in the booked OE lines. This is fund arithmetic, not an explanation of how each
  bill arose. Phillips shows the opposite pattern: 57 in, 56 out, yet −$47,366 booked.

## Model fixture and Lean boundary

The synthetic model holds headcount at one arrival and one departure and changes only
one outgoing funding weight. At the two printed standard amounts, equal rates balance;
an outgoing $13,076 against an incoming $8,224 yields −$4,852 with the same counts.
This is an illustrative conditional accounting counterexample, not an imputation for a
district. Lean 4 proves the bookkeeping identity for the signed adjustment, conservation
under matched liabilities and revenues, sign tests for the suppression rule, and the
conditional counterexample. It checks selected numerical equalities, not the source
join, published agency classifications, or causal identification.

For an institutional model, keep jurisdiction of residence, service uptake, and net
funding incidence separate; use the central clearing rule rather than a universal
dollars-per-exit coefficient. The district totals do not identify per-pupil weights,
full-time-equivalent exposure, district service cost, actual payment receipt, total
fiscal loss or quality response. No regime effect, welfare result or local incentive
elasticity is estimated. A stronger next test would join matched route-level billed
exposure and an independent district payment register, with the original reporting
cutoff and payment vintage retained.

## Replay

From the repository root, offline:

```sh
python3 -m empirical.wi_open_enrollment.replay --output /tmp/wi-open-enrollment.json
python3 -m unittest empirical.tests.test_wi_open_enrollment
```

For raw replay, download the three named public files in
[`sources.json`](../empirical/wi_open_enrollment/sources.json). Use `pdftotext`,
`openpyxl` and `xlrd` for the pinned XLSX/XLS formats. The default frozen projection
requires only the Python standard library. The source manifest records the byte hashes;
the fresh report and projection should match the tracked files exactly.

```sh
python3 -m empirical.wi_open_enrollment.replay --source-dir /path/to/originals \
  --write-projection /tmp/wi-projection.csv --output /tmp/wi-open-enrollment.json
WI_OPEN_ENROLLMENT_SOURCE_DIR=/path/to/originals \
  python3 -m unittest empirical.tests.test_wi_open_enrollment
```

[Follow-up: separate fund exposure](WI_FUND_EXPOSURE.md) checks which
district balances keep their sign if Fund 27 is weighted differently and
replays a separate three-jurisdiction incentive example. It does not infer a
private stake from the accounting.
