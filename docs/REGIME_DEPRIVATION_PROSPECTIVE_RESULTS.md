# Fresh-seed replication of the founder-harm comparison

This executes the [prospective protocol](REGIME_DEPRIVATION_PROSPECTIVE.md)
already published at `51b6f3756957c9a7556a107ff77d8101d87c26fd`.
The design, engine, endpoints, weights, exclusions and scoring are unchanged.
The panel consists of 192 eight-tick model worlds: the eight frozen seed
values in two ecologies, six placements, and both system-wide exit settings.
All 96 matched cells contribute. Each opening origin supplies 960 paired
founder exposures; there are eight seed values, not 192 independent draws.

## The pooled direction replicated against resident vote, not hereditary rule

The primary score gives deaths and two-adjacent-tick zero-intake streaks
equal weight. Rates below are neo-monarchy minus the named comparator in
exit-on minus exit-off changes.

| Comparator | Development primary | Fresh primary | Frozen decision | Fresh blocks negative / positive / tie |
|---|---:|---:|---|---:|
| Resident vote | −79/960 | −1/24 (−4.167 pp) | Direction retained | 12 / 3 / 1 |
| Hereditary | −1/320 | +1/384 (+0.260 pp) | Direction reversed | 10 / 6 / 0 |

Against hereditary, the fresh death component is −23/960 but the
streak component is +7/240. The primary is negative in abundant
worlds (−1/240) and positive in constrained worlds (+3/320). A
majority of blocks have a negative primary sign, but the equal-denominator
pooled average is positive: sign counts and average magnitudes are
different statistics. Against resident vote both components are
negative (death −3/80; streak −11/240) and both ecology means are
negative despite three contrary blocks. At the earlier hereditary
tie weight of 5/11, the new contrast is +53/10560; a development
tie is not a successful directional prediction.

A negative comparison means the exit-on minus exit-off change in modeled
harm is lower for neo-monarchy-origin founders than for the comparator.
It does not mean their exit-on harm is lower, that exit improves their
own absolute outcomes, or that a ruler's decision was isolated. The fixed
grid and the seed-by-ecology results are included in the exact score;
the pooled result does not erase ties or reversals. The score adds no
welfare judgment about death relative to repeated zero intake.

## Evidence and checks

The driver uses the pinned placement runner and meal-phase observer.
It checks world accounting, reconciles per-site founder meals and
survival, and requires the same opening digest and founder roster within
each ecology/seed block. The compact receipt retains opening founder IDs
and sites, matched arm keys, phase intake histories, closing founder
survival, native site totals, and native trace and closing RNG digests.
A missing meal phase is distinct from a reached phase with zero units.
Final closure death is a separate binary endpoint; death can reduce later
opportunities to record a streak, but does not erase an earlier streak.

The engine-free scorer reconstructs the paired matrices and feeds the
unchanged frozen scorer. Independent review reconstructs endpoints from
the retained receipts. The retained native digests are comparison
targets for deterministic replay, not a standalone proof that a supplied
receipt came from the simulator. An identical opening seed does not
guarantee matched person-level events after worlds diverge.

[Lean 4](../lean/FounderPhaseReceipt.lean) proves that treating a missing
phase as zero cannot remove a recorded streak, and checks a case where
that imputation (or dropping the scheduled gap) creates a streak. This is
a statement about the specified observation rule, not certification of
Python, the world traces, or any claim about actual nutrition.

**Empirical evidence added: none.** This is a prospective replication
within a stipulated simulator. The [USDA household-day benchmark](CPS_FSS_DAILY_BENCHMARK.md)
measures a different unit and time scale. These results do not measure
real-world deprivation, deprivation-attributable mortality, or the
relative performance of political regimes.

## Reproduce

The first command below re-scores the retained observations without
starting a world. The second explicitly replays the full frozen panel;
it will not overwrite an existing output.

```sh
python3 -m validation.regime_deprivation_prospective.execute score validation/regime_deprivation_prospective/execution_trace.json
python3 -m validation.regime_deprivation_prospective.execute execute --output /tmp/founder-harm-replay.json
```

[Retained observations](../validation/regime_deprivation_prospective/execution_trace.json) ·
[Exact score](../validation/regime_deprivation_prospective/execution_score.json)

A separate [post-hoc harm-order audit](REGIME_FOUNDER_HARM_ORDER.md)
tests whether the relative contrasts persist across monotone scores of
death and streak status. It leaves this frozen analysis unchanged.

The [post-hoc streak timing audit](REGIME_FOUNDER_STREAK_TIMING.md)
keeps the original eight-tick endpoint and checks how a separate
first-streak comparison changes across earlier scheduled cutoffs.

The [whole-seed leverage audit](REGIME_FOUNDER_SEED_LEVERAGE.md) removes
whole matched blocks post hoc to test how few seed omissions can reverse
each pooled contrast. The frozen panel and decision are unchanged.
