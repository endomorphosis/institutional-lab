# Local moves and county-crossing moves have different reasons

This empirical check uses [2022 CPS ASEC Table 13](https://www.census.gov/data/tables/2022/demo/geographic-mobility/cps-2022.html)
and [2023 CPS ASEC Table 13](https://www.census.gov/data/tables/2023/demo/geographic-mobility/cps-2023.html).
Rather than treating all residential movement as one calibration target,
it contrasts within-county and domestic between-county moves. The two
rows partition the domestic movers used here; the published intercounty
**or abroad** subtotal is deliberately excluded. Only about 44% and 43%
of these domestic movers, respectively, crossed county lines.

| Reported main reason | 2022 within | 2022 cross | 2022 pooled | 2023 within | 2023 cross | 2023 pooled |
|---|---:|---:|---:|---:|---:|---:|
| Employment | 8.61% | 24.39% | 15.52% | 10.22% | 33.82% | 20.38% |
| Housing | 52.35% | 30.78% | 42.90% | 54.60% | 27.78% | 43.05% |
| New job or transfer (part of employment) | 2.34% | 16.97% | 8.75% | 3.60% | 23.01% | 11.96% |

Using the pooled composition to validate a between-county mover model
would understate its employment share by **8.87 percentage points in
2022 and 13.44 points in 2023**. Pooling is not the only problem: in
2023 **any** single employment target for both scopes must miss at
least one scope by more than **11.79 points** if the only uncertainty
considered is rounding of the published estimates. The corresponding
point-count bound is half the gap and is attained at its midpoint.
The [Lean result](../lean/OpenEndpoints.lean) checks the interval
separation argument on a common integer scale, not the source data or
statistical significance.

## Interpretation and reproducibility

- These are survey-weighted estimates of **people who moved**, not
  households, trips, applications, or migration hazards. Residence is
  measured against one year before interview. People under one year old
  are outside the universe. The survey only covers people currently
  resident in the U.S. under its noninstitutional and civilian sample
  rules; it does not capture emigration or moves that reverted by the
  reference endpoint. The Census Bureau flags COVID-related survey
  operations and nonresponse as possible influences on 2022 estimates.
- The categories are reported main reasons for completed moves. The
  table does not identify how many movers rejected their government,
  whether governance affected a reported reason, or how many wanted
  to move but could not. County crossings are observable geography,
  not equivalent to switching model jurisdictions or regimes.
- The [input](../empirical/cps_move_reasons/table13.csv) preserves
  selected published integers in thousands. Denominators are each
  row's published total; categories are not renormalized to make
  estimates sum to 100%. Selected categories are not suppressed.
  Bounds allow ±0.5 thousand per contributing published cell
  independently, a conservative rounding enclosure. They are not
  confidence intervals and do not cover survey sampling, reason
  reporting or imputation error. The two years are descriptive checks,
  not a significance test or causal time trend.
- The [report](../empirical/cps_move_reasons/report.json) retains
  exact fractions for four collapsed and three specific reasons.
  Compare like-for-like scopes when using these as observation-layer
  checks; do not feed the percentages directly into an exit-preference
  or migration-cost parameter. The production simulator is unchanged.

Replay: `python -m empirical.cps_move_reasons.report`. Download the
two workbooks listed in [sources.json](../empirical/cps_move_reasons/sources.json)
and run `python -m empirical.cps_move_reasons.verify_workbooks 2022.xlsx 2023.xlsx`
to verify source hashes, labels and all 32 transcribed counts.
