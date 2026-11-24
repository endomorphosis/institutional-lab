# Who builds the capacity that makes exit credible?

The [prior three-jurisdiction mechanism check](SCORE_EXIT_CAPACITY.md)
held receiving slots fixed. Here, B and C choose independently whether
to build one extra slot. The choice is made simultaneously and is public
before A chooses a policy. A responds as in the exact resident-level
assay. The receiving jurisdictions cannot reallocate or revoke the slots
after seeing A's choice.

## What the destinations anticipate

B starts with two slots that are taken by baseline movers. C starts
with none. All four contestable residents are independently informed
and can use either destination. Only when B and C **both** add a slot
does A switch from display to genuine service. The switch means
the new slots are both empty: residents no longer want to leave.
If only one builds, A keeps choosing display, and that builder
gets one additional arrival.

Let the net destination benefit of that arrival, before construction
cost, be `r`, the cost of an extra slot be `k`, and the benefit of
verified readiness be `g` (zero in the computational cases).
An investor gets `r - k + g` if the other abstains and `g - k` if
the other invests. Not investing pays zero above the fixed baseline.
The `r` values are synthetic net benefits for receiving communities,
not transfers from movers already counted in resident utility.

## Moderate receiving benefit: good service, but not a stable build

With `r = 5`, `k = 1` and `g = 0` at both destinations:

| Extra slots B, C | A chooses | Arrivals B, C | Destination increments B, C | Origin cohort utility | Joint value |
| --- | --- | --- | --- | ---: | ---: |
| 0, 0 | Display | 2, 0 | 0, 0 | 12 | 12 |
| 0, 1 | Display | 2, 1 | 0, +4 | 14 | 18 |
| 1, 0 | Display | 3, 0 | +4, 0 | 15 | 19 |
| 1, 1 | Service | 2, 0 | −1, −1 | 36 | 34 |

The joint measure adds the starting origin residents' realized utility
(including movers) to net destination increments. It excludes A's
incumbent rents and baseline destination benefits. The two pure Nash
equilibria each build **only one** slot, leaving the origin choosing
display. Jointly building achieves the highest measured value (34),
but either destination can improve its own payoff by dropping its unused
slot. At the interior mixed equilibrium, each invests with probability
4/5, leading to service in 16/25 of realizations and expected joint value
704/25. The model does not predict which equilibrium gets selected.

When incremental arrivals are much more valuable (`r = 30` for both,
same costs), the same two pure equilibria survive but only B building
maximizes this joint measure (44 versus 34 with both). With `r = 0`
neither builds in the unique pure equilibrium, despite the joint
optimum remaining full build. The [exact report](../validation/strategic_receiving_capacity/report.json)
also has unequal receiving benefit and cost.

## Checked equilibrium conditions

[Lean 4](../lean/ReceivingCapacityGame.lean) proves the two asymmetric
pure equilibria are the only pure ones when each has `0 < k < r`
and no readiness reward. It also verifies the indifference probability
`1 − k/r` **for the other destination's mix** in this case, and that
full build is a Nash equilibrium exactly when both destinations'
readiness rewards cover their slot costs. Simply raising the reward
for a completed arrival cannot stabilize full build at positive
cost: the additional arrivals disappear in the full-build profile.
This result concerns this specified game, not the empirical merits
or financing of a particular subsidy policy. Tied pure actions are
included; the mixed diagnostic reports only a unique interior root
for each player, not tied continua.

The Python board is calculated using the previous resident allocator,
not assumed from the payoff matrix. Tests check the matrix and
exhaustively compare its equilibrium routines with the independent
incentive formulas on a small grid.

Replay: `python -m validation.strategic_receiving_capacity.assay`.

This is a limited information-and-capacity mechanism, not a regime
ranking or calibrated result. Existing admission slots are sunk;
destinations have no pricing, reciprocal flow, future demand, or
supply beyond one binary investment each. The capacity incentive can
change if destinations value retention of residents in A, arrivals
arrive from other origins, or unused inventory has option value. The
[priority booking extension](PRIORITY_BOOKING_CAPACITY.md) tests base demand
from another source while holding these choices fixed.
