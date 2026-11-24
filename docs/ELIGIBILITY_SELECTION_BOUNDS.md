# Eligibility and selection: what pooled outcomes can identify

The [governor benchmark](GUBERNATORIAL_ELIGIBILITY_BENCHMARK.md) keeps
term eligibility distinct from tenure. This synthetic assay asks a
different question: if observed officeholders also differ in type, how
much of a pooled performance gap could survive standardizing to the same
type mix? It does not reproduce or reinterpret the paper's estimates.

## Two-roster assay

Use a measure with a prespecified range, normalized to [0, 1], and a
binary stratum measured before the eligibility intervention. “High”
just labels the stratum; it does not order outcomes. The baseline has
high-stratum share `b` and pooled mean `y0`. The eligible roster has
share `p` (strictly between zero and one) and pooled mean `t`. The
eligible within-stratum means are unobserved.

Let `x` be the high stratum's contribution to `t`. Its feasible interval
is exactly `[max(0, t - (1 - p)), min(p, t)]`: the two contributions
must be nonnegative and cannot exceed their population shares. For any
feasible split, the contrast at the baseline roster is

```text
D(x) = b * (x / p) + (1 - b) * ((t - x) / (1 - p)) - y0
```

This is affine in `x`. Its slope is `(b - p) / (p * (1 - p))`, so the
bounds are the two endpoint evaluations in the appropriate order. Both
endpoints are feasible, all values between them are attainable with
unrestricted real-valued means, and equal mixes force
`D = t - y0`. These are identification bounds, not confidence intervals.
They assume only the stated restrictions on the stratum means.

### Same pooled gain, opposite fixed-roster signs

Set `b = 1/4, p = 3/4, y0 = 1/2, t = 3/5`. The pooled gain is always
10 percentage points. The exact fixed-roster range is **−30 to +36⅔
percentage points**.

| Compatible construction | Baseline high / low mean | Eligible high / low mean | Fixed-roster change |
| --- | ---: | ---: | ---: |
| Composition only | 65% / 45% | 65% / 45% | 0 pp |
| Change within both strata, no composition contribution | 50% / 50% | 60% / 60% | +10 pp |
| Lower bound | 50% / 50% | 80% / 0% | −30 pp |
| Upper bound | 50% / 50% | 7/15 / 100% | +36⅔ pp |

In the second row the *mix still changes* between the observed groups,
but neither group's outcome would change if reweighted, because its
stratum means are equal.

## What is verified

[Lean 4](../lean/EligibilitySelection.lean) proves the interval's
feasibility equivalence and endpoint attainability, verifies the
denominator-cleared affine expression and both monotonicity directions,
and proves the equal-mix case. In its integer formulation both rosters
have common mass `n` and score cap `K`, with high masses `b`, `p` and
score totals `y0`, `t` (unlike the normalized notation above).
The denominator is `p * (n - p) * n * K`, positive under the assay's
support assumptions. The Lean statements are about integer split
totals, not empirical identification; the normalized algebra above
applies to real means. The [Python calculator](../empirical/political_horizons/eligibility_selection.py)
uses exact rational arithmetic. Its tests independently enumerate
feasible stratum totals on small integer grids and verify that the
reported endpoint means reproduce the pooled observations.

## Use in the three-jurisdiction experiment

Keep the starting roster and its pre-intervention attributes fixed when
changing eligibility, including prior tenure and experience. To
measure selection separately, swap the screened roster at fixed
eligibility. Run all four crossed cells with common exogenous draws;
report the eligibility effect for each roster, the roster effect at
each eligibility setting, and their interaction. Log stratum-specific
outcomes and starting weights. The pooled-only bound is a check on what
can be recovered if those outputs are missing, not a substitute for
the crossed experiment. The [two-period retention experiment](ELIGIBILITY_RETENTION_FACTORIAL.md)
implements the four cells under two different score rules.

A standardized association is a causal eligibility effect only under
additional within-stratum comparability and intervention assumptions.
The assay does not establish them. Equal recorded weights eliminate
only measured composition differences. An unbounded fiscal outcome
cannot be inserted by rescaling to its sample min and max and treating
those extrema as known support. The exercise neither estimates a
private continuation horizon nor ranks regimes.
