# Same exits, opposite incentives under a fixed levy target

[Typed exit routing](REGIONAL_EXIT_COMPOSITION.md) bounds the origin's lost
taxable capacity. This assay asks when the loss actually reduces the levy
that the remaining base can support. The breakpoint matters: a jurisdiction
can lose capacity, raise its local rate within the ceiling, and still fund
the same targeted levy. Even identical pre-exit funding headroom does not
settle the question when local and pooled capacity carry different rates.

## Linked calculation

Let the fixed target be T, the restraint baseline have local capacity B
and distribution capacity D, and the hypothetical local rate ceiling and
fixed prior local rate be c and r. The baseline levy limit is H = cB + rD.
Under the deviation, the same cohort of completed departures always removes
local capacity x. A route assignment also removes distribution capacity y
only to the extent that eligible capacity exits the pool, weighted by the
origin's fixed share. The resulting loss in the levy limit is d = cx + ry.

The supported levy is min(T, H) before departure and min(T, H − d)
afterward. **The departure-attributable loss is the difference**, not the
entire gap to the target. For feasible 0 ≤ d ≤ H it equals
max(0, d − max(0, H − T)). Lean verifies this identity, monotonicity, and
the private payoff bounds for exact scaled arithmetic. The Python replay
uses exact rationals, preserving the feasible route assignments that attain
both endpoints. It does not assert every intermediate value is attainable.

The local/areawide split uses the arithmetic of the
[Minnesota apportionment rule, subdivision 3](https://www.revisor.mn.gov/statutes/2026/cite/473F.08#stat.473F.08.3):
the local levy is residual after the areawide levy at the prior local rate.
The [levy ceiling assay](LEVY_CEILING_EXIT.md) introduces a **hypothetical**
current local ceiling, not a legal rate limit. Here both rates and the target
are fixed across the two alternatives in each row. Neither the rate pairs
nor the moving businesses and routes are Minnesota observations.

## Matched experiment

All rows have 100 completed departures under the deviation and none under
restraint. Of 50 eligible places in B, which shares the pool with A, and 80
in C, which is outside it, exactly 67 movers go outside. Half the movers
carry 0.5 units of eligible capacity and half carry 1.5. At a 40% pool share
and 3/8 origin allocation, exactly 60 local capacity units and 7.575–12.525
distribution capacity units are lost. Baseline local and distribution
capacities are 400 and 100, with a fixed target of 215 levy units.

| Local ceiling / prior rate | Initial headroom | Incremental levy support lost | Private choice |
| --- | ---: | ---: | --- |
| 0.51 / 0.51 | 40 | 0 | Strict deviation |
| 0.50 / 0.50 | 35 | 0–1.2625 | Route composition can flip the choice |
| 0.49 / 0.49 | 30 | 3.11175–5.53725 | Strict restraint |
| 0.40 / 0.90 | 35 | 0–0.2725 | Strict deviation |
| 0.60 / 0.10 | 35 | 1.7575–2.2525 | Strict restraint |

The last two rows share the same headroom, cohort, routes and capacity
losses. Increasing the weight on the larger local loss changes the funding
and incentive bounds. Private gain is 1, with a stipulated 1-for-1 value
placed on the supported levy lost and no other continuation loss. At a
zero owner exposure the fiscal effect does not change the private choice.
The replay also includes a separate nonfiscal-loss control and an already
underfunded baseline: with a 15-unit starting shortfall, exit increases it
by 27.03–29.01, not 42.03–44.01.

Levy support is not actual cash receipts, a service cut, or evidence of
the ruler's private exposure. Reserves and fiscal responses beyond changing
the local rate up to the ceiling are omitted, as are endogenous migration,
one-year reassessment and changes in allocation weights. This isolates a
conditional path from exit to discipline without assuming the direction of
the result.

[Exact report](../empirical/regional_tax_base/routed_levy_support_report.json):
`python -m empirical.regional_tax_base.routed_levy_support`.

[Hennepin County's final city levies](HENNEPIN_LEVY_CALIBRATION.md) supply
observed baseline inputs for a separate rate-headroom stress test. Its shocks
and ceilings remain hypothetical.
