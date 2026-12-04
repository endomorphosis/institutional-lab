# Frozen experiment: vary admission without changing the population cap

The [shared-capacity experiment](REGIME_CAPACITY_EXIT_PROSPECTIVE_RESULTS.md)
changed admission, births and recruitment together. The earlier
[one-phase intervention](MIGRATION_CAPACITY_INTERVENTION.md) tested
admission but did not continue the varied branches. This design tests
a persistent [admission-only policy](MIGRATION_ADMISSION_ONLY_CEILING.md)
while holding physical capacity fixed. **This release freezes the
design; it neither executes nor reports any new panel outcomes.**

## Treatments and comparison

Use `AdmissionCeilingWorld` throughout. Hold physical capacity at **36**
in every arm. Cross a household admission ceiling of **32 or 36** with
household exit **off or on** across all three sites. Keep conflict off in
every arm and the prior predefined resource, demographic and governance
settings fixed. The policy is a veto after the native quote accepts;
it does not fund moving or impose eviction. A ceiling of 36 imposes no
additional admission constraint beyond physical capacity in this design.
Demographic rules stay fixed, but later demographics can still change
indirectly through different realized migration.

Use all six site placements of neo-monarchy, resident vote and
hereditary rule, both ecologies, and four seed values. Reading the first
four SHA-256 bytes as an unsigned big-endian integer for the ASCII prefix
`institutional-lab/admission-only-exit/v1:` followed by 0 through 3 gives
**2026277680, 1863523760, 2512114712, 3398000488**. These are distinct
and disjoint from the four pinned comparison seed lists; no broader
claim of historical seed disjointness. Run eight ticks, for **192
future worlds** in eight ecology–seed blocks of 24, not 192 independent
political systems. The completed shared-capacity experiment used different
seeds; comparing its estimates to this panel is not a paired
decomposition of the shared-capacity effect.

## Endpoints and scoring

The primary endpoint is cumulative final-observation meal units
per opening founder over eight ticks. At each origin count all ten
opening founders, even after migration or death, not entrants or births.
Recorded zero can be the engine's default if no meal was recorded for
an opening-alive person; absence in a later observation contributes zero
to the cumulative measure. Neither measures hunger or welfare.
Secondary endpoints are final survival and distinct native household
movers, separately per opening founder. One person may cross more than
once but counts once as a distinct mover.

For each comparator, calculate the change from ceiling 32 to 36 in
`(neo − comparator at exit on) − (neo − comparator at exit off)`.
Positive means widening increases the neo-relative response to enabling exit;
negative means it decreases it. No sign prediction. Keep arm levels,
both comparator contrasts, and all block scores. Pool using equal
block weights and the common opening-founder denominators
(480 pooled per origin/ceiling/exit arm, 240 per ecology).

Report world-level household commits, person crossings and actual
transport-food outflows. Keep physical `admission:capacity` separate
from policy `admission:policy_capacity`. They are rejection events,
not people, latent demand, or moves that would otherwise occur in
the full alternative trajectory. Soft-ceiling denials are only seen
after an accepted native quote. A ceiling could reduce rejection
events without increasing final moves or welfare.

## What a future execution must retain

- Use the canonical opening projection in the previous frozen design,
  with the explicit constructor assignment added as
  `configured_admission_ceiling`. Validate it, the exit setting, and
  site labels against the scheduled cell. Omit only that constructor
  assignment, config `exit_enabled` and each site's `regime` and
  `initial_regime`. Keep **physical capacity 36** in the projection.
  Require the same normalized hash and 30 ordered founder/site rows in
  all 24 cells of each block. The runner must use the declared seeds;
  a matching hash alone does not establish seed assignment or full-state
  identity.
- Retain per-tick founder meal/default/absence and survival projections,
  native movement journal in original order, and migration outflow
  increments. Journal tags must distinguish commits and both rejection
  reasons. Keep full commit household IDs, origin, destination and cost;
  keep policy denials' occupied/incoming/physical/soft counts. No inferred
  rows or synthetic IDs. Archive the design digest, key records, trace
  digests, and closing RNG digests. The scorer must reconcile movement
  with costs and founder outcomes from retained rows. Hashes bind bytes,
  not execution origin.
- Require no commits, capacity rejections of either kind, or migration
  outflow when exit is off. The same ecology/seed and site placement
  under exit off must match on retained tick projections and closing
  RNG across ceilings. At soft 36 no policy-cap denial may occur.
  These negative controls do not claim all internal state is equal.
  Common openings do not ensure aligned realized shocks after divergence.
- Before the one fresh execution, independently review the runner and
  pin its bytes. Do not replace, drop or reroll cells or change weights,
  endpoints or seed rules after outcomes are available. Replay from
  retained traces rather than launching new worlds to validate the score.
  Archive integrity and arithmetic checks must fail closed if evidence
  is incomplete or contradictory.

[Lean 4](../lean/AdmissionExitParity.lean) checks how matched exit-off
totals simplify the contrast and that a physical rejection cannot
also be a policy-only capacity veto in the same quote. It does not
prove exit-off parity in the engine, realized signs, or any behavior in
real jurisdictions. The ceilings and seeds are experimental settings,
not empirical estimates. There is no new simulation result or regime
ranking in this freeze.

```sh
python3 -m validation.regime_admission_exit_prospective.protocol --check
python3 -m unittest discover -s empirical/tests -p test_regime_admission_exit_prospective.py -v
```
