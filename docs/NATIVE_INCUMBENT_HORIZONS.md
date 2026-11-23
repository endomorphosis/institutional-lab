# Does the exit result replicate across starts and time horizons?

The [seven-tick stock audit](NATIVE_INCUMBENT_STOCK.md) found a sharp divergence:
with exit open, a one-unit diversion request cut the incumbent's selected net
fiscal receipts but increased terminal food. This follow-up fixes the same
cap-five, unprotected, audit-off setting and tests whether that result survives
different starts and different endpoint ticks.

The [design](../validation/native_incumbent_horizons/design.json) fixes seeds
601–608, disjoint from the earlier stock assay's 520–523, in both environments.
Each of the 16 environment/seed starts runs four arms: no request and one
tick-one request, under each of closed and open resident exit. The 1-, 7-,
14- and 21-tick endpoints are repeated observations of the **same 64
trajectories**, not separate samples. The selected actor is fixed by PID before
the request; migration, removal and death do not change who is counted.
The state digest, person and opening food agree across all four arms at each
start. Each requested diversion actually paid at tick one in both gate arms.

## Focal cash and terminal food diverge, but not the same way

Each total below is request minus no request, summed across 16 starts. The
interaction asks how opening exit changes that request effect, rather than
comparing open and closed terminal wealth directly.

| Tick | Focal cash, open | Food, closed | Food, open | Food: open minus closed | Open food: losses / ties / gains |
|---|---:|---:|---:|---:|---:|
| 1 | +16 | +16 | +16 | 0 | 0 / 0 / 16 |
| 7 | +10 | +8 | −9 | −17 | 2 / 7 / 7 |
| 14 | +9 | +3 | −4 | −7 | 2 / 11 / 3 |
| 21 | +8 | +3 | +2 | −1 | 1 / 13 / 2 |

In the disjoint starts, the earlier pooled seven-tick pattern (focal cash
negative, terminal food positive) does **not** replicate. The signs flip:
open-gate focal cash is positive and terminal food is negative. Two losses
outweigh seven gains at tick seven, so the negative total is not a typical
loss. Both losses use seed 607, one in each environment. As a post-hoc
sensitivity check, removing both 607 rows changes the open food total
from −9 to +12 and the interaction from −17 to +4. All rows remain in
the primary result. At tick 21, terminal food in the open arm is positive on net, most
pairs tie, and the open-minus-closed effect has shrunk from −17 to −1.
There is still one open-gate start (abundant, seed 602) where fiscal
cash falls and terminal food rises at each delayed horizon. The result is sensitive to the sampled
starts, the horizon and whether the outcome is fiscal cash or actual food.

The [pinned report](../validation/native_incumbent_horizons/report.json)
keeps each start's four trajectories at the declared endpoints, cumulative
meals, the original actor's survival indicator, and separate environment
summaries. Closed-gate survival is one lower in the request arms at tick
14; open-gate survival is one higher at tick 21. These are sparse
differences, not a survival estimate. The stock balance uses the prior
[Lean-audited decomposition](NATIVE_INCUMBENT_STOCK.md); its residual
is not an inferred cause or a gross flow. No horizon, parameter, gate or
start is selected for its outcome. These are synthetic same-engine
checks, not a population estimate, a learned policy, or a statement that
exit deters real-world diversion.

Replay: `python -m validation.native_incumbent_horizons.assay`.
