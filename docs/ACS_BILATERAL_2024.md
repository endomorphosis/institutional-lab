# 2024 ACS bilateral interstate endpoint benchmark

The published 2024 ACS estimates are **32,341 Oregon-to-Washington movers
(90% MOE ±4,186)** and **20,388 Washington-to-Oregon (±3,359)**. These
are estimates for residence one year before interview versus current
residence, among current respondents aged one or older. The point net
toward Washington is +11,953; the two primitive margins of error do not
provide a confidence interval for that difference.

The [Census workbook][source] includes Puerto Rico and prior locations
abroad. This benchmark retains only routes with both endpoints in the
50 states and DC, consistent with the workbook supplements' interstate
totals for those geographies. All 51 arrival and 51 departure estimates
and their corresponding primitive 90% MOEs exactly match the lab's
[2024 paired B07001/B07401 source][paired]. This is a same-year
reconciliation, not independent surveys or a link to 2025 flows.

## Provenance and masks

The normalized [route grid][grid] uses two-character FIPS codes, origin
first (prior residence), destination second (current residence).
The workbook's primary table is current-first; the look-up input
lists prior first. A replay compares both orientations across all
2,601 domestic cells and trims surrounding label whitespace, including
the DC label. The source, normalized grid, and paired input are pinned
by SHA-256. The report retains the counts and separate margins.

| Cell type | Cells | Usable as observed route estimate? |
| --- | ---: | --- |
| Published positive | 2,055 | Yes, with primitive MOE |
| Published numeric zero | 240 | Yes, with primitive MOE; not a structural impossibility |
| Suppressed `N` | 255 | No; not a zero |
| Same-state diagonal `X` | 51 | Outside interstate route universe |

The displayed estimates sum to **7,129,487** of **7,157,607** interstate
movers in the endpoint accounting. The difference, **28,120**, is the
aggregate point-estimate residual under fixed margins. A nonnegative
integer completion of the *suppression support* exists when all
displayed numbers, including zeros, are fixed. Both directions'
state-level residuals are retained. The completion tests consistency;
it does not unmask suppressed Census cells, and no allocated cell
values are released.

## What this supports

**Empirical:** The published bilateral cells can benchmark destination
choice once the model's age, calendar, geography and coverage rules
match. A score that masks suppressed routes must acknowledge selective
coverage, not silently renormalize them to zero. The estimates are
survey-weighted endpoints, not event histories, migration capacity, or
political exit. No covariance or uncertainty model for missing routes
is inferred from these data. The [paired destination score assay](ACS_BILATERAL_BRIER.md)
bounds a forecast comparison over all fixed-margin completions.

**Formal:** Lean proves that a completion agreeing with published
counts fixes published zeros and puts the aggregate residual on
suppressed cells; the proof excludes the structural diagonal by
construction. It does not verify survey coverage, the parser, or the
existence of an integer completion for the empirical data.

**Simulation:** No simulation rule or parameter changed. The 2024
routes do not identify 2025 routes, and neither year's ACS evaluates
governance regimes or Yarvin's thesis directly.

```sh
python -m validation.acs_bilateral_2024.assay
# Download the pinned workbook and use openpyxl for the optional replay:
python -m validation.acs_bilateral_2024.assay --workbook /path/to/workbook.xlsx
```

[source]: https://www2.census.gov/programs-surveys/demo/tables/geographic-mobility/2024/state-to-state-migration/State_to_State_Migration_Table_2024_T13.xlsx
[paired]: ACS_ORIGIN_DESTINATION_ENDPOINTS.md
[grid]: ../validation/acs_bilateral_2024/routes.csv
