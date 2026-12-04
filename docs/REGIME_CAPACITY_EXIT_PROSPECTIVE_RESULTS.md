# Results: the capacity-and-exit interaction differs by ecology

This executes the [frozen protocol](REGIME_CAPACITY_EXIT_PROSPECTIVE.md)
published at `48829e24611e4f88e2c86f86ba9dc46e2c61842f`. The run
retained all 192 eight-tick worlds. The cap, exit toggle, conflict-off
setting, four seeds, ecologies, placements, endpoints, and scoring
were unchanged. No arm was excluded, replaced, or added.

## Model results

The primary number is how widening the cap from 32 to 36 changes
the **neo-monarchy minus comparator difference in exit-on minus
exit-off mean cumulative meal units per opening founder**. A negative
number means widening reduced the relative change for neo-monarchy;
it does not say that its founders had fewer meals in absolute terms.
The denominator is 480 opening founders per origin in each of the
four pooled capacity/exit arms, or 240 per ecology.

| Comparator | Exit comparison at cap 32 | At cap 36 | Cap moderation, pooled | Abundant | Constrained |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resident vote | +323/480 | +79/120 | −7/480 | −1/20 | +1/48 |
| Hereditary rule | −49/480 | −23/240 | +1/160 | −13/240 | +1/15 |

Widening the cap did **not** reverse the direction of the relative
exit comparison against either comparator in the pooled panel. But its
moderation was negative in abundant worlds and positive in constrained
worlds for both comparisons. Absolute outcomes also matter:
neo-monarchy's exit-on mean fell from 427/30 to 1357/96 meal units per
opening founder as the cap widened, even though its relative contrast
versus hereditary rule moved upward. The [exact score](../validation/regime_capacity_exit_prospective/execution_score.json)
retains all arm levels, both secondary endpoints, and all eight blocks.

In exit-on worlds, capacity-rejection events fell from **357 to 141**.
Native household commits rose from **883 to 891**, person crossings
from **1,072 to 1,082**, and actual transport costs from **883 to 891**
food units. In the constrained ecology alone, person crossings went
from 536 to 535 despite fewer capacity rejections. These are paired
aggregate contrasts, not the causal fate of the previously rejected
requests. All exit-off arms had no native household commits or capacity
rejections. Across all 48 matched exit-off capacity pairs, the retained
founder/movement tick projections and closing RNG digests matched;
this is not a claim of equality of every internal state variable.

## Evidence and limits

Only the fixed opening cohort enters the founder measures. The meal
measure is the existing final observation. A founder present at tick
opening has a final row even if the founder dies during the tick;
recorded zero there can represent zero actual intake or the engine's
zero default when there is no actual intake record. An absent row
means that the founder was no longer alive at tick opening. Neither
case is a verified reached-meal or starvation indicator.

Only logged native household commits enter the movement first stage.
Capacity rejections are request events that reached the admission
check, not distinct rejected people or moves that would otherwise
succeed. A founder can cross more than once, but counts only once in
the distinct-founder endpoint. Arms share the predeclared opening
projection, not a synchronized sequence of within-world events. The
caps apply throughout the run and affect demography as well as
admission. The exit toggle applies to all jurisdictions.

[Lean 4](../lean/SharedCapacityExit.lean) verifies the contrast
identities, not the outcomes, execution, or economic assumptions.
The exact scorer validates the retained trace structure and matches
the published design. Independent reconstruction does not establish
that the receipt has a cryptographic origin in the engine.

**No empirical evidence was added.** These outcomes are from a fixed
synthetic panel, with four seed values reused across ecologies and
placements, not a sample of people or independent political systems.
The experiment does not isolate a receiving-seat intervention, measure
welfare, or validate mobility, comparative governance or a real-world
policy.

## Replay without running worlds

```sh
python3 -m validation.regime_capacity_exit_prospective.execute score \
  validation/regime_capacity_exit_prospective/execution_trace.json.gz
python3 -m unittest discover -s empirical/tests -p test_regime_capacity_exit_execution.py -v
```

The compressed [native tick receipt](../validation/regime_capacity_exit_prospective/execution_trace.json.gz)
retains a founder roster per block, eight tick snapshots per arm, a
restricted ordered movement journal with commits and exact capacity
rejections, and the native migration outflow increments. Full opening
state and RNG state are not embedded. The scorer selects no new worlds.

For how these fixed-panel conclusions depend on the relative ecology
weights, see [the common-mixture sensitivity check](REGIME_CAPACITY_EXIT_ECOLOGY_MIX.md).
