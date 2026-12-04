# Portland-area exit: return volume and reported income can disagree

The [county endpoint benchmark](../empirical/irs_county_mobility/README.md)
originally retained the count of matched filing units, not their income.
The [state income benchmark](IRS_STATE_INCOME_MIX.md) showed that a common
income per filer can give the wrong sign at state boundaries. Here we use the
three sites already selected for the county benchmark to ask whether the same
problem appears at the actual three-site panel boundary, and whether a prior
wave's directional income rates help when the later counts are known.

## Observation rule

Use IRS SOI's [2022–23](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023)
and [2023–24](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
county inflow/outflow pairs, pinned to the original four checksums. Match
the published N1 return count and year-2 reported AGI on each required
diagonal and directed edge and require both file views to agree. For each
county and each direction, subtract its two named internal mover cells
from published domestic mover total `97,000`. Exclude same-county endpoints
and foreign movements. The external bucket is an aggregate remainder of
published totals, not a zero-fill or reconstruction of suppressed routes.
An internal flow cancels in the panel's net in both measures; for the gross
boundary flows, remove it from each direction before summing.

As described in the [IRS user guide, §§E.3–4](https://www.irs.gov/pub/irs-soi/2324inpublicmigdoc.pdf),
these are annual matched mailing-address endpoints. N1 is filing units,
not people. AGI is in nominal thousands of dollars on the year-2 return
and can include deficits. The analysis is exact on the published rounded
figures; it does not locate the income when earned, capture every move, or
include nonfilers. The separate gross migration file is not this universe.

## Empirical results

| Wave and boundary | Net returns | Net reported AGI attached to moves |
| --- | ---: | ---: |
| 2022–23 panel exterior | −492 | −$757.202m |
| 2023–24 panel exterior | +405 | −$706.915m |
| 2023–24 Multnomah, all domestic | −524 | −$585.950m |
| 2023–24 Multnomah, panel exterior only | +734 | −$341.260m |

In 2023–24 the panel had 45,244 inbound and 44,839 outbound filing units.
Mean year-2 AGI was $77,164 inbound versus $93,626 outbound. At the
midpoint mean, the net count contributes +$34.585m; at the midpoint count,
the directional mean difference contributes −$741.500m. These are
arithmetic contributions to the observed net, not causal effects or
individual-level sorting estimates. Multnomah's count sign changes when
within-panel moves are removed in both waves; its AGI sign does not.

## Conditional rate transfer

Carry forward 2022–23 outside-only AGI per matched return with no rounding
or tuning and use it with the **observed** 2023–24 outside-only county
volume in each direction. Score the six gross directional amounts and the
single panel net separately. The gross error divides the sum of absolute
county-direction residuals by all 90,083 observed boundary returns.

| Prior-wave rate | Gross error per return | Predicted panel net AGI | Panel net absolute error |
| --- | ---: | ---: | ---: |
| Pooled | $9,571 | +$33.851m | $740.766m |
| Direction only | $5,044 | −$636.520m | $70.395m |
| County and direction | $2,200 | −$629.568m | $77.347m |

Direction-specific rates get the panel sign right in this comparison.
More local rates reduce gross error, but the direction-only rule has a
smaller panel net error. This is a retrospective one-transition check of
income composition, not an independently preregistered holdout or a
joint forecast of mover counts and income.

## What is verified

[Lean](../lean/CountyAGIBalance.lean) proves that a common nonnegative AGI
per filing unit cannot produce a negative net when the return net is
nonnegative. For such a wrong-sign prediction, the magnitude of the
negative observed balance lower-bounds the sum of absolute errors across
the two gross panel directions (at least $706.915m here). Lean also
states the exact condition under which removing the internal balance can
make the exterior net positive. The midpoint identity is already proved
by [MigrantIncomeMix](../lean/MigrantIncomeMix.lean). These are statements
about arithmetic, not validations of the IRS data or the forecasts.

A simulation of competitive exit should report matched-unit counts and
resources attached to moves as separate targets, with explicit treatment
of outside destinations and annual observation. No society simulation
was run or changed here. The observation is not local tax receipts,
portable wealth, welfare, or a causal response to governance, and is
not evidence for or against a regime.

Reproduce the [exact report](../empirical/irs_county_mobility/agi_balance.json)
using the four linked county CSVs:

```sh
python -m empirical.irs_county_mobility.agi_balance \
  countyoutflow2223.csv countyinflow2223.csv countyoutflow2324.csv countyinflow2324.csv
```

The [county volume bridge](IRS_COUNTY_VOLUME_BRIDGE.md) separates the
frozen-count forecast from diagnostics using observed counts.

The [county boundary audit](IRS_COUNTY_BOUNDARY_LATTICE.md) compares each
of the seven nonempty subsets' own domestic boundary with the exterior of
the fixed three-county panel.
