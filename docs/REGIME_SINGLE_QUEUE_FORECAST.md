# Held-out first-crossing forecasts for a single queue

The prior timing audit found that most two-queue crossings among founders
with a screened destination happened immediately. Test whether updating the
screen rather than carrying it forward improves an actual one-queue forecast.

- **Development:** archive of seeds 904–907 from the
  [timing audit](REGIME_CROSSING_TIMING.md); do not rerun or refit them.
  The freeze binds the report and placement design by SHA-256 and commits the
  training counts, add-one formula, evaluation seeds, and primary contrast.
- **Evaluation:** seeds 908–911, both pinned environments, six placements,
  48 exit-enabled worlds. At each pre-queue snapshot include living opening
  founders who have never crossed. The event is a first cross in that queue.
- **Primary contrast:** at queue 3, compare the unique highest eligible
  positive-benefit screen read just before queue 3 with the queue-2 screen
  carried forward. Both forecasts target the same linked queue-3 risk set.
  A founder who crossed or died before reaching that set is not a queue-3
  nonevent. The fresh quote is available before queue 3, not before queue 2.
- **Diagnostics:** a common queue-specific rate and the queue-2 fresh-screen
  comparison, with seed and environment splits. The unchanged two-queue
  forecast is scored separately at its own horizon. No queue-4-only forecast
  is fit; development had just three such crossings, all in one seed.

Each bin uses (training crossings + 1) / (training exposures + 2). The
report scores the binary Brier loss (p − y)² per exposure, pooling counts
before dividing, with exact rational arithmetic. It also reports predicted
and observed means; lower Brier does not imply calibrated probabilities.
Unscorable empty cohorts are null. Repeated exposures within seeds and across
placements and queues are not independent replications.

## Synthetic held-out results

| Queue | Crossings / exposures | Baseline Brier | Stale screen Brier | Current screen Brier | Mean forecast with current screen |
|---|---:|---:|---:|---:|---:|
| 2 | 60 / 592 (10.14%) | 0.09112 | not tested | 0.04047 | 10.75% |
| 3 | 33 / 530 (6.23%) | 0.05997 | 0.06128 | 0.03508 | 2.92% |

At queue 3, 30 of 33 crossings had a current screened destination; none of
the 33 had one in the preceding queue. The current screen beat the stale
screen and the baseline in both environments and in three of four seeds.
It lost both contrasts on seed 909, where only one founder crossed and
that founder was screened off. Seed 910 supplied about 74% of the pooled
reduction in total loss versus the stale screen. At queue 2 the current
screen beat the baseline in all four seeds. The queue-3 forecast still
underpredicted, even though the score improved.

The unchanged two-queue screen also beat the unchanged two-queue
baseline (0.09859 vs 0.13615 at queue 2; 0.03646 vs 0.06936 at queue 3).
These scores predict different events from the one-queue results and are
not direct comparisons across horizons.

## Evidence boundary

Lean's existing `CrossingIncidence` and `QueueTiming` modules establish
the grouped loss identity, smoothing bounds, and conditional cohort
arithmetic. They do not verify Python, the simulator's chronology, or its
predictive validity. The observations here are simulated, not empirical.
The comparison tests forecast information, not the causal effect of opening
exit, changing a quote, or adopting a governance regime. The screen shares
inputs with the mechanism producing the crossing; in-world forecasting skill
does not establish transfer to real migration. Use this as a diagnostic of
exit behavior, not as evidence for or against Yarvin's regime ranking.

```sh
python -m validation.regime_single_queue_forecast.assay
```
