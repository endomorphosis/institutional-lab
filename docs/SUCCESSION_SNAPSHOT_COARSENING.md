# What sparse office rosters miss

A leadership tenure benchmark depends on what the observer can see. This
audit takes the same complete succession simulations and makes the
observer look less often. It does not change succession, audit, migration,
or mortality behavior.

## Matched replay

Replay the 16 locked seeds 100–115 from the [open-exit holdout](../validation/succession_exit_holdout/protocol.md).
In each seed use the fixed and near-age-cap synthetic mortality laws,
each crossed with rotation and direct-child priority on death vacancies.
That is 64 worlds, three offices each, over 48 simulation steps.
Require exact per-world parity on the retained complete-trace metrics
from the previous holdout, including deaths and departures, before
using a sampled score.

The [complete observer](../empirical/succession/OBSERVER.md) records each
office at initialization and after each executed opening. A true end is
an occupied opening identity that changes or becomes vacant at the next
opening. The coarser observer always sees initialization and the final
opening. For cadences of 1, 2, 4 and 8 steps, apply **every** possible
phase offset, not an offset selected by the result. Each interval counts
one apparent end only if its left endpoint is occupied and its right
endpoint has a different incumbent or is vacant. The observer does not
assign causes from those sparse endpoints. Neither opening indices nor
sampling periods are years.

## Results

| Mortality law | Complete ends, rotation / priority | Complete gap | Range of eight-step gaps | Strict reversals at eight steps |
|---|---|---:|---:|---:|
| Fixed | 198 / 205 | −7 | −16 to −11 | 9 of 128 seed-offset comparisons |
| Near age cap | 202 / 216 | −14 | −22 to −14 | 9 of 128 seed-offset comparisons |

The gap is rotation minus child priority. Every sampled count is at
most its complete count. But the same sampling schedule can miss
different numbers in each arm. At eight steps this strictly reverses
18 of 256 paired comparisons, concentrated in four fixed-law seed
blocks and two near-law seed blocks. The seed-offset comparisons are
dependent, not independent events. No strict reversals occurred at
two or four steps; those schedules could create or remove ties.
The pooled gap stayed negative at every tested offset for both laws;
there was no pooled reversal. A concrete example is fixed-law seed
109, phase 0 at eight steps: the gap changes from +1 to −1.

No sampled intervals in this panel hid a return to the same person or
an ended spell after an initially empty snapshot. Thus the observed
misses reflect multiple ends compressed into occupied intervals; small
synthetic tests cover missed return and vacancy cases separately.

Lean proves that a sampled interval contributes at most its exact
count for arbitrary identity traces, including vacancies. It also
proves that the change in the paired gap equals the difference in
missed ends. It does not certify the engine, the archive, or a
direction for coarsening bias. These are synthetic observation
results, not historical hazards or a comparison of actual regimes.
The practical requirement for calibration is to match reporting
cadences or reproduce each source's observation rule before comparing
turnover. No simulator defaults change.

```sh
python3 -m validation.succession_snapshot_coarsening.assay
```
