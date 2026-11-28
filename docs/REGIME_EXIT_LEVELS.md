# What changed when household exit was enabled?

The [balanced placement assay](REGIME_PLACEMENT_EXIT.md) reports that exit
flipped the average founder-meal gap between neo-monarchy and resident voting.
That is a **relative** result. The [paired levels report][levels] asks whether
both founding cohorts gained, one lost more than the other, or the average
conceals different results across the two ecologies.

The 96 retained runs form 48 off/on pairs matched by ecology, seed and
**ordered** regime placement. For each pair, follow the same founder identities
under exit off and on. A cohort is named by the regime at its opening site,
even if its members move. Per-pair means weight each ordered placement equally.
The whole-world fixed cohort includes all 30 founders, not people born during
the eight simulated ticks. Endpoint resident counts include births and use
location at the final tick rather than cohort of origin.

## Synthetic results

| Fixed founding cohort | Mean meal units, exit off | Exit on | On minus off |
| --- | ---: | ---: | ---: |
| Neo-monarchy origin (10 founders) | 136.02 | 136.23 | +0.21 |
| Resident-vote origin (10 founders) | 141.56 | 132.13 | −9.44 |
| Hereditary origin (10 founders) | 134.92 | 133.00 | −1.92 |
| All founders (30) | 412.50 | 401.35 | −11.15 |

Rounded levels are displayed separately from rounded changes; the report
retains exact fractions. The relative gain of +463/48 meal units is
`(+10/48) − (−453/48)`, primarily a resident-vote cohort loss, not a large
neo-monarchy gain. Neo-monarchy-origin founders gained 3.58 meal units per
cohort in abundant environments but lost 3.17 in constrained ones.
Across all founders, the paired total declined in 34 worlds and rose in 14,
with average changes of −1.92 abundant and −20.38 constrained.

Pooled surviving founders fell from 855 to 813 in the 48 worlds
(−0.875 per world); all-site endpoint residents fell from 1,545 to 1,232
(−6.52 per world). Neither outcome decomposes the meal change into a
mortality effect versus consumption while alive. The latter would require
time-at-risk accounting, not conditioning only on endpoint survivors.

## What the result does and does not say

This is a disaggregation of [the published simulation panel][source], not a
new simulation design, fitted model, policy ranking, or empirical result.
The gate changes all three sites at once. Initial assignment describes
origins, not exposure histories or the location of consumption. Founder
consumption is not a measure of births, all-person meals or general welfare.
The simulator uses continuous RNG streams; identical openings do not attach
identical subsequent draws to individual agents or events. Multiple placements
reuse the same seeds. Counts of positive and negative pairs are descriptive,
not independent trials or confidence intervals.

Lean proves the sum identity and a sufficient arithmetic condition for a
relative improvement to coexist with a falling total. Python reconciles both
treatment levels and changes exactly to the original contrast panel. A
separate SQL reviewer joins the same source by matched keys and independently
checks all 576 pair-by-metric-by-scope rows.

```sh
python -m validation.regime_exit_levels.assay
python -m validation.regime_exit_levels.independent_review
```

[source]: ../validation/regime_placement_exit/report.json
[levels]: ../validation/regime_exit_levels/report.json

The [meal-phase replay](REGIME_MEAL_EXPOSURE.md) separates reach of the
consumption phase from intake conditional on reaching it, without using
endpoint survival as a denominator.
