# Equal exit counts can give opposite owner incentives

In this three-jurisdiction experiment the owner gains 70 units by deviating
from restraint. Exactly 100 movers leave in response in every main case.
Yet the deviation is profitable in one case and unprofitable in another.
Every case has 130 slots. The difference is where they are, not how many
slots exist or how many movers leave.

This extends the [exit-discipline experiment](v23/EXIT_DISCIPLINE_PROTOCOL.md):
discipline means incremental loss of owner continuation value outweighs the
immediate private gain. It does not mean the policy is socially optimal,
nor that one government form dominates another.

## Institutional input and assumptions

The [Minnesota Department of Revenue manual, p. 302](https://www.revenue.state.mn.us/sites/default/files/2025-09/manual-september-2025.pdf#page=302)
describes an area-wide pool based on 40% of qualifying commercial-industrial
tax-base growth, with distribution governed separately. This motivates a
[regional tax-capacity ledger](REGIONAL_TAX_BASE_EXIT.md), not a measured
relationship between migration and owner cash.

The settings are synthetic: A is the origin; B belongs to its pool, C does
not. Assume no baseline moves and 100 completed departures after the
deviation, each eligible for either destination but limited by joint slots.
Every completed move takes one unit of eligible capacity from A and
recreates it at the destination. This is stipulated taxable activity,
not a claim that a household takes property with it. Hold the origin’s
pool distribution weight at 3/8. The assay does not estimate fund
collections, adapt rates, model renegotiation or let the owner choose the
slots. It assumes private discounted value of one payoff unit per lost
public capacity unit in the main cases and zero other continuation loss,
with a separate zero-link control.

## Sharp routing comparison

If `y` of the `m` movers choose C, exactly `m - y` go to B. With slots
`B` and `C`, the feasible interval is
`max(0, m - B) ≤ y ≤ min(m, C)`, provided jointly there is room for
all completed moves. B keeps its arrivals in the shared pool. C removes
the pooled share of its arrivals, of which A would have received 3/8.
Public capacity lost by A is therefore `0.60 m + 0.15 y`. In the main
scenarios only, the owner loss has the same numbers under the explicit
private-value conversion.

| Slots at B / C | Feasible moves to C | Owner loss | Deviation minus restraint | Result |
| --- | ---: | ---: | ---: | --- |
| 80 / 50 | 20–50 | 63–67.5 | +2.5 to +7 | Deviation strictly pays for every route |
| 20 / 110 | 80–100 | 72–75 | −5 to −2 | Restraint strictly pays for every route |
| 50 / 80 | 50–80 | 67.5–72 | −2 to +2.5 | Either result is feasible |
| 50 / 80, no private link | 50–80 | 0 | +70 | Deviation strictly pays despite real capacity loss in the model |
| 50 / 80, no pool | 50–80 | 100 | −30 | Routes cost the same; restraint strictly pays |

With this main-case gain and conversion, at least 67 of the 100 movers
must go to C for strict deterrence. No probabilities over the routes
are imposed. The interval is an attainable envelope over integer counts,
not a confidence interval; a zero payoff difference is a tie, not strict
deterrence. The matched cases show that counting exits alone need not
identify an owner's incentive. Fiscal links, destinations, and the
owner’s exposure have to be measured separately for an empirical test.

[Lean](../lean/RegionalExitRouting.lean) verifies route feasibility,
attainment of both endpoints and when strict restraint or strict deviation
holds at every feasible split, in exact common-denominator payoff units.
The Python tests independently enumerate integer splits and reallocate the
shared pool before and after. Neither proves the private conversion,
behavioral response, or governance result outside the model.
[Replay output](../empirical/regional_tax_base/regional_exit_routing_report.json):
`python -m empirical.regional_tax_base.regional_exit_routing`.

When movers carry different amounts of eligible capacity, the same route
count can support opposite incentives. See
[the typed exposure experiment](REGIONAL_EXIT_COMPOSITION.md).
