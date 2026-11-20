# Exit timing can reverse the owner's incentive at matched annual endpoints

A comparison that measures only year-end residence cannot distinguish early
from late departures. This bounded synthetic exercise runs the same
fixed-priority admission engine as the [route assay](WEALTH_TAX_ROUTING_ASSAY.md).
In both extraction branches, one identical origin resident leaves for C and
stays there. Only the phase in which the request is submitted changes. Both
branches have the same full vector of starting and ending sites and the same
number of committed moves. Under restraint the resident stays throughout.

The example stipulates two collection periods, a receipt of 4 in each period
for an origin resident, a discount factor of 1/2 for the second period, and an
immediate net extraction gain of 3 before accounting for any lost receipts.
Each receipt is collected **after** the period's allocation. All other
payoffs cancel by assumption; this exercise supplies no independent estimates
of receipts, avoided costs, replacement cash flows, or reaction speed.

| Extraction departure | Period 1 discounted loss | Period 2 discounted loss | Incremental gain minus loss |
| --- | --- | --- | --- |
| Early | 4 | 2 | −3 |
| Late | 0 | 2 | +1 |

Lean verifies the signed comparison generally: if the ending loss is below
the gain and the sum of the earlier and ending losses covers it, late exit
leaves a strictly positive extraction incentive while early exit does not.
With the departure indicator fixed at true in both cases, no deterministic
Boolean classifier using that indicator alone recovers both decisions. This
is a proof for the stated two-period payoff model, not a refinement proof for
the Python simulator or a claim about Swedish wealth-tax administration.

The timing and receipt mapping are imposed, not inferred from applications,
tax data, or the empirical annual outflow coefficient. Therefore an annual
migration target can constrain realized year-end movement without, by itself,
telling us whether exit imposes a sufficiently prompt fiscal penalty.

Replay: `python3 -m empirical.policy_exit.wealth_tax_timing_assay`.
