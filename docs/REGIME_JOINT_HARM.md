# A better response to exit is not necessarily a better outcome

The [additive founder audit](REGIME_DEPRIVATION_ROBUSTNESS.md) gave
neo-monarchy-origin founders a better **change** under exit than
resident-vote-origin founders for every death/streak weight it considered.
That result does not compare the two groups' absolute harm levels.
It also excludes scores that penalize the combination of both harms
more, or less, than the sum of the two single-harm scores. This check
reads the same 48 retained exit-off/on matrices, without running worlds.

## Compare like with like

Keep each person's opening regime, including movers and those who die.
One binary outcome is death by the final tick; the other is having
reached the meal phase and received zero intake on at least two
adjacent ticks. A streak can precede a death; an earlier death can
leave less opportunity to experience a streak. Neither endpoint is
a calibrated measure of human welfare.

Use a common monotone harm score for both groups and both arms. Set
neither harm to 0, both to 1, and allow independently chosen scores
`s,d ∈ [0,1]` for streak alone and death alone. This compares mean
scores, not the chance that one paired individual did better. For
fixed ecology, a score's contrast is affine in `s,d`. The four corners
are exactly the indicators of **both**, **streak**, **death**, and
**either**. Every intermediate score is a convex mixture of these;
every corner is admissible. If the same ecology mix is also allowed
to vary, the overall extrema are the min and max across the eight
ecology/score corners. Use the same mix for both groups and both arms.
Within ecology all seed/placement cells have equal weight and ten
opening founders of each origin.

For each comparison, retain three distinct contrasts: neo-monarchy
minus comparator with exit closed, the same difference with exit
open, and the open contrast minus the closed contrast. Negative means
less harm for neo-monarchy in the relevant comparison, not necessarily
an improvement in its own outcome.

## Synthetic results

Sharp ranges across the two ecologies and all allowed scores
(normalized harm points on a 0–100 scale; rounded):

| Comparator | Closed level | Open level | Change when exit opens |
| --- | ---: | ---: | ---: |
| Resident vote | +3.33 to +11.25 | −3.75 to +0.42 | −11.25 to −5.00 |
| Hereditary | −1.25 to +2.50 | −3.75 to +4.58 | −6.25 to +5.83 |

Against resident vote, the **change** comparison favors neo-monarchy
at every allowed corner, but it starts from more harm at every
corner. With exit open it has fewer deaths, fewer streaks, and
fewer records with either harm in each ecology. Yet among the 240
founders of each origin in abundant worlds it has **one more
founder with both**; constrained worlds tie on that count.

The exit-open ranking reverses even under strictly monotone rules.
At equal ecology weights, setting both lone-harm scores to 0.01 gives
a neo-monarchy minus resident-vote difference of +0.175 points.
Setting both lone-harm scores to 0.50 gives −1.458 points.
So the relative response to exit is robust here, but a claim of
uniformly better outcomes with exit open is not. Neither score is a
recommended social objective.

This sign depends on retaining the joint endpoint. Multiplying the
two marginal rates within each origin and ecology would predict a
neo-monarchy minus resident-vote difference for **both** of −0.839
points at equal ecology weights, instead of the observed +0.208
points. The product is an independence diagnostic, not a different
simulation or a fitted counterfactual.

As a sensitivity check, omit one whole seed (all placements) from each
ecology in all 16 combinations. The resident-vote closed-level and
exit-change orderings persist in every omission. Its exit-open envelope
still contains both signs in 10 deletions, is strictly negative in two,
and reaches zero from below in four. All three hereditary envelopes
contain both signs in every omission. These checks are not sampling
or uncertainty intervals.

**Formal boundary.** [Lean 4](../lean/JointFounderHarm.lean) proves the
integer-scaled single-ecology four-corner bounds and checks attaining
scores, plus the concrete ranking reversal on supplied counts.
The Python receipt recomputes all scores from row and column marginals
of the frozen matrices. The proof does not establish how representative
the panel is, that regimes cause these outcomes in societies, or how
welfare should be scored. No simulator defaults or empirical estimates
changed. This is not a verdict on neomonarchy.

Reproduce: `python3 -m validation.regime_joint_harm.assay`.
[Exact report](../validation/regime_joint_harm/report.json).

The [HTOPS paired hardship benchmark](HTOPS_JOINT_HARDSHIP.md) tests the
independence approximation on household food and temperature reports.
Its survey endpoints are not this simulation's endpoints.

The [founder-incidence audit](REGIME_FOUNDER_INCIDENCE.md) counts newly
harmed and no-longer-harmed founders separately in the same matrices.
