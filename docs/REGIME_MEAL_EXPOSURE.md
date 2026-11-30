# Founder meals: reaching the meal phase versus intake

The [earlier paired levels](REGIME_EXIT_LEVELS.md) separate the founder-meal
gap reversal from the drop in total founder meals. This replay asks a different
question: do founders reach fewer meal phases, consume less when they reach a
phase, or both? Merely conditioning on survivors at the final tick would omit
meals eaten before death and classify people by a future outcome.

The assay replays all 96 published balanced-placement cells using the existing
[meal-phase observer](MEAL_PHASE_OBSERVER.md). Each replay must match the frozen
cell in opening and endpoint RNG fingerprints, native traces, movements,
outcomes and policy counts. There is no change to engine defaults, treatments,
rule coefficients or RNG protocol. The only added outputs are observations.

## Phase and denominators

For each founder, each of the eight scheduled ticks is exactly one of:

1. Not alive at tick opening.
2. Alive at tick opening but absent at the consumption phase.
3. At the consumption phase, with recorded consumption of 0, 1 or 2 units.

A zero-unit participant is distinct from an absent participant. Anyone who
eats and then dies during the inherited mortality loop still contributes their
meal and phase attendance. Post-move locations and end-of-window survival are
not used to classify attendance. Founders are labeled by their initial site
regime, not by the regime where they eat; people born during the runs are
excluded. All 96 native cells have the same fixed opening cohort per site size.

For each ecology and origin cohort, let `N` be the count of reached
person-ticks and `r` be total meal units divided by `N`, pooled within each
arm. The total change in meal units exactly equals a reach term
`(N_on − N_off) × (r_on + r_off)/2` plus an intake term
`(r_on − r_off) × (N_on + N_off)/2`. This is the average of changing the two
inputs in either order. For readability the report divides these changes by
the number of worlds per arm. Rates are exposure-weighted within arms. If
either arm reaches no phases, total change is still defined and both
decomposition terms are null; the report does not invent intake rates.

## Synthetic result

| Origin cohort | Total per-world change | Reach term | Intake term |
| --- | ---: | ---: | ---: |
| Neo-monarchy (10 founders) | +0.21 | −0.15 | +0.35 |
| Resident vote (10 founders) | −9.44 | −2.73 | −6.70 |
| Hereditary (10 founders) | −1.92 | −2.32 | +0.40 |
| All founders (30) | −11.15 | −5.19 | −5.95 |

Rounded numbers may not add. The all-founder factor terms are computed directly
from pooled rates and counts, not by adding the separately decomposed role
terms. In the pooled panel 143 fewer founder person-ticks reached the
consumption phase: 123 of the difference came from fewer living at opening,
and 20 from more opening people not reaching meals. This is a comparison of
counts, not 143 unique people or necessarily 123 additional deaths.
Resident-vote founders' loss is larger on the intake margin than the reach
margin. Ecology matters: the pooled all-founder intake term is slightly positive
in abundant runs (+0.80) but strongly negative in constrained runs (−13.07).

## Verification and limits

The [retained report](../validation/regime_meal_exposure/report.json) carries
exact results for each cell and pooled group. A separate SQLite reviewer checks
23,040 fixed-founder person-ticks, treats absence as null and on-phase zero as
zero, and reconstructs each decomposition by averaging the two sequential
paths. Lean proves the nested-count partition and common-denominator
integer expansion, not the instrumentation or the simulated outcomes.

The reach term is not a causal mortality effect; the intake term compares
different selected sets of people who reached meals. Neither identifies what
would happen under a policy that changed only survival or only intake.
Both derive from the same short synthetic panel with repeating seeds; there
is no new empirical calibration, real-world regime ranking, or welfare claim.

```sh
python -m validation.regime_meal_exposure.assay
set -o pipefail
python -m validation.regime_meal_exposure.assay --with-trace \
  | python -m validation.regime_meal_exposure.independent_review
```

The [paired founder deprivation replay](REGIME_FOUNDER_DEPRIVATION.md) keeps
individual streaks of zero intake and endpoint survival separate.
