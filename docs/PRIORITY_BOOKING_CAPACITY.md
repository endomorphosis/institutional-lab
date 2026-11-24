# When fallback demand funds capacity but takes away the option to exit

The [receiving-capacity game](STRATEGIC_RECEIVING_CAPACITY.md) lets B and C
each build one slot. If both slots are open to residents of A, the
incumbent switches from display to service and fewer residents try
to leave. The destinations might then not recover the
costs of keeping their slots. Can customers from another source
pay for that capacity when A's residents do not use it?

## A state-contingent version of the same game

B and C decide whether to build before a pair of priority booking
claims is drawn. A claim is specific to one new slot. It fills that
slot if built, and otherwise does not spill into another route. The
existing slots are unaffected. A observes which new slots are still
available, then chooses using the original resident exit allocator.
Each completed incremental arrival yields the destination the same
benefit regardless of where the person came from.

With both new slots built:

| Priority claims | A chooses | Extra arrivals from A: B, C | Priority arrivals: B, C |
| --- | --- | --- | --- |
| Neither | Service | 0, 0 | 0, 0 |
| C only | Display | 1, 0 | 0, 1 |
| B only | Display | 0, 1 | 1, 0 |
| Both | Display | 0, 0 | 1, 1 |

One priority claim can therefore fill **both** slots: blocking the
first weakens the exit threat, A chooses display, and an A resident
fills the remaining slot. The distinction matters for forecasting
utilization from each destination's own booking data.

## Marginal booking rates do not determine whether both build

Let `q` be the probability of neither claim. A lone builder fills
its slot in every state, so its expected net is `r − k` for per-arrival
value `r` and build cost `k`. If both build, each has expected net
`(1 − q)r − k` and A chooses genuine service with probability `q`.
At `r = 5` and `k = 2`, both build is sustainable when `q ≤ 60%`.

Keep each individual claim rate fixed at 30%, and vary only overlap:

| Relationship between claims | Neither claim | Net per destination if both build | Pure equilibria |
| --- | ---: | ---: | --- |
| Always coincide | 70% | −0.50 | B only or C only |
| Independent | 49% | +0.55 | Both |
| Never coincide | 40% | +1.00 | Both |
| Exactly at the investment threshold | 60% | 0 | B only, C only, or both |

So independence is not an innocuous assumption. And even when both
build, stronger fallback utilization leaves fewer states in which
A feels the full exit threat. This is not a claim that changing the
correlation monotonically changes overall equilibrium service:
different correlations can change the equilibrium set, and this
assay does not select between pure and mixed strategies.

## Scope and checks

[Lean](../lean/PriorityBookingCapacity.lean) proves the exact interval
for the neither-claim frequency from the two marginal frequencies
(for integer counts with a common denominator), the full-investment
threshold, and the pure-equilibrium classifications on each strict
side. Python uses rational probabilities and runs the prior
resident-level response on all four build profiles and all four
claim states. With no claims the earlier capacity game is recovered.
The [pinned report](../validation/priority_booking_capacity/report.json)
shows every expected payoff and the full-build state responses.

The priority rule, booking process and equal values across arrival
sources are synthetic. Claims need not be priority bookings in a
real jurisdiction. The construction excludes the welfare of those
with priority claims, and it does not assess whether giving them
priority is socially desirable or estimate any particular correlation.
A practical measurement target is the **joint availability of usable
routes at the moment of choice**, not separate average vacancy rates.

Replay: `python -m validation.priority_booking_capacity.assay`.
