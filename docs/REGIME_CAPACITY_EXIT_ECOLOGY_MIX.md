# Capacity-and-exit results under different ecology mixes

The [frozen panel](REGIME_CAPACITY_EXIT_PROSPECTIVE_RESULTS.md) compared
two population caps (32 and 36), two ecologies, and exit on and off. Its
equal-weight results average the abundant and constrained ecologies.
This retrospective sensitivity check asks which directions would change
if that mix were different, without rerunning any world.

Give weight (w) to the constrained ecology and (1-w) to the abundant
ecology. Apply the **same weights** to every capacity, exit arm,
endpoint and comparator, keeping the within-ecology placement and seed
weights fixed. Each ecology has 240 opening founders per origin in
each capacity/exit arm. These weights are scenarios, not estimated
frequencies or regime-specific assignments.

## Model results

The table measures *cap moderation*: the cap-36 minus cap-32 difference
in neo-monarchy's **relative exit effect**. A relative exit effect is
neo-monarchy's exit-on minus exit-off change less the same change for
the comparator. Outcomes are per opening founder.

| Comparator | Endpoint | Abundant | Constrained | Positive when |
| --- | --- | ---: | ---: | --- |
| Resident vote | Meal units | −1/20 | +1/48 | (w > 12/17) |
| Resident vote | Survival | −1/30 | 0 | Never; ties at (w=1) |
| Resident vote | Distinct movers | +1/60 | +1/120 | All weights |
| Hereditary | Meal units | −13/240 | +1/15 | (w > 13/29) |
| Hereditary | Survival | −1/48 | +1/240 | (w > 5/6) |
| Hereditary | Distinct movers | +1/40 | +1/80 | All weights |

Above a constrained share of **12/17 (70.6%)**, the meal moderation is
positive against both comparators. But **no mix makes all six contrasts
strictly positive**: vote-relative survival moderation is negative
until it ties in the entirely constrained scenario. That endpoint is
the only mix where all six are nonnegative. A larger relative mover
effect is not necessarily beneficial.

The signs of the **underlying primary relative exit effects at each
cap** never change across mixes: positive against resident vote and
negative against hereditary rule. And neo-monarchy's **own exit-on
meal average** falls when the cap increases in both ecologies
(−1/240 abundant; −23/120 constrained). Positive moderation relative
to a comparator therefore does not imply an absolute improvement.

## Formal result and limits

[Lean 4](../lean/EcologyMixModeration.lean) proves the two meal
thresholds and the vote-relative survival boundary for the supplied
integer-scaled endpoint values. It also proves that an outcome negative
at both endpoints stays negative under common mixing. It does not
verify the engine, infer outcomes, or estimate ecology frequencies.

This is an arithmetic sensitivity analysis on the same 192 synthetic
worlds and four reused seeds. It is not a new experiment, baseline
calibration, statistical confidence statement, or empirical assessment
of Yarvin's thesis. The founder-meal, movement and capacity limits in
the [original report](REGIME_CAPACITY_EXIT_PROSPECTIVE_RESULTS.md#evidence-and-limits)
still apply. The score's exact [sign partition](../validation/regime_capacity_exit_prospective/ecology_mix_report.json)
includes the tie points separately from the open intervals.

```sh
python3 -m validation.regime_capacity_exit_prospective.ecology_mix
python3 -m unittest discover -s empirical/tests -p test_regime_capacity_exit_ecology_mix.py -v
```
