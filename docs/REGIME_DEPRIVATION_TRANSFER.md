# Does the founder-harm weighting crossover transfer across seed blocks?

The [prior weight assay](REGIME_DEPRIVATION_ROBUSTNESS.md) found that
dropping a seed from each ecology preserved the two-endpoint sign pattern
in the **remaining** data. That is a stability check, not a test on the
omitted blocks. This assay fits the direction on the remaining blocks
and checks it against the omitted blocks, using the same pinned founder
matrices. No worlds are rerun.

Each split holds out one abundant and one constrained seed, with all six
placements per held seed. Train on the other three seeds per ecology.
There are 16 paired omissions (all four abundant by four constrained),
with 360 training and 120 held-out founder exposures per opening origin
in each split. Each arm uses equal ecology weights and the same
death-weight scale: death gets weight q; a two-adjacent-tick zero-intake
streak gets 1−q. These are scores on event rates, not probabilities of
either outcome. A negative contrast means the exit-on minus exit-off
harm change was lower for neo-monarchy-origin founders than for that
comparator, not that opening exit reduced their harm.

For each comparator and split we check the sign of the two affine scores
on the points and open intervals formed by their ties and 0/1. A
strict reversal is positive versus negative; ties do not count as
reversals or as strict agreement. Report exact lengths in weight space,
not frequencies, statistical error rates, or probabilities of moral
preferences. A weight producing a fitted tie need not produce a
held-out tie.

## Model results

| Comparator | Training signs across q | Held-out signs across q | Splits with a strict reversal on some interval |
|---|---|---|---:|
| Resident vote | Negative throughout in all 16 | 13 negative throughout, 3 switch from positive to negative | 3/16 |
| Hereditary | Switch from positive to negative in all 16 | 7 interior switches, 4 positive throughout, 3 negative throughout, 2 tie at zero then negative | 16/16 |

Against hereditary, fitted ties span 3/25 to 2/3. The strict reversal
length ranges from 3/50 to 22/25 of the unit weight interval. At equal
death and streak weights, 13 splits strictly reverse against hereditary
with the other three tied in one arm; all 16 agree
strictly against resident vote. Against resident vote the three reversal
intervals start at zero (inclusive) and end before half weight (their
upper endpoints are excluded). These are consequences of the matched
panel, not validated decision weights. A fitted sign pattern can be
stable after dropping blocks and still fail on those blocks.

## What Lean verifies, and what it does not

[Lean 4](../lean/DeprivationWeightTransfer.lean) proves how a scaled
integer blend shifts with weight, the sign on either side of a tie for
a strictly decreasing blend, and strict opposition exactly between the
two tie weights for two such blends. Regression examples instantiate
one split. This does not certify the Python reader, the simulator, or
the appropriateness of blending the endpoints. Python uses exact
rational arithmetic and also handles constant, increasing, and
boundary-tie scores.

**Empirical evidence added: none.** These are retrospective synthetic
holdouts, not new seeds or an external validation. Seeds recur across
splits and sometimes across ecologies; 16 splits are not 16 independent
experiments. The global exit toggle is not a one-ruler intervention.
Opening origin is not destination; death may preclude recording an
intake streak. The short synthetic horizons and uncalibrated severity
measure rule out a welfare or regime ranking. A next prospective test
should freeze the weights or weight grid and the sign estimand before
generating a new seed panel, and should separately validate the intake
measure against suitable observations.

Reproduce: `python3 -m validation.regime_deprivation_transfer.assay`.
[Exact report](../validation/regime_deprivation_transfer/report.json).

The [prospective replication protocol](REGIME_DEPRIVATION_PROSPECTIVE.md)
fixes the fresh seed list and comparison rule before scoring another panel.
