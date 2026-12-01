# How much time remains for a leader already in office?

The [entry-clock benchmark](ARCHIGOS_JOINT_TRAJECTORIES.md) follows spells
from their start. A political simulator also needs to update its forecast
for an incumbent still in control. This benchmark asks: **among spells still
active at the first anniversary, what is their status by the fifth?** It is
conditional on the current spell, not on the leader ever returning to office.

## Historical comparison

Use the exact pinned aggregate trajectory report from the author-hosted
[Archigos 4.1 release](https://rochester.edu/college/faculty/hgoemans/data.htm).
Reuse its five competing outcomes and inclusive anniversary conventions.
A documented terminal exit on the first anniversary is ineligible; being
documented still in office through that day without an exit is eligible.
The unit is a spell, not a unique leader or state. Regular and irregular
**entry** are archive categories, not regime types. Foreign-imposition and
unknown entries remain excluded as in the joint benchmark.

Fit on the 431 documented year-one survivors out of 652 regular- or
irregular-entry starts in 1950–1974. Among those 431, 239 exit by year five
and 192 remain in office. Divide each late exit count by 431, or by the
entry-specific year-one risk set (341 regular and 90 irregular). The
diagnostic *all-start dilution* uses the same late exit counts but divides by
all starts and assigns the rest of the probability to continuation. That is
not a fitted challenger; it shows what goes wrong if the denominator is not
updated. Pooled continuation is 192/431 (44.5%) with conditioning versus
413/652 (63.3%) with dilution. There were no late foreign exits in training;
the unsmoothed forecast assigns that class zero probability, not an assertion
that a future foreign exit is impossible.

The holdout is the 679 year-one survivors from 944 starts in 1980–2009.
No forecast is refit. The table uses paired **baseline minus challenger**
multiclass Brier loss (sum across five coordinates; positive favors the
challenger). The right-edge intervals permit all completions of the same
archived recordwise trajectory supports, not sampling or confidence intervals.

| Frozen comparison | 1980–2009 | 2010–2015 completion bounds |
| --- | ---: | ---: |
| Pooled landmark vs. entry-specific landmark | +0.01285 | −0.03920 to +0.07163 |
| All-start dilution vs. landmark, pooled | +0.08372 | −0.07721 to +0.31626 |
| All-start dilution vs. landmark, entry-specific | +0.07205 | −0.08926 to +0.29672 |

Correcting the risk denominator is the larger improvement against these
particular baselines in the historical holdout. The positive entry-split
gain is descriptive for this aggregate score, not evidence that separation
helps all polities or all causes. All three modern bounds span zero.

## Missing follow-up can change eligibility

The 196 starts from 2010–2015 contain 44 definite first-year exits, 131
documented year-one survivors (76 without a resolved fifth-year label), and
21 spells with unresolved **year-one** membership. Thus the total landmark
denominator is between 131 and 152 for those starts. A late-horizon score
is not assigned to a spell completed via an early terminal path. If an
ambiguous spell is included, choose its fifth-year label only from the
eligible paths. Both forecasts in a paired comparison see the same completion.

For a fixed number of optional inclusions, the lowest attainable numerator
uses the smallest record-level score differences and the highest uses the
largest. Divide by the denominator for that inclusion count before comparing
across counts. The [receipt](../empirical/archigos_landmark/report.json) also
reports the intervals for the documented cohort alone. The full bounds are
sharp for a product of the archived recordwise supports. They do not impose
cross-spell state continuity or constrain an unobserved political history.
No additional label or source record is imputed.

[Lean 4](../lean/ArchigosLandmark.lean) verifies the continuation numerator
under dilution, the exact condition for strict inflation, and the
direction in which a homogeneous optional score changes the mean. It does not establish Brier
ranking, source correctness, or an empirical hazard. The Python replay
computes and tests the empirical scores.

A future simulator calibration should compare its effective-control spells
at the same elapsed-tenure landmark, cause definitions and observation
cutoff, rather than subtracting early exits from a rate with the original
denominator. This is one retrospective archive and one chronological split
using reported spells. It is not a causal estimate of shareholder removal,
hereditary succession or resident control; it installs no simulator defaults
and launches no new worlds.

Reproduce offline: `python3 -m empirical.archigos_landmark.assay`.
