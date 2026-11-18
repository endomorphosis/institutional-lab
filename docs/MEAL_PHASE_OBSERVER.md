# Observe the consumption phase instead of inferring its label

The boundary audit established that opening and closing institutional labels can
differ. This addition directly measures the label at entry to the engine's
consumption loop. It does not assume that either boundary label is a valid
substitute, and it does not change the dynamics or default paired output.

Run `python3 -m institutional_lab.exit_meal_phase_assay` to reproduce
`validation/exit_meal_phase/report.json`. The48 worlds match the preceding
boundary audit: two environments, seeds0/1, six initial placements,12 ticks and
continuous randomization. `run_pair(..., track_meal_phase=True)` opts into a
read-only instrumented subclass of the integrated world.

## Exact hook timing

The observer snapshots living people's site and current constitutional label
immediately after dependent care. The next inherited loop consumes food, updates
nutrition, ages people and applies mortality; no constitutional change occurs
between that snapshot and those consumption operations. At entry to
`_pair_and_reproduce`, before births and later politics, the observer records the
actual nutrition value and whether the person survived that mortality loop.
Calling the inherited methods in their original order preserves dynamics.

The audit joins these phase rows to opening-alive completed nutrition rows and
closing boundary labels. Phase IDs must be a unique subset of the opening roster,
and recorded consumption must agree exactly. An opening person who never reached
the meal loop has no meal label: the audit requires zero consumption and death by
closing rather than fabricating an institutional exposure. Death during the meal
mortality loop still retains its phase label and realized meal. Same-tick newborns
are absent from the opening nutrition cohort. Invalid records fail atomically.

Cells cross opening, meal-phase and closing labels/sites, with founder/entrant
status, person-tick counts and meals. Raw phase-row hashes accompany aggregate
cells. Phase labels are recorded, not reconstructed from final resident lists.

## Retained findings

Sums over24 runs per exit setting:

| Measurement | Exit disabled | Exit enabled |
|---|---:|---:|
| Opening person-tick rows |11,267|10,740|
| Did not reach consumption phase |27|14|
| Recorded meals |16,941|15,946|
| Opening label differs from observed meal label: rows |0|0|
| Closing label differs from observed meal label: rows |1,061|1,094|
| Meals on closing/meal-label mismatch rows |2,022|2,088|

Opening labels happen to match the observed consumption labels on every reached
meal row in this retained configuration. That is a verified property of these
runs, not a rule imposed on future scenarios. Closing labels do not generally
match. The enabled boundary audit had1,096 opening/closing label mismatches;
this phase audit counts1,094 reached-meal mismatches because two such rows never
reached consumption. Their missing phase labels must not be silently imputed.

## What this supports, and what it does not

This supplies a phase-specific measurement contract useful before comparing
institutional outcomes. It does **not** establish that the phase's constitution
caused a meal. Food may come from earlier production, personal holdings, care or
transfers, under earlier rules. A phase snapshot is not total institutional
exposure, a time duration, a policy treatment assignment or a full food-source
attribution. Migration, survival and political changes remain endogenous.

The report is synthetic, not an empirical institutional outcome dataset.
Repeated runs/person-ticks are not independent observations. No welfare ranking,
causal institutional effect, genetic fitness or ESS is established. The observer
contains no fitted behavior and changes no production, governance, death, birth,
movement or RNG rule.

## Verification

Tests cover three distinct labels, missing consumption phases, death-tick
inclusion, invalid/mismatched rows with atomic failure, default-path parity under
continuous and keyed RNG, simultaneous boundary auditing and full reproduction.
Independent review checks the inherited method order, reconstructs phase labels
from uninstrumented engine execution and verifies prior observation hashes and
outcomes. Ordinary conservation checks remain active. This is tested event
instrumentation, not a formal refinement proof.
