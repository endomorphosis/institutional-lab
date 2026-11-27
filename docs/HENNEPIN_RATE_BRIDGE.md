# What changed the local rates across two Hennepin tax rolls?

The [permanent-shock simulation](CAPPED_LAGGED_LEVY.md) holds the certified
levy fixed to isolate feedback from the prior local rate. The real levy
targets did not stay fixed. This replay uses observed city tax rolls for
payable 2025 and 2026 to separate budget changes from capacity changes and
the delayed effect of the prior local rate.

## Observed inputs and accounting check

For the four cities in the [2026 calibration](HENNEPIN_LEVY_CALIBRATION.md),
add the county's final payable-2025
[city tax capacity](https://www.hennepincounty.gov/-/media/Hennepin-Headless/Hennepin-Gov/services/property/property-taxes/taxing-district-information/2025-tax-capacity-values-city-town.pdf?hash=91D0D1606C9D9CF273C7D4347A67B692&rev=4dd76f6873f14c99a260d556a223ed40#page=1),
[city levies](https://www.hennepincounty.gov/-/media/Hennepin-Headless/Hennepin-Gov/services/property/property-taxes/taxing-district-information/2025-tax-levies-city.pdf?hash=89A4D98C433185D3831B18168C1F9239&rev=414ea8b83c204884966872082e4efea1#page=1),
and the [2024 city net tax capacity rates](https://www.hennepincounty.gov/-/media/Hennepin-Headless/Hennepin-Gov/services/property/property-taxes/taxing-district-information/2024-breakdown.pdf?hash=E878D3AF089C356B1D932DC5DA3BCD4A&rev=24efa72447b54e0c8bf508e4460ae17a#page=1),
all on page 1. In all eight city-year rows, the preceding published local
rate times distribution capacity rounds to the published distribution levy
and subtraction from the target reproduces the published local levy. The two
independently printed city-rate columns are retained; their changes differ
from the unrounded model by at most 0.058 basis points across these rows.
The model does not reconcile the source of the rate residuals.

## What explains the rate change in the arithmetic?

Write each unrounded local rate as r = (T − qD)/B, where T is the certified
target, q the preceding rate, D the distribution base and B the local
base. From vintage 0 to 1, with Δ denoting the later minus earlier input,

```
B₁ (r₁ − r₀) = ΔT − q₀ΔD − D₀Δq − ΔDΔq − r₀ΔB.
```

Dividing by B₁ puts each signed component into the same rate units. The
interaction ΔDΔq is shown separately rather than assigned entirely to
whichever input is entered first. For comparison the report updates the
same four coordinates in all 24 orders and retains minima, maxima and
averages. In every order and city the certified target is the largest
single change in absolute size, and the other three effects together are
negative. These are alternative decompositions of the
same ledger, not scenarios with different causal histories.

| City | Observed increase, bp | Modeled increase, bp | If target alone stayed at its 2025 level, bp |
| --- | ---: | ---: | ---: |
| Minneapolis | +471.60 | +471.57 | −127.19 |
| Bloomington | +318.50 | +318.49 | −11.32 |
| Brooklyn Center | +242.10 | +242.16 | −140.23 |
| Edina | +193.70 | +193.67 | −49.53 |

In the last column, both tax bases and the preceding rate still take their
observed 2026 values. Without the increase in the certified target, those
inputs imply a lower rate in all four cities. In Minneapolis, for example,
the target change adds 598.76 bp in the anchored bridge, the lagged rate
offsets 108.37 bp, and the other effects, including the interaction, offset
about 18.83 bp more. Lean checks the decomposition, the telescoping change
for ordered updates, and the sign of each real-row target-freeze comparison
in exact scaled arithmetic.

This checks accounting across two observed vintages. It does not identify
why targets or capacities changed, infer exits, or estimate a city's
reaction to exit. The freeze is not a budget forecast: an authority setting
a different target in the real world could also face different rates and bases.

[Exact report](../empirical/regional_tax_base/hennepin_rate_bridge_report.json):
`python -m empirical.regional_tax_base.hennepin_rate_bridge`.

[The two-period target-reset sensitivity](LEVY_TARGET_RESET.md) changes the
target under matched synthetic inputs, without attributing the observed
year-to-year changes above to an exit or any other cause.
