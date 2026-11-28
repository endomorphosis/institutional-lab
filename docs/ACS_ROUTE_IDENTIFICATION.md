# Migration margins do not identify destination choice

The 2025 ACS state/DC margins fix Oregon's interstate net at **+5,522**.
They do not even fix the sign of Oregon's net exchange with Washington.
Holding all 51 inbound and 51 outbound point estimates unchanged and
excluding same-state moves, we construct four nonnegative integer tables:

| Oregon → Washington | Washington → Oregon | Net toward Washington |
| ---: | ---: | ---: |
| 0 | 0 | 0 |
| 0 | 110,629 | −110,629 |
| 105,107 | 0 | +105,107 |
| 105,107 | 110,629 | −5,522 |

Every table has a zero diagonal and **7,025,589** movers in the interstate endpoint accounting. Each route's upper bound is the smaller of its
origin's outbound and destination's inbound margin. Nonnegativity and
these caps bound the signed bilateral net. The four explicit witnesses
attain both directed minima and maxima and both signed net extrema;
these extrema cannot be tightened using just the stated constraints.

## Reproducibility and scope

- **Empirical inputs:** The [paired B07001/B07401 benchmark][paired]
  provides estimates for current respondents aged one or older in the
  50 states and DC. The witness packet verifies and records the exact input hash.
  The separate [Census bilateral workbook index][bilateral] is the
  appropriate source for route observations; its latest workbook at
  this audit was 2024 and includes Puerto Rico. The [2024 bilateral
  benchmark](ACS_BILATERAL_2024.md) reconciles the state/DC scope and
  keeps published routes distinct from suppressed ones.
- **Constructive result:** Reserve both directed cells, subtract their
  mass from their respective margins, and fill the residual bipartite
  transport network by integer augmenting paths. The released sparse
  certificates are checked for positive, distinct stored cells, zero diagonal,
  exact margins and fixed route values. A separate linear-programming
  reconstruction found all four corners and checked the resulting
  rounded integer tables against the original margins.
- **Formal result:** Lean proves the individual capacity bound and
  the signed interval, and proves its endpoints are attained conditional
  on feasible opposing corner witnesses. Lean does not verify the
  Python implementation, Census coverage or survey estimates.
- **Simulation implication:** Matching marginal arrival and departure
  counts cannot validate a modeled destination-choice mechanism. This
  assay does not fit routes, modify simulation behavior, or favor any
  regime. The extreme tables are feasibility witnesses, not plausible
  forecasts, observed routes, confidence limits, or evidence of political
  exit. The assay claims extrema, not every joint interior point.

```sh
python -m validation.acs_route_identification.assay
python -m unittest empirical.tests.test_acs_route_identification
```

[paired]: ACS_ORIGIN_DESTINATION_ENDPOINTS.md
[bilateral]: https://www.census.gov/data/tables/time-series/demo/geographic-mobility/state-to-state-migration.html
