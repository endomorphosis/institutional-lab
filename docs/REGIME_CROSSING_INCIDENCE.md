# Frozen forecasts of first crossing from pre-queue observations

The preceding risk-set experiment fixed the likelihood of a move and tested
destination direction. This study asks a different question: does a unique
admission-screened preference predict whether a simulated founder crosses at
all over the next two migration phases? Enroll all living opening founders
who have never crossed at fixed pre-queue ticks 2 and 3. Keep deaths before
crossing and surviving noncrossers in the denominator. A person can be
eligible at both landmarks, so exposures are not independent.

Use only the published 896–899 risk-set replay for development. All three
forecasts fit separately by landmark, pooling both environments and all
placements:

- **Landmark only:** one rate per tick.
- **Benefit split:** separate rates depending on whether the unscreened
  forecast gave an actual unique highest positive net-benefit choice.
- **Screened split:** same split after requiring the pre-queue current-funded
  admission quote. Missing or tied choices and no eligible positive choice
  are in the no-preference bin.

Every rate uses the same exact add-one estimator (crossings + 1) divided by
(exposures + 2). The code pins the source report, checks all expected worlds,
and checks all fitted rates against the fixed fractions before generating
any target result. This is a replayable internal freeze, not an external
preregistration. The candidate feature was selected retrospectively on
development. No rate, split, smoothing or seed is selected using this
target's outcomes. The next four seeds 900–903 are disjoint from the
development panel, not necessarily all other uses of the simulator.

| Landmark | Pooled | Benefit off | Benefit on | Screened off | Screened on |
|---|---:|---:|---:|---:|---:|
| 2 | 12/55 | 33/383 | 88/169 | 23/232 | 75/88 |
| 3 | 51/472 | 3/61 | 37/169 | 3/103 | 20/31 |

Test on all six placements per seed and environment, 48 exit-on worlds,
with the same simulation settings and observation timing. Report exact
one-coordinate binary Brier, observed exposure/crossing counts in both
forecast bins, mean predictions, deaths, and all seed/environment splits.
The binary score counts surviving without crossing and death before
crossing alike as no event, but the report preserves these outcome counts.
Binary Brier is not the previous four-class score or a conditional destination
score. Histories are checked against uninstrumented traces and closing RNG
digests.

## Fresh-seed result

| Forecast | Tick 2 binary Brier | Tick 3 binary Brier |
|---|---:|---:|
| Landmark only | 0.11625 | 0.02875 |
| Benefit split | 0.12716 | 0.03261 |
| Screened split | 0.07930 | 0.01845 |

Screening beat the other candidates on seven of eight seed-by-landmark
blocks. Seed 901 at tick 2 was the exception: it beat neither comparator.
The development-only benefit split also underperformed the landmark-only
forecast on both pooled fresh landmarks.

The screened forecast was better in Brier loss but still overpredicted
move incidence. At tick 2 it predicted 23.2% on average versus 76/624
(12.2%) observed; at tick 3 it predicted 3.8% versus 12/551 (2.2%).
In the preferred bin the fixed rates were 85.2% versus 64/110 (58.2%) at
tick 2 and 64.5% versus 4/8 (50.0%) at tick 3. The latter bin is small.
Four and five exposures ended in death before crossing, respectively;
we did not fit a death model. These are descriptive differences across
four synthetic seed blocks, not confidence intervals or a reliability
claim for new settings.

The admission screen reads internal model state and overlaps the engine
logic it predicts. It is not proof of a causal effect, an externally
calibrated real-world migration or death hazard, or a measurement of one
regime's merits. Lean checks exact loss aggregation and interior smoothing
only, not these predictive results or their transfer beyond this design.

```sh
python -m validation.regime_crossing_incidence.assay
```
