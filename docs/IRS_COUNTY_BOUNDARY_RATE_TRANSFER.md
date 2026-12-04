# The best migration-income rate can depend on the boundary

The [county AGI benchmark](IRS_COUNTY_AGI_BALANCE.md) found that more
local rates fit the gross county-direction amounts better but predict the
**full panel's net** less accurately. Does that ranking transfer to the
boundaries of the individual jurisdictions or their combinations?

## Retrospective test with later mover counts supplied

Use the pinned aggregate extract from IRS SOI's [2022–23](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023)
and [2023–24](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
county releases. The panel is Multnomah and Washington counties in Oregon
and Clark County in Washington. The [two boundary rules](IRS_COUNTY_BOUNDARY_LATTICE.md)
are unchanged: fixed exterior includes only routes between the selected
counties and places outside all three, whereas own boundary adds routes
between selected and excluded members of the three-county panel.

For the fixed-exterior flows, compare a prior-wave pooled rate for each
direction with a prior-wave rate for each county and direction. Use each
rate with the known later matched-return count. In the own-boundary score,
add each relevant named directed route's prior rate times observed later
count to **both** models. Keep signed net errors, absolute net errors,
and the sum of absolute errors in the two gross totals separate. All
scoring uses exact rational arithmetic on the published aggregates.

## Empirical accounting results

The county-direction rule wins on absolute net error for five of seven
fixed-exterior subsets and four of seven own boundaries. The only change
of winner is **Multnomah**. Its absolute errors in millions of dollars:

| Scope | Direction only | County and direction |
| --- | ---: | ---: |
| Fixed exterior | 86.242 | 33.987 |
| Own boundary | 12.599 | 132.828 |

The common routed component underpredicts Multnomah's cross-subset net
by $98.841 million. This shrinks one model's error and enlarges the
other's, even though neither changes its exterior prediction. The
county-direction rule still has the smaller gross total error for
Multnomah under both scopes.

The observed 2023–24 AGI net signs are the same across the two scopes for
every subset. But each method makes a strict wrong-sign prediction at a
different boundary: for Clark's fixed exterior, direction only predicts
−$130.817 million versus +$17.224 million observed. For Washington County
plus Clark's own boundary, county and direction predicts +$89.211 million
versus −$120.965 million observed. The full three-county results match
the original benchmark, since no named route crosses the full panel from
within it. The [replay receipt](../empirical/irs_county_mobility/boundary_rate_transfer.json)
retains both predicted and observed gross amounts and exact errors.

## Formal result and boundaries

[Lean 4](../lean/BoundaryRateTransfer.lean) proves that both signed net
errors shift by the same routed-component error. Given two ordered
exterior residuals, the exact crossover in absolute-error ranking occurs
when that shift puts their midpoint at zero. This is an arithmetic
result on supplied integers (rational values can be expressed on a
common positive integer scale). It does not verify IRS records or the
statistical generalizability of a rate.

This is a single retrospective transition and the subsets overlap; the
seven scores are not independent tests. Later route counts are supplied,
not forecast. Observations are annual matched filing units and their
year-two reported AGI, not movers counted as persons, local tax receipts,
or resources caused by a regime. No tuning, new society simulation, or
regime ranking follows. A future calibration should freeze both the
boundary and the objective (gross versus net), and test joint count and
AGI forecasts on other transitions.

```sh
python3 -m empirical.irs_county_mobility.boundary_rate_transfer
python3 -m unittest discover -s empirical/tests -p test_irs_county_boundary_rate_transfer.py -v
```
