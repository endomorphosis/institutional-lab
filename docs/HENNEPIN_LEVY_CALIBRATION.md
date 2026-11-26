# Hennepin County: how much room to raise rates would protect a fixed levy?

[The routed levy test](ROUTED_LEVY_SUPPORT.md) showed that equal losses of
tax capacity do not imply equal funding losses. This replay checks the levy
arithmetic against four published city rows, then asks how much higher the
local rate would have to go to keep the certified levy funded under a common
hypothetical shock.

## What the county tables verify

The four inputs are Hennepin County's final payable-2026
[city tax capacity](https://www.hennepincounty.gov/-/media/Hennepin-Headless/Hennepin-Gov/services/property/property-taxes/taxing-district-information/2026-tax-capacity-values-city-town.pdf?hash=5533A24551F8D43A6C372E6B7C5472E3&rev=b857a243af0a40f780ab41e374f37c8d#page=1),
[city levy](https://www.hennepincounty.gov/-/media/Hennepin-Headless/Hennepin-Gov/services/property/property-taxes/taxing-district-information/2026-tax-levies-city.pdf?hash=E645D4486838B65798150E3396B0638D&rev=05895be670a040d2911b79f5d6088a59#page=1),
and [2026](https://www.hennepincounty.gov/-/media/Hennepin-Headless/Hennepin-Gov/services/property/property-taxes/taxing-district-information/2026-property-tax-rate-breakdown.pdf?hash=D90E7FDC4F2A279F5B74BD15FD4ACCE8&rev=b7b60b29350947458a6e3fde09ab8cb0#page=1)
and [2025](https://www.hennepincounty.gov/-/media/Hennepin-Headless/Hennepin-Gov/services/property/property-taxes/taxing-district-information/2025-property-tax-rate-breakdown.pdf?hash=B3146CA697B902AAEF15448D606CEBB0&rev=36f0d2e6df31468e8bde4d108270e25c#page=1)
city net tax capacity rate tables, all on page 1. These are selected municipal
rows, not a representative sample. The arithmetic uses the capacity labeled
“Used for Local Rate,” not gross capacity, and the separate distribution value.
It uses the city rate, not a composite rate or a referendum market value rate.

For each city, 2026 distribution capacity times the **2025** city rate rounds
to the published whole-dollar distribution levy. Subtracting that from the
total levy reproduces each published local levy. This matches the split in
[Minnesota's apportionment law, subdivision 3](https://www.revisor.mn.gov/statutes/2026/cite/473F.08#stat.473F.08.3).

The local rate implied by dividing the published local levy by local capacity
is not identical to the separately printed 2026 rate. The latter is higher by
0.042–0.218 basis points across the four rows (about $139–$14,781 when applied to
the respective local bases). Display rounding to the nearest 0.001 percentage
point alone cannot explain every residual. The replay preserves the differences
and does not infer their causes or calibrate a rate limit from the published rate.

## Stress test with a fixed target

Hold the certified target T and prior rate r fixed. With retained local and
distribution capacities B′ and D′, the minimum feasible local rate is
(T − rD′) / B′ in the modeled domain (B′ > 0, 0 ≤ rD′ ≤ T).
The model does not round the levy split in this stress comparison, and anchors
the no-shock rate on the exact split under the same calculation, so it starts
fully funded. Relative to that no-shock rate, the required increase is
(baseline local rate × local capacity lost + r × distribution capacity lost) / B′.
Lean checks the cross-multiplied threshold, endpoint inequalities and fixtures.
Both endpoints are allowed by the scenario; the range is not a confidence interval.

Every city loses 1% of its local capacity, with distribution capacity loss
ranging from 0% to 8% of its own distribution capacity. The two **hypothetical**
ceilings let the city raise the local rate by up to 50 or 100 basis points
(0.50 or 1.00 percentage points). Holding the target fixed, the results are:

| City | Required rate increase | At +50 bp | At +100 bp |
| --- | ---: | --- | --- |
| Minneapolis | 71.64–140.64 bp | Always short | Depends on distribution loss |
| Bloomington | 47.60–76.19 bp | Depends on distribution loss | Always funded |
| Brooklyn Center | 63.88–229.65 bp | Always short | Depends on distribution loss |
| Edina | 32.50–39.05 bp | Always funded | Always funded |

At +100 bp, Minneapolis covers the target through about 3.29% distribution
capacity loss; Brooklyn Center through 1.74%. At the 8% loss endpoint their
modeled shortfalls are about $2.72 million and $423,000. Edina can absorb the
full scenario even at +50 bp. Comparing all four cities separates the same
percentage capacity shock from its dollar and rate consequences.

The county data verify a levy ledger, not these shocks or the exit mechanism.
The loss percentages and ceilings are neither historical outcomes nor legal
limits. The replay does not estimate departure responses, cash receipts,
service cuts, who bears any shortfall, or how a ruler values it.

[Exact report](../empirical/regional_tax_base/hennepin_levy_calibration_report.json):
`python -m empirical.regional_tax_base.hennepin_levy_calibration`.

[The recurring ceiling test](CAPPED_LAGGED_LEVY.md) applies the same shock and
updates the prior rate across simulated periods, separating the first gap
from any persistent shortfall.

[The two-vintage bridge](HENNEPIN_RATE_BRIDGE.md) adds the observed
payable-2025 roll and separates the change in the certified target from
changes in tax capacity and the preceding local rate.
