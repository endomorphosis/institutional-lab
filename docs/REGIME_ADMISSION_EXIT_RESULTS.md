# Admission-only results: widening helps relative to one comparator, not both

All **192** worlds in the [published freeze](REGIME_ADMISSION_EXIT_PROSPECTIVE.md)
at `3539fc3ceb0d04607be53b36518b818ca00cbc73` ran once, eight ticks
each. Physical capacity stayed **36** throughout. The arms varied only
the receiving admission ceiling (32/36), household exit (off/on), and
the predeclared ecology, seed and regime placement. Conflict was off
throughout. No cell was replaced, tuned, or omitted.

## Model results

The primary figure is how widening admission from 32 to 36 changes
the difference between neo-monarchy and a comparator in their
**exit-on minus exit-off meal units per opening founder**. A positive
number favors neo-monarchy on this relative change, not necessarily
on absolute meals. Each pooled arm has 480 opening founders per regime,
or 240 per ecology.

| Comparator | Relative exit effect at 32 | At 36 | Widening effect, pooled | Abundant | Constrained |
| --- | ---: | ---: | ---: | ---: | ---: |
| Resident vote | +23/40 | +59/120 | −1/12 | +1/80 | −43/240 |
| Hereditary rule | +17/160 | +1/6 | +29/480 | +1/24 | +19/240 |

Neither primary pooled comparison changes sign when the admission limit
changes. The relative widening effect against resident vote is positive
in abundant worlds but negative in constrained worlds. Widening
increases neo-monarchy's own exit-on meal average from **1131/80** to
**6799/480** (an increase of 13/480), even though its relative advantage
versus resident vote shrinks. In the equal-weight pooled panel, widening
improves the relative exit change against both comparators for the two
secondary endpoints (survival and distinct founder movers). The
[exact score](../validation/regime_admission_exit_prospective/execution_score.json)
retains all absolute arm levels and all eight blocks.

| Native exit-on events | Ceiling 32 | Ceiling 36 |
| --- | ---: | ---: |
| Household commits | 850 | 867 |
| Person crossings | 1,094 | 1,121 |
| Real transport food units | 850 | 867 |
| Physical-capacity rejections | 251 | 209 |
| Policy-capacity rejections | 63 | 0 |

Physical capacity was unchanged, but the realized request sequence and
occupancy can differ. These are event totals, not a claim that the 63
policy denials would turn into 63 moves. The 48 matched exit-off pairs
agree on retained founder/movement tick projections and closing RNG
digests. They had no native commits, capacity denials, or migration
outflows. Equality is not asserted for every internal state variable.

## What was verified

The reviewed runner SHA-256 is
`be8f2dedd739e8648e6cc0ece37dfd4a0548a941d99a4ca6468c881fc7e9598e`;
the reviewed scorer SHA-256 is
`fd87483f6dc1d4cc7dcbd66134536ac62983aff329a0abb0573290d60497d20b`.
The [compressed trace](../validation/regime_admission_exit_prospective/execution_trace.json.gz)
has SHA-256
`52cc513a7f130980add740af87787dcc6c5a56f709bbe1a2a8e972bb27bc3bc8`.
It retains the common opening-founder roster and normalized opening
digest for each block, per-tick meals and survival for those founders,
the ordered commit and capacity-denial projection, and native
migration outflow increments. Independent replay reconstructed scores
from the archive; the archive does not carry complete state or RNG
streams. Movement tags distinguish the two denial reasons; policy
denials retain occupied, incoming, physical and policy counts.

[Lean 4](../lean/AdmissionExitParity.lean) proves the contrast identity
conditional on equal exit-off totals. The replay checks that premise on
the retained data. Lean does not verify the engine, forecast outcomes,
or prove that widening improves a trajectory.

## Limits

Only the fixed opening cohort enters founder endpoints. Recorded zero
in a final observation can be real zero intake or the zero default if
no meal was recorded; a dash means absent from the tick-opening living
roster. Neither is a reached-meal or starvation measure. Native
crossings can include repeated moves and nonfounders. They are not
resident exit probabilities. There is no new empirical evidence.

The admission switch does not change demographic capacity rules, but
different realized migration can affect later demography and resources.
The previous shared-cap experiment used different seeds and a different
intervention. The two studies do not identify mediation or establish
a political ranking. This panel contains four seeds reused across
placements and ecologies; it is not a population sample.

## Replay without running worlds

```sh
python3 -m validation.regime_admission_exit_prospective.score \
  validation/regime_admission_exit_prospective/execution_trace.json.gz \
  --expected-runner-sha256 be8f2dedd739e8648e6cc0ece37dfd4a0548a941d99a4ca6468c881fc7e9598e
python3 -m unittest discover -s empirical/tests -p 'test_regime_admission_exit_*.py' -v
```

For who gains or loses a recorded crossing under the wider ceiling, see
the [paired founder and denial replay](REGIME_ADMISSION_CEILING_CHURN.md).
