# From first migration conditions to simulated final destinations

Physical site and regime labels did not beat uniform on the last fresh-seed
replication. This run asks whether the simulator's own observed benefit and
admission signals improve a forecast when read **before any request in the
first migration phase**. This is tick 1 after preceding within-tick processes,
not time-zero initialization. The predictors know no subsequent decisions,
crossings, survival or destination. They use model-internal signals whose
independent availability in real settings is not established.

The first variant ranks the two alternatives by the engine's household
matched-class consumption/accumulation score net of moving cost. The second
variant ranks only alternatives that would pass a one-tick admission quote
from that same pre-queue state (including affordability, funded meal buffers
and physical capacity, but not origin barriers or every possible governance gate). Both assign a fixed 3/4 probability to a unique
strictly positive top margin and 1/4 to the other destination. Missing
comparisons, ties among eligible options, and no eligible positive option
return uniform (1/2 each). A person without a first-phase household observation
also receives uniform. The screened method may resolve a positive tie when
only one option passes. Admission is a conditional opening quote, not a
promise, and quotes can differ once earlier households move. No destination
receives zero probability. No parameter is fitted on the target.

Both methods and the uniform benchmark score the same people: opening
founders who survive and end at a different physical site after eight ticks.
The endpoint is not the first request, first crossing, or migration
probability. Reuse the same simulator settings, test the next four disjoint
seeds (892–895) in both environments and all six opening placements, and
include all 48 exit-enabled worlds. Each observed run is compared against an
uninstrumented replay, including its trace, closing RNG digest and other
placement outputs. Report the complete panel, tilt coverage, and both mover-pooled and
equal-origin scores. As a retrospective diagnostic only, split these same
movers by whether they crossed in tick 1; crossing is never a forecast input.

## Synthetic result

| Forecast | Mover-pooled Brier | Equal-origin Brier |
|---|---:|---:|
| Uniform | 0.50000 | 0.50000 |
| Score only | 0.35296 | 0.35562 |
| Score with opening admission quote | 0.24194 | 0.24462 |

There were 465 eligible endpoint movers. Across all of them, quote screening
had 370 hits, 30 misses and 65 uniform fallbacks, compared with 324 hits,
85 misses and 56 fallbacks without screening. It beat uniform in all four
seed blocks under both weightings. But all of its aggregate gain came from
the 400 eligible movers who crossed in tick 1 (loss 0.20000 with screening).
On the 65 who did not cross in tick 1, screening returned uniform for
everyone; the score-only forecast made nine tilts and all nine missed.
The latter group is identified retrospectively, not a subgroup we could
recognize when issuing the forecasts. The result establishes short-horizon
predictive information within this simulator, not demonstrated performance
on later decisions or real residents.

Lean proves the exact difference from uniform for a fixed 3/4 tilt:
`(5 × misses − 3 × hits)/(8 × eligible movers)` for a nonempty mover cohort.
With some nonuniform predictions, a pooled Brier gain requires an accuracy
strictly above 5/8 on them. This is a scoring theorem, not a mechanism
verification or empirical result. There is no real geography mapping,
statistical inference from independent people, or regime causal comparison.

```sh
python -m validation.regime_landmark_destination.assay
```
