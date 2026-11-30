# Held-seed scoring of crossing and competing-outcome probabilities

The [pre-queue risk set benchmark](REGIME_MIGRATION_RISK_SET.md) tests
whether an admission quote improves direction while holding crossing,
death-before-crossing, and staying probabilities fixed. That design
deliberately does not predict how often formal exit becomes a committed
crossing. This follow-up tests basic joint probability baselines using retained aggregate
counts, both on the original risk sets and on two already-published panels.

The development observations are 1,018 founder-landmark exposures from 48 retained
worlds, two landmarks and 169 first crossings. The two-tick label is
either of two first-crossing directions, death before crossing, or
survival without crossing. A founder can contribute more than once.
Use four development folds, holding out an entire seed across ecologies,
placements, and landmarks. Estimate the three total masses from the other
three seeds only, with one added count per category:

- Fixed: the original stipulated 1/4 crossing, 1/8 death, 5/8 survival.
- Pooled: one mass vector across ecologies and landmarks.
- By landmark: one vector for each forecast tick.
- By ecology and landmark: separate vectors for each pair.

Assign the predicted crossing mass 50/50 to the two directions as
the neutral comparison. The existing refreshed quote rule splits it
75/25 toward the selected direction and remains neutral on an
abstention. Only the crossing directions differ within a mass basis.
Score the same held risk exposures with the full four-class sum of
squared errors. Retain separate ordinary binary Brier scores for the
occurrence of any crossing and of death before crossing. The latter
is sparse, with only six recorded events. Report exposure-pooled,
equal-seed, individual fold, and fold-by-context scores.

| Total masses | Neutral direction, four-class | Refreshed direction, four-class |
| --- | ---: | ---: |
| Fixed | 0.35941 | 0.34665 |
| Pooled | 0.30501 | 0.29647 |
| By landmark | 0.30118 | 0.29202 |
| By ecology and landmark | 0.30083 | 0.29146 |

These are lower-is-better exposure-pooled development scores from a
retrospective synthetic evaluation. Directional screening beats its neutral comparison
in every held-seed aggregate under every mass basis. Learning masses
beats the stipulated baseline on three of four seed blocks with refreshed
direction; on seed 898 the fixed baseline scores 0.44555, better than
0.45391 for the ecology-and-landmark fit. The added ecology split
improves the aggregate only slightly and loses to the landmark-only fit
on seed 899. This is not evidence for a general best stratification.
The crossing-only Brier for the ecology-and-landmark fit is 0.13766
versus 0.14551 fixed. The low death-specific losses are not proof that
rare deaths can be predicted well.

## Two disjoint retained panels

Refit only on the four development seeds 896–899, then evaluate the
joint forecast on previously published [incidence](REGIME_CROSSING_INCIDENCE.md)
and [two-queue timing](REGIME_CROSSING_TIMING.md) counts. The targets do
not update any predictor. This is an additional outcome scoring of
already available simulations, not a prospectively locked experiment
or proof of calibration. The earlier incidence study separately used
the screened preference to predict crossing *occurrence*. Here the
quote only allocates a fixed or fitted total crossing mass between
directions, so the scores do not evaluate its separate incidence model.

| Refreshed direction, four-class | Seeds 900–903 (1,175 exposures) | Seeds 904–907 (1,216 exposures) |
| --- | ---: | ---: |
| Fixed | 0.26445 | 0.25899 |
| Pooled | 0.16397 | 0.15493 |
| By landmark | 0.15959 | 0.15146 |
| By ecology and landmark | 0.16047 | 0.15336 |

The extra ecology split, best at pooled development loss, loses to
landmark-only in both retained target panels. The landmark-only joint
forecast has lower loss with screened than neutral direction in seven
of eight target seed blocks; seed 903 reverses narrowly. All scores
reuse founders or environments, so the block differences are
descriptive and not independent replications of human behavior.

Given crossing mass `c`, an active directional tilt incurs a squared
norm increase of `c²/8`. A correct tilt subtracts `c/2`, an incorrect
tilt adds it, and a noncrossing outcome does neither. This makes the
score difference recoverable from retained hit/miss/noncross counts
without inventing hidden individual placements or events. Lean 4 proves
these one-hot differences with the common integer denominator cleared,
not the case counts, model fit, split implementation, or external validity.

No new worlds or regime treatment changes are made. These are outcome
probabilities for a short conditional window, not per-tick hazards, a
calibrated forecast of real exits, or a comparison of regime welfare.
The prior was deliberately stipulated, not a competitive fitted model;
use the learned pooled benchmark as a stronger baseline for future
simulator scoring. Real-world calibration would need matching risk
sets and timings, consistently measured admission and crossing, and
a separately verified observation map.

    python3 -m validation.regime_risk_mass.assay
