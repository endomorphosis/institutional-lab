# First-crossing forecasts from pre-queue risk sets

The earlier destination test scored founders selected by a later move and
survival. This one enrolls living opening founders who have never crossed,
before the migration queue at fixed tick 2 or tick 3. It does not enroll
nonfounders, dead people, or returnees. People who are still eligible at both
landmarks can contribute twice; these are person-landmark exposures, not
independent subjects.

Follow each cohort through its own tick and the next tick, a common
two-phase window. Score the **first committed crossing** to the lower or
higher numbered alternative site, death before crossing, or surviving
without crossing. Mortality runs before the migration queue each tick;
landmark members have already survived that tick's mortality. The second
tick makes death before crossing a real competing outcome. If a crossing
precedes death it remains a crossing outcome. No future information is used
to choose the cohort or issue predictions.

Four predictors differ only in how they split the same 1/4 total crossing
mass between the two destinations: neutral 50/50; frozen tick-1
admission-screened direction; refreshed net benefit alone; and refreshed net
benefit with the current-funded admission quote. At a forecast time, use a
75/25 preference for a unique highest eligible positive margin; otherwise
fall back to 50/50. An absent first-phase household also falls back to 50/50
for frozen. Quotes are observed without changing the queue and
are not permits or guarantees. Every forecast assigns 1/8 to death and 5/8
to surviving without crossing. These common illustrative masses are not
estimated hazards, and we do not claim hazard calibration. Sharing them
isolates differences in distributing the directional probability mass.

The primary report is full four-class Brier at each landmark. A secondary
score among observed crossers measures only direction, and cannot substitute
for the primary denominator. Lean proves fixed-scale one-hot differences:
relative to neutral, a tilted hit contributes −15/128, a tilted miss
+17/128, and a tilted noncross (death or survival) +1/128. Abstaining
contributes zero. Thus strong direction-only performance may still fail to
improve the score for the whole risk set. The proof does not establish
observed counts, model fidelity, or any causal effect of a regime.

## Synthetic result

| Forecast | Tick 2 four-class Brier | Tick 3 four-class Brier |
|---|---:|---:|
| Neutral direction | 0.40648 | 0.30452 |
| Frozen tick-1 screened direction | 0.40574 | 0.30484 |
| Refreshed benefit only | 0.39814 | 0.29772 |
| Refreshed benefit and admission quote | 0.39082 | 0.29515 |

Tick 2 enrolled 548 founder exposures: 119 first crossings, one death
before crossing, and 428 alive without crossing. Tick 3 enrolled 470:
50 first crossings, five deaths before crossing, and 415 alive without
crossing. The refreshed screen beat neutral at both landmarks in all four
seed blocks. Among observed crossers, it tilted correctly 74 and 39 times,
respectively, and did not tilt incorrectly; the remaining 45 and 11 got
neutral direction. It also tilted on 12 and 21 noncrossing exposures, an
explicit cost to the full score. Do not compare absolute losses across
landmarks as if they were the same population: crossing incidence fell from
about 22% to 11%, while the assumed total crossing mass stayed at 25%.
The results support refreshed direction inside this simulator; neither
crossing nor death probabilities were trained or validated.

The design uses the next four disjoint seeds 896–899, two environments,
all six placements and exit enabled, for 48 worlds. The observer's full
placement replay (including trace and closing RNG fingerprints) must
match an uninstrumented run. Exact scores and outcome counts are kept
across environments, seeds and each world. This is synthetic model
verification, not empirical human evidence or a verdict on neomonarchy.

```sh
python -m validation.regime_migration_risk_set.assay
```


The [joint risk-mass replay](REGIME_RISK_MASS.md) measures how fitting the
total competing-outcome probabilities changes held-seed four-class scores.
