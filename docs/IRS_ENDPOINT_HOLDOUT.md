# IRS endpoint holdout without future route support

The [joint route holdout](IRS_ROUTE_JOINT_HOLDOUT.md) freezes income and count
forecasts but scores only flows published in both years. Do its net-state
errors change materially when we score on **all published domestic endpoint
totals**, with no advance knowledge of which bilateral cells will appear?

## Protocol

Use the SHA-256-pinned [IRS SOI 2022–23](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023)
and [2023–24](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
state migration files. For each of the 50 states and DC, forecast next year's
gross inflow and outflow by either:

1. **Published-margin persistence:** carry forward the training year's
   domestic 97 (“Total Migration-US”) inbound and outbound totals.
2. **Named-route persistence:** carry forward the exact observed training
   totals along all 2,544 published bilateral routes, then sum at the
   endpoints. The forecast ledger has only named contributions. It does not
   assert that unlisted flows were zero.

Both forecasts depend on training data only and are scored against the same
2023–24 **published full domestic totals**, not an imputed bilateral table.
The named forecast persists AGI totals exactly; unlike the preceding route
assay, it does not round the implied AGI per return. One comparative
diagnostic instead scores the 2,543 common named routes against those same
matched routes in the holdout. It needs knowledge of holdout publication
support and is not a deployment score.

| Forecast, target | Net filing-return MAE | Net AGI MAE | Net signs, returns / AGI |
|---|---:|---:|---:|
| Training full, holdout full | 3,204.5 | $412.796m | 47/51 / 47/51 |
| Training named, holdout full | 3,204.5 | $412.795m | 47/51 / 47/51 |
| Common named only, diagnostic | 3,204.2 | $412.804m | 47/51 / 47/51 |

These errors are equal-weight means over the 51 endpoints. A matched sign
requires exact agreement, including zero. The full benchmark reproduces the
roughly $413m state net AGI error without conditioning the score on realized
route support. For this transition, endpoint coverage is not what explains
that error.

## How much did the evaluation frame matter?

For each endpoint and direction, full-margin holdout-minus-training error is
**common-route change + named support turnover + unallocated change**.
Support turnover compares the holdout-only published subtotal with the
training-only published subtotal. The unallocated term is the change in
published margin minus named subtotal; in AGI dollars it can be signed and
includes source accounting and reporting effects. Do not attribute it to
individual routes or use a zero fill. There are four holdout-only named routes
(53 returns) and one training-only route (10).

After taking signed nets, the sum of absolute errors on full margins differs
from the matched-only sum by $416,000 less for AGI and 16 more for returns.
The sum of absolute endpoint bridge terms bounds those differences by
$5.424m and 84 returns respectively. The published count margins equal the
named-route sums in both waves; small signed AGI residuals remain. Washington
still shows +8,282 net returns and −$184.688m net AGI in the holdout full
margins. These are tax filing measures, not counts of all residents, wealth,
or tax receipts.

`lean/EndpointCoverageBridge.lean` proves the two-sided finite-ledger L1
bound **given** the additive bridge. Python verifies the source hashes and
bridge identities and reports the empirical scores. Neither establishes
future coverage stability, causal effects, or evidence for a regime ranking.
This is one transition and no simulator parameters change.

```sh
python3 -m empirical.irs_endpoint_holdout.assay /path/to/four/pinned/csvs
```

For a separate descriptive check of measuring the same mover groups in
filing-year 1 versus filing-year 2, see the
[gross migration companion comparison](IRS_FILING_YEAR_AGI.md).
