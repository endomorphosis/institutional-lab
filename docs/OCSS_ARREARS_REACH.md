# Arrears cases reached and dollars distributed are different measurements

An enforceable obligation can produce a payment without settling a debt. A calibration record should distinguish the number of cases reached, money distributed, the outstanding stock, and full settlement. This benchmark compares the first three within one release's reporting frame rather than treating them as measures of the same event.

## Source and denominators

The [Office of Child Support Services FY 2024 preliminary report](https://acf.gov/sites/default/files/documents/ocse/fy_2024_preliminary_report.pdf#page=91) publishes five years of state and territory tables. This replay pins those exact PDF bytes and reconciles all 20 published totals across tables P-85 through P-88. There are 54 jurisdiction rows each year: the 50 states, DC, Guam, Puerto Rico, and the Virgin Islands. These are reported Title IV-D program aggregates, not all support orders or a linked household history.

The [annual reporting instructions](https://acf.gov/sites/default/files/documents/ocse/omb_0970_0177_form_and_instructions_expiration_2025.pdf#page=20) distinguish these reporting fields:

- **Case reach (P-88 / P-87, lines 29/28):** the number of cases recorded as paying toward arrears during the year divided by the count with arrears due during the year, including cases that closed with arrears. The numerator uses payment and distribution/retention rules that depend on who is owed the money. It is not the share fully paid or the share of families that received cash.
- **Annual dollar flow / year-end stock (P-86 / P-85, lines 27/26):** dollars distributed and disbursed as arrears during the year divided by unpaid arrears at fiscal-year end. The stock can include interest and penalties. It is not an opening-balance recovery rate. The dollar lines are reported only by the initiating state for intergovernmental cases; this qualifier does not establish that the case-count and dollar tables describe the same exact records.

The report flags Puerto Rico's FY 2022 case denominator as unreliable. The primary FY 2022 pair comparison omits it, while the as-published sensitivity and totals retain it. The source says FY 2023 and FY 2024 reliability information was unavailable at publication for the case tables. Neither reconciliation nor precision certifies the underlying state submissions.

## Observed results

| Fiscal year | Opposite strict pair orderings: case reach versus flow/stock | Pair universe |
|---|---:|---:|
| 2020 | 513 | 1,431 |
| 2021 | 457 | 1,431 |
| 2022 | 399 | 1,378 |
| 2023 | 390 | 1,431 |
| 2024 | 385 | 1,431 |

The FY 2022 as-published comparison, including Puerto Rico, gives 404 of 1,431. A strict reversal means one jurisdiction has greater case reach but lower flow relative to year-end stock than its paired jurisdiction. These are descriptions of indicator disagreement, not rankings of collection effectiveness.

Using published totals, case reach declined from **73.03% to 63.12%** from FY 2020 to FY 2024, while annual flow / year-end stock went from **9.39% to 6.45%**. North Dakota and Wyoming moved in opposite directions on the two indicators (reach up, flow/stock down), as did the Virgin Islands in the other direction. Oregon had higher reach but lower flow/stock than Washington in FY 2020; in FY 2024 Oregon was higher on both. Such comparisons do not control for differences in cases, amount due, timing, write-offs, or accounting.

## Formal result and calibration boundary

[Lean](../lean/ArrearsReach.lean) verifies a separate synthetic fixed-cohort result. Start three cases at $100 each and stipulate no new obligations, interest, or write-offs. Payments of `[100, 1, 0]` and `[50, 51, 0]` both reach two cases, distribute $101 and leave $199 outstanding. One pays in full in the first history; none does in the second. The proof also checks cash bounds and the closed ledger's accounting identity. These stylized assumptions are not imposed on the published OCSS tables.

The historical replay changes no simulator parameters. For real calibration, a fully paid rate or an inability-versus-refusal comparison needs linked case-level debt, eligibility, payment and disposition histories. In particular, neither zero payment nor small payment establishes unwillingness. No causal or regime inference follows.

## Reproduce

Install Poppler's `pdftotext` and use the unmodified [FY 2024 preliminary report PDF](https://acf.gov/sites/default/files/documents/ocse/fy_2024_preliminary_report.pdf). From the repository root:

```sh
python3 -m empirical.ocss_arrears.build_benchmark /path/to/fy_2024_preliminary_report.pdf \
  | diff -u empirical/ocss_arrears/benchmark.json -
python3 -m unittest discover -s empirical/tests -p test_ocss_arrears.py -v
```
