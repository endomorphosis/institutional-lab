# Exit discipline when relocation requires a timely deposit bridge

**Synthetic boundary test.** A resident who completes a move from A to B
can trigger a pre-funded deposit bridge for another resident moving from
A to C. If C receives the bridge by its inclusive cutoff, it can enable
a second departure that otherwise could not be funded. An authorization
that arrives after the cutoff pays nobody. There are no competing seats
or substitute offers. The two residents prefer to move after extraction
if they can pay; under restraint they stay by assumption.

## What changes at the same individual liquidity rates?

Write `p1,p2` for the two individual probabilities of self-funding and
`q` for the probability both can self-fund. The bridge adds `p1-q`
expected exits: it needs a funded first mover and an unfunded second
mover simultaneously. This is a joint condition, not a product of the
marginals unless independence is assumed. The feasible endpoints are
`max(0,p1+p2-1)` and `min(p1,p2)`.

With `p1=p2=1/4`, `L1=2,L2=4` (signed net losses to the incumbent
per departure) and extraction gain `G=2`, the late bridge leaves
extraction profitable by `1/2`. When the bridge arrives in time:

| Joint liquidity | Expected added exits conditional on extraction | Incumbent extraction margin |
| --- | ---: | ---: |
| Lowest feasible overlap | 1/4 | −1/2 |
| Independent | 3/16 | −1/4 |
| Highest feasible overlap | 0 | +1/2 |

The same two marginal rates support both extraction and restraint, and
the full interval includes a tie. With a *negative* signed second loss,
enabling a second exit makes extraction more attractive, not less. For
example, `p1=1/2,p2=1/4,q=1/4,L1=4,L2=-4,G=1/4` gives margin
`-3/4` late and `+1/4` on time. Negative loss here means the origin
saves more on that departure than it loses, by assumption. Neither
example equates an exit opportunity with punishment.

Of the 1,134 declared rows, 13 switch strictly from extract to restrain
and 27 switch strictly the other way. These are counts of grid cells,
not probabilities. At fixed margins in three of 378 parameter groups,
the continuous feasible interval permits either strict decision and a
tie. Two of those ties were invisible when looking only at the two
endpoints and the independence example. Expected departure counts
are conditional on extraction, not realized population changes from
the incumbent's choice.

## Reproduction and limits

See the [locked protocol](../validation/exit_guarantor_clock/DESIGN.md).
The [finite model](../validation/exit_guarantor_clock/assay.py) enumerates
all four states, including zero-mass states. The independent replay uses
a separate event calculation. [Lean](../lean/ExitGuarantorClock.lean)
checks four-cell feasibility and accounting, and how the signed loss
changes the incumbent's margin; it does not certify the Python
instrument, behavior, continuous statistical fit, or institutional
efficacy. No new empirical observations, model defaults, world runs or
calibration parameters were added. Real testing would need paired
liquidity records, proof of deposits actually payable by the deadline,
and separately identified net incumbent losses. The program's funding,
consent and administration are assumed, not estimated.

```sh
python validation/exit_guarantor_clock/assay.py --output /tmp/exit-bridge.json.gz
python validation/exit_guarantor_clock/independent.py
python -m unittest discover -s empirical/tests -p 'test_exit_guarantor_clock.py'
```
