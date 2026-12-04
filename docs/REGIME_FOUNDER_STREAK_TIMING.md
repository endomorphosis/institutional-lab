# Does the founder-streak comparison depend on the cutoff?

The [frozen fresh-seed result](REGIME_DEPRIVATION_PROSPECTIVE_RESULTS.md)
compared founders at the end of eight ticks. The
[harm-order audit](REGIME_FOUNDER_HARM_ORDER.md) then varied how the
two endpoint harms were scored. This post-hoc diagnostic changes a
different choice: **when** to measure the first recorded two-tick
zero-intake streak. It does not change the prospective score,
rerun worlds, or infer any event beyond the eight recorded ticks.

## What is counted

For each founder, find the first scheduled tick (t) ending two
adjacent reached zero-intake meal phases. A missing phase breaks
adjacency; it is not a zero and is not removed from the calendar.
For each cutoff from 2 through 8, count whether that founder has had a
recorded streak by then. Use the fixed opening origin and denominator,
not the set of survivors, movers, or people still awaiting an event.
Closure survival is not used to impute death time or later streaks.

Each entry is (exit on minus exit off for neo-monarchy-origin founders)
minus (the same change for the comparator). Negative means the exit
toggle increased this recorded outcome less, or decreased it more,
for neo-monarchy than the comparator. It does not say that exit
improved the neo-monarchy founders' own outcomes.

| Comparator | Tick 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Resident vote, pooled | 0 | 0 | +1 | −4 | −9 | −19 | −44 |
| Hereditary, pooled | 0 | 0 | +1 | −9 | −14 | +16 | +28 |

All entries are count contrasts per **960** founder-by-placement
pairs per opening origin. At tick 8 they reproduce the prior streak
contrasts. The early +1 is one extra recorded model event in the
constrained ecology and is not a robust early finding. In abundant
worlds the vote contrast was nonpositive at every cutoff; the
constrained sequence goes from +1 at tick 4 to −14 at tick 8.
Against hereditary, the sign is negative at ticks 5–6 and positive
at ticks 7–8 in both ecologies. Neo-monarchy's own pooled exit-induced
streak count rises by 84 at tick 8, despite its lower relative change
than vote.

## A common earlier-emphasis score

Let the seven weights on tick-2 through tick-8 cumulative counts be
nonnegative, nonincreasing, and sum to one. This lets a scorer focus on
early information without choosing a different calendar for each
regime. Uniform weights within any prefix are included; strict
discounting or a fitted discount rate is not required or asserted.
Write the difference of adjacent weights as `d_k=w_k−w_{k+1}`,
with the last future weight zero. If `S_k` is the sum of the first
`k` cutoff contrasts, the score is `sum(d_k S_k)`. Because
`sum(k d_k)=1`, this is a convex combination of the prefix
means `S_k/k`. The extremes are attained by uniform weights over
the corresponding prefixes, then zero. No probability model for
these weights is assumed.

| Pooled comparator | Smallest score | Largest score |
| --- | ---: | ---: |
| Resident vote | `(−75/7)/960`, through tick 8 | `(1/3)/960`, through tick 4 |
| Hereditary | `(−22/5)/960`, through tick 6 | `(22/7)/960`, through tick 8 |

Thus the end-of-run result against vote is not directionally
uniform across these time weights, though its positive extreme is
only about 0.035 percentage points. The hereditary comparison
can also reverse with how much of the observed calendar is used.
Neither the ranges nor the number of opposing cutoffs are
statistical inference.

## Proof, model, and empirical evidence

**Formal proof.** Lean 4 checks finite summation by parts for integers
(including rational weights after scaling), the nonpositive-prefix
sufficient condition, and selected exact numerator witnesses.
It does not certify the archived simulator or the adequacy of the
streak endpoint as a welfare measure.

**Model result.** The executable assay reuses the pinned fresh-seed
meal receipt and validates the original endpoint accounting. These
are paired comparisons under a system-wide exit switch, not isolated
changes to a ruler's choices. The same seed values recur across
placements and ecologies. This audit neither estimates a hazard
among surviving founders nor claims person-level stochastic dominance.

**Empirical evidence added: none.** A simulation comparison that
claims improved timing should prespecify an observation horizon,
report the full sequence, and distinguish unavailable observations
from true zero intake. The scheduled phases are not calibrated days
of human deprivation. This result does not rank real regimes.

## Reproduce

```sh
python3 -m validation.regime_deprivation_prospective.streak_timing
python3 -m unittest discover -s tests -p test_founder_streak_timing.py
```

[Exact report](../validation/regime_deprivation_prospective/streak_timing_report.json).
