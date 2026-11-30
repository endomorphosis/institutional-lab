# Founder death and repeated zero intake under household exit

Meals summed across founders can conceal concentrated harm. The prior
[meal-phase replay](REGIME_MEAL_EXPOSURE.md) separates phase attendance from
intake. This extension follows the **same founder IDs** across the exit-off
and exit-on worlds to detect repeated zero intake and final survival jointly.

## Measurement

Replay 96 existing integrated-model cells (48 off/on pairs), matched by
environment, seed and ordered regime placement. Preserve the original
8 ticks and 30 founders per world. Each replay must match the prior
native fingerprint, moves, trace digest, policy/output counts and meal
exposure counts. No code path affecting resident actions is changed.
The same seed and starting identity do not force later random draws to
stay attached to each individual across treatment arms.

Record a streak if a founder reaches the meal phase and receives zero
units on two adjacent scheduled ticks at least once. A missing phase,
a tick after death, or positive consumption breaks a streak. A streak
observed before death remains observed. This is a synthetic severe-intake
indicator, not a nutritional threshold calibrated to people; death
has many modeled causes and need not come from lack of food. A person
who dies early has less opportunity to record a streak.

Classify every founder in each arm as alive or dead by the final tick,
with or without a recorded streak. Tabulate the complete paired matrix
of four statuses. Keep the starting regime label even after a move.
Do not count births; do not treat survivors in one arm as the same
population as survivors in the other. The both-survive subset is reported
separately as a selected, paired-model diagnostic.

## Synthetic results

Counts are exit on minus off, at fixed founder denominators.

| Starting cohort | Founders across pairs | Deaths | Streaks | Either death or streak |
| --- | ---: | ---: | ---: | ---: |
| Neo-monarchy | 480 | −4 | +22 | +13 |
| Resident vote | 480 | +32 | +65 | +53 |
| Hereditary | 480 | +14 | +7 | +8 |
| All founders | 1,440 | +42 | +94 | +74 |

Neo-monarchy-origin founders had slightly fewer deaths and slightly more
meal units in aggregate under exit, but more repeat zero-intake streaks.
Of its 480 paired founder records, 86 worsened on at least one endpoint
without improving on the other, 75 improved without worsening, six moved
in opposite directions, and 313 were unchanged. Among the 233 founding
records surviving in both model arms, 26 recorded streaks without exit
versus 38 with exit. The latter is not an effect estimated for all founders.

Ecology matters: all 720 abundant founder records together show six fewer
deaths but six more streaks, while constrained records show 48 more
deaths and 88 more streaks. Under any nonnegative additive weighting of
death and streak with weights summing to one, constrained pooled harm
rises in this panel. For the pooled neo-monarchy-origin cohort alone,
the weighted sign changes at death weight 11/13. This is a sensitivity
analysis, not a recommended value judgment. The separate, equally
transparent "either" rule counts someone with both outcomes only once.

**Lean 4** proves the change identity for the union and the nonnegative
weighted-loss criterion under a fixed positive integer share scale.
It does not certify the simulation code, identify the causes of death,
or prove which endpoints should get weight.

**Scope:** A system-wide exit toggle is not a single site's intervention.
The cells reuse four seeds within each ecology, so repeated records are
not independent trials. This is a re-analysis of a short synthetic panel,
not an empirical calibration, a general welfare ranking, or evidence
for or against a real-world regime. No simulator defaults changed.

Reproduce:

    python3 -m validation.regime_founder_deprivation.assay

The [CPS food-security adjacency audit](CPS_FSS_ADJACENCY.md) shows why a
survey count of shortfall days is not a calibration of this streak measure.

The [ecology and endpoint weighting assay](REGIME_DEPRIVATION_ROBUSTNESS.md)
reuses these paired matrices to bound separate neo-monarchy-origin contrasts
against resident vote and hereditary rule across explicitly varied weights.
