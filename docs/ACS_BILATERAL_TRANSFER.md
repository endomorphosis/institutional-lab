# Retrospective ACS destination forecast: 2023 to 2024

An origin-specific forecast based only on 2023 migration routes had
lower Brier loss than a pooled inbound-share forecast on the 2024
benchmark, **under every integer allocation of suppressed 2024 cells
that matches the published point margins**. This provides a baseline
for a simulation that claims to forecast destinations: matching
aggregate inflow alone is not enough.

| 2023-only forecast | 2024 pooled Brier lower | Upper |
| --- | ---: | ---: |
| Origin-specific persistence | 0.941934 | 0.942021 |
| Pooled inbound share, excluding same state | 0.964053 | 0.964053 |
| Uniform over 50 off-diagonal destinations | 0.980000 | 0.980000 |
| **Paired persistence minus pooled** | **−0.022119** | **−0.022032** |

The paired row is optimized directly across shared target completions,
not obtained by subtracting separately optimized loss bounds. The
[report][report] retains exact rational endpoints and the full
prediction pair's digest. An independent LP and separate exact
one-hot score calculation reproduced the paired endpoints.

## Source and fixed forecast rules

The [2023 Census workbook][workbook] differs in layout from the 2024
version: prior residences are columns in the wide table; the look-up
sheet lists origin first. Normalize the 50 states and DC, exclude
Puerto Rico and other outside categories on both endpoints, and
reconcile both sheets' 2,601 cells and all 102 corresponding margins
and margins of error. The domestic diagonal is inapplicable; all
2,550 off-diagonals are reported, including 223 numeric zeros. Both
sides total 7,550,415 interstate movers. No 2023 cells are imputed.

- **Persistence** divides each 2023 route count by its own origin's
  total interstate departures.
- **Pooled** uses the same 2023 all-origin arrival totals for every
  origin, excluding that origin from its own candidate destinations
  and renormalizing the remaining weights.
- Each forecast row is quantized to 1,000,000 units using integer floors
  plus largest remainders, ties in ascending destination FIPS order.
  The construction receives only the 2023 data. The 2024 scoring
  target is separately pinned.

## Limits

**Empirical:** This is a retrospective one-year transfer against an
already released 2024 target, not a preregistered forecast, a causal
result, a population-wide preference estimate, or a claim of future
superiority. The intervals cover suppressed allocation conditional on
fixed 2024 point estimates, not survey sampling, nonsampling error,
or training uncertainty. Ages, return histories and migration
opportunity are not inferred. The criterion is pooled over movers,
not a demographic fairness or welfare score. A [separate
origin-balanced audit](ACS_BILATERAL_ORIGIN_BALANCE.md) holds the forecasts fixed
and uses different geographic weights.

**Formal:** Lean checks the constant loss of a uniform one-hot
forecast and that a negative upper paired bound establishes a strict
ordering, conditional on that bound. The [paired Brier proof
bridge][score] and exact solver provide the score transform and
suppression optimization respectively. Lean does not prove data
accuracy or Python optimizer correctness.

**Simulation:** No model rules or regime rankings changed. Comparing
a simulation to these baselines still requires an observation frame
aligned to the Census endpoints. An advantage over pooled destination
shares does not establish any governance advantage.

```sh
python -m validation.acs_bilateral_transfer.assay
# Optional pinned source replay with openpyxl installed:
python -m validation.acs_bilateral_transfer.assay --workbook-2023 /path/to/2023.xlsx
```

[workbook]: https://www2.census.gov/programs-surveys/demo/tables/geographic-mobility/2023/state-to-state-migration/State_to_State_Migration_Table_2023_T13.xlsx
[score]: ACS_BILATERAL_BRIER.md
[report]: ../validation/acs_bilateral_transfer/report.json
