# Which movers leave the shared tax pool?

The [three-jurisdiction routing experiment](REGIONAL_EXIT_ROUTING.md) found
strict deterrence at 67 outside moves out of 100 when each mover carried
one identical unit of eligible capacity. That cutoff does not generalize to
unequal exposures. At the **same 67 outside moves**, with the same 100 total
capacity units departing A, the owner's modeled loss can be **67.575 to
72.525**. Either action can strictly pay against the same immediate gain of 70.

## What changes and what stays fixed

As before, A and B share a pool and C is outside it. There are 50 B slots
and 80 C slots, 100 completed incremental departures and none under the
restrained baseline. Each mover carries a stipulated amount of eligible
commercial-industrial capacity that reappears at their destination. The
pool share 2/5 and origin allocation weight 3/8 are held fixed. Private PV
loss per capacity unit is set to one in the examples; all other private
continuation costs are zero. These are conditional accounting assumptions,
not measured ownership claims, taxable behavior, or household migration.

The only new main-case feature is heterogeneity: half the movers carry half
a unit each and half carry 1.5 units each. At 67 outside moves, at least 17
must be high-exposure because there are only 50 low-exposure movers. At
most all 50 high-exposure movers can be routed outside. Thus outside
capacity ranges from 50.5 to 83.5, while departing capacity remains 100.
A loses 60% of all departing capacity plus 15% of outside capacity.

| Case with 67 outside moves | Outside high-exposure movers | Private loss | Deviation vs. restraint |
| --- | ---: | ---: | --- |
| Both types can use either route | 17–50 | 67.575–72.525 | Either action can strictly pay |
| 30 high-exposure movers can use only B | 17–20 | 67.575–68.025 | Deviation strictly pays throughout |
| 34 high-exposure movers can use only C | 34–50 | 70.125–72.525 | Restraint strictly pays throughout |
| All movers have unit exposure | Not relevant | 70.05 | Restraint strictly pays |

The feasible outside counts are 50–80 in the all-flexible design. Strict
deterrence is possible even at 50, the lowest feasible count. It is not
guaranteed at 77: the lowest loss there is 69.825. At 78 the lowest loss
rises to 70.05, making deterrence strict for every feasible composition.
The number of outside moves is therefore not enough without their weighted
capacity or at least defensible bounds on it.

## Exact calculation and scope

For two classes, let `y` be the observed outside headcount and let
`[l_L,u_L]` and `[l_H,u_H]` be the feasible class-specific outside counts
given eligibility (before applying the total `y`). If the constraints are
jointly feasible, the high-class count must lie between
`max(l_H, y-u_L)` and `min(u_H, y-l_L)`; choose the low-class count as
`y` minus that high count. Both endpoints can be attained.
[Lean](../lean/RegionalExitComposition.lean) checks this fact, the associated
weighted bounds, and the equal-weight reduction. Exact Lean regressions
also check the 67 and 78 fixtures.

The Python replay allows more than two classes. Assign outside-only movers
first, then fill the remaining outside slots in order of increasing exposure
for the lower bound, decreasing exposure for the upper bound. Swapping a
higher-exposure flexible mover outside for a lower-exposure flexible mover
inside cannot increase outside exposure; reversing the swap gives
the maximum. The replay reports both complete outside count vectors.
It rejects inconsistent counts instead of assigning someone to an
ineligible destination. Tests enumerate individual assignments independently.
This does not model preferences, matching priorities or uncertainty in
actual mover counts. A route-income metric is not a substitute for the
eligible commercial-industrial capacity or owner PV in this ledger.

[Exact report](../empirical/regional_tax_base/regional_exit_composition_report.json):
`python -m empirical.regional_tax_base.regional_exit_composition`.

[Fixed-target levy support](ROUTED_LEVY_SUPPORT.md) applies component-specific
rates and a funding threshold to these same route endpoints, rather than
equating lost capacity with lost levy or owner value.
