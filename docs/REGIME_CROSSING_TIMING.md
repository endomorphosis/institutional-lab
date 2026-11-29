# Crossing timing and preference between adjacent queues

The frozen crossing-incidence model estimates a two-queue event. It does not
say whether the crossing happens in the immediate queue, or whether the
opening admission quote continues to be informative at the following queue.
Audit that distinction on the next fixed fresh seeds 904–907 (both environments,
all six regime placements, 48 exit-enabled worlds); do not refit any forecast.

For each tick-2 and tick-3 pre-queue landmark, enroll the same living opening
founders who have never crossed. Count a first crossing in the current queue,
a death before the next queue among those who did not cross, or linked risk
at the next pre-queue snapshot. Within that linked set compare the same
founder's screened preference (unique highest eligible positive benefit) at
the two snapshots and tabulate next-queue first crossing or living without a
crossing. Missing, tied or no eligible positive choices remain off. A crossing
in the current queue stays classified as a crossing even if the founder
dies later. Death after a pre-queue snapshot but before that tick's close
would invalidate the current ordering contract; the observer fails closed.
Use the observed living roster, not just provisional score rows.

Reconcile every world and landmark after collapsing the timing to the
original two-queue frame, including both screened bins and both competing
noncross outcomes. In each world, the next-queue risk/cross counts collapsed
by refreshed preference from tick 2 must equal the tick-3 current-queue counts.
The underlying path, trace and closing RNG fingerprints must match an
uninstrumented replay. Reports include all seeds and environments, the
unchanged frozen binary forecasts at their original horizon, and both the
initial and remaining denominators. No current- or next-queue forecast is
fit. The refreshed preference at t+1 was not available to the frozen t
forecast; its relationship to the following outcome is descriptive.

## Synthetic result

| Landmark and opening preference | Exposed | Current-queue crossing | Death before next queue | Still at risk at next queue | Next-queue crossing |
|---|---:|---:|---:|---:|---:|
| Tick 2 off | 559 | 8 | 4 | 547 | 9 |
| Tick 2 on | 81 | 52 | 0 | 29 | 3 |
| Tick 3 off | 537 | 0 | 2 | 535 | 2 |
| Tick 3 on | 39 | 12 | 0 | 27 | 1 |

Among people with a screened preference at the original landmark, 64 of
68 two-queue crossings happened immediately. Of the 15 next-queue crossings
across both landmarks, 11 began with no preference and gained one; three
retained a preference, and one lost it. This is consistent with the quote
reflecting near-term conditions, but sparse later events do not establish
how long a quote is valid or how to recalibrate the forecast.

With the original two-queue window unchanged, the frozen screened binary
Brier scores were 0.06126 and 0.02569 versus 0.11101 and 0.03209 for the
landmark-only baseline. Nevertheless, it predicted mean crossing incidences
of 19.45% and 7.08%, above the observed 72/640 (11.25%) and 15/576 (2.60%).
No model parameters were updated. The two landmarks overlap in membership
and should not be treated as independent samples.

Lean proves the conditional integer cohort partition and bounds on the
second-queue denominator. It does not prove the simulator's ordering or
the observed counts. This is synthetic evidence about simulator timing,
not a new measure of real migration, a causal mechanism test, or a
comparison of regime merits.

```sh
python -m validation.regime_crossing_timing.assay
```
