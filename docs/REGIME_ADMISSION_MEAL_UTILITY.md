# Does the admission-only result depend on how meals are valued?

This is an exploratory, engine-free follow-up to the [frozen admission-only
experiment](REGIME_ADMISSION_EXIT_RESULTS.md). It uses the same 192 synthetic worlds.
It does not replace the preregistered mean-meal endpoint. The mean values each
extra meal unit equally; here we ask what changes if the first units are
valued at least as much as later ones.

For each opening founder, sum the retained final-after-migration meal digits
over eight ticks. Keep the opening denominator, not just survivors or movers.
Zero contributes zero (including a possible recorded default) and a dash
means absent at the opening of the tick and contributes no units. Observations
stay with the founder's **opening** origin and regime. For one shared score
$u$ in every arm, calculate the ceiling 36 minus 32 change in the
neomonarchy-minus-comparator contrast of exit-on minus exit-off founder means.
The pooled mean weights the balanced founder sets equally (480 per
regime/ceiling/exit arm, 240 within each ecology).

## Formal claim and why the endpoints are sharp

For cumulative units $m$ on 0–16, use the normalized cap profiles
$f_k(m)=\min(m,k)/k$, for $k=1,\ldots,16$.
For any nondecreasing discretely concave $u$ with $u(0)=0,u(16)=1$,
let $d_j=u(j)-u(j-1)$ and append $d_{17}=0$. The mixture weights
$w_k=k(d_k-d_{k+1})$ are nonnegative. Their sum telescopes to
$\sum_j d_j=1$; the increment of the mixture at $j$ is
$\sum_{k\ge j} w_k/k=d_j$. Each cap is itself admissible.
The experiment's contrast is linear in the score, so its minimum and maximum
over this class are the smallest and largest cap contrasts. Both are attained
and any intermediate value for that **one** contrast is attainable by mixing
its endpoints. Separately reported ranges do not describe a Cartesian product
of joint possibilities under a single shared $u$.

[Lean](../lean/FounderMealUtility.lean) proves the slope-drop representation
and nonnegativity for integer slopes and a weighted-band inequality. These
apply to rationals by clearing positive denominators. The normalization and
sharpness argument above is mathematical, not a claim that Lean verified the
trace or the real-world suitability of the utility class.

## Archived model result

Entries are exact changes in normalized utility per opening founder, with
the attaining cap in parentheses. The last column is the linear score
$u(m)=m/16$; multiplying it by 16 recovers the original meal-unit result.

| Scope | Comparator | Minimum (cap) | Maximum (cap) | Linear |
| --- | --- | ---: | ---: | ---: |
| Pooled | Vote | −1/192 (16) | 0 (1–8) | −1/192 |
| Pooled | Hereditary | −1/1080 (9) | +7/1800 (15) | +29/7680 |
| Abundant | Vote | −1/660 (11) | +1/1120 (14) | +1/1280 |
| Abundant | Hereditary | −1/1080 (9) | +11/3120 (13) | +1/384 |
| Constrained | Vote | −43/3840 (16) | +1/2400 (10) | −43/3840 |
| Constrained | Hereditary | −1/880 (11) | +19/3840 (16) | +19/3840 |

No score in this class makes the pooled change relative to voting positive,
though some give a tie. The pooled positive linear change relative to
hereditary rule reverses at cap 9. Both comparators admit either sign inside
each ecology, including the constrained vote comparison. This concerns the
**change when the admission ceiling widens**, not which regime provides
higher meals or welfare overall.

## Evidence boundary and reproduction

There is no new run or empirical calibration. These are sensitivity bounds
over scoring choices in this panel, not confidence intervals, nutrition or
deprivation measures, or estimates for people. The score ignores when meal
units occurred; equal cumulative totals can mask different hunger spells,
meal exposure before death, or survival. It does not value nonfounders,
movement, or other outcomes. The caps are not estimated needs, and the four
seeds and two ecologies are not sampled populations.

From the repository root, the command below prints the exact retained
[receipt](../validation/regime_admission_exit_prospective/welfare_sensitivity.json).
It pins the archive bytes, validates them through the previously reviewed
trace scorer, and reconciles the linear score against the original endpoint
for both comparators and all three scopes.

```sh
python3 -m validation.regime_admission_exit_prospective.welfare_sensitivity
```
