# Which matched founders are harmed when exit opens?

The [joint-harm envelope](REGIME_JOINT_HARM.md) compares mean outcomes.
An improved mean response relative to another origin can come from fewer
founders losing, more founders improving, or both. Those counts cannot
usually be recovered from the arm averages. This receipt reuses the 48
frozen paired matrices from the [founder-deprivation replay](REGIME_FOUNDER_DEPRIVATION.md);
it does not run a world or change the simulator.

For each binary endpoint, an incident event is a founder negative with
exit closed and positive with exit open. A resolved event is the reverse.
These are differences between model arms, not events ordered in time.
Keep the opening cohort and include everyone, even after moving or dying.
Use all founding records as the denominator in both arms, not only
founders negative with exit closed. Tabulate the union of death or a
two-adjacent-tick zero-intake streak, their intersection, and each individual harm
(counting it whether or not the other is present).

## Frozen-model results

At equal ecology weights, each origin has 480 paired founding records:

| Opening origin | New death or streak | No longer has either | Net added |
| --- | ---: | ---: | ---: |
| Neo-monarchy | 53 | 40 | +13 |
| Resident vote | 82 | 29 | +53 |
| Hereditary | 57 | 49 | +8 |

With exit open, neo-monarchy adds fewer new records of either harm than
resident vote in both ecologies (12 vs 25 in abundant; 41 vs 57 in
constrained), and its pooled count of resolutions is higher. Nevertheless
its own net harm rises. Against hereditary, neo-monarchy adds **four
fewer** newly harmed records, but sees **nine fewer** resolutions, so
its net increase is **five higher**. This is a distinction between
transition-specific and net comparisons, not a welfare ranking.

## What if founder matching were lost?

For a fixed binary endpoint, retain the total n and separate positive
counts off and on within each ecology, seed, placement and origin.
The possible incident count runs from max(0, on − off) to
min(on, n − off). These bounds follow by reconstructing the four cells
of the binary table and requiring them to be nonnegative. Sum endpoints
across strata; to bound neo minus comparator, subtract the rival's upper
from neo's lower and vice versa. Strata do not share founder records
within a paired roster, so endpoints can be attained independently at
this level. The comparison permits relabeling matches within each stratum
for **one binary endpoint at a time**. Different endpoints may need different rematchings to achieve their
bounds; the four intervals are not a joint feasibility region.

For death-or-streak, the matched neo minus resident-vote incident gap is
−29/480 (−6.04 percentage points). Keeping only the arm margins at the
same stratum resolution allows gaps from −163/480 to +120/480
(−33.96 to +25.00 points). The margins alone do not identify which
opening cohort has fewer new cases. The ranges are not plausible-effect
or confidence intervals; they say what the arm tallies alone permit.

[Lean 4](../lean/FounderIncidence.lean) proves the net-count identity,
the exact binary feasibility interval and integer endpoint witnesses.
The Python receipt reads the pinned synthetic matrices. Neither verifies
population effects, normative weights, model random-number alignment
after divergence, or an empirical claim about governance. The global
exit toggle does not isolate a ruler's choice. Death can preclude a
streak, the streak is not calibrated nutrition, and the panel is short
and reuses seeds. No simulator parameters or empirical data changed.

Reproduce: `python3 -m validation.regime_founder_incidence.assay`.
[Exact report](../validation/regime_founder_incidence/report.json).
