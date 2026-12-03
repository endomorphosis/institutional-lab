# Which founder-harm comparisons survive a change in scoring?

The [frozen fresh-seed result](REGIME_DEPRIVATION_PROSPECTIVE_RESULTS.md)
gave equal weight to death and a recorded two-adjacent-tick zero-intake
streak. Both can occur to the same founder. This **post-hoc** audit asks
whether the comparison depends on how a single scoring rule values
those four possible closure statuses. It does not replace the frozen
score, collect new observations, change parameters, or run new worlds.

## Model results

Each entry is a signed numerator: (exit on minus exit off for opening
neo-monarchy founders) minus (the same change for the comparator).
The denominator is paired founders **per origin**. Negative means a
lower relative change in the specified harm, not better absolute outcomes.

| Comparator | Ecology | Denominator | Death | Streak | Either | Both |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Resident vote | Pooled | 960 | −36 | −44 | −64 | −16 |
| Resident vote | Abundant | 480 | −22 | −30 | −37 | −15 |
| Resident vote | Constrained | 480 | −14 | −14 | −27 | −1 |
| Hereditary | Pooled | 960 | −23 | +28 | −41 | +46 |
| Hereditary | Abundant | 480 | −14 | +10 | −21 | +17 |
| Hereditary | Constrained | 480 | −9 | +18 | −20 | +29 |

**Against resident vote**, every shared monotone score of these two
binary harms gives a nonpositive pooled contrast, separately in both
ecologies. This does not establish that every seed-by-ecology block
agrees: nine blocks are weakly nonpositive with at least one negative
coordinate, three weakly nonnegative with at least one positive, and
four mixed.

**Against hereditary rule**, counting a founder once if either harm
occurs gives −41/960 (−4.27 percentage points) pooled. Counting only
founders with both harms gives +46/960 (+4.79 points). Both scoring
rules are monotone and the disagreement occurs in each ecology. The
frozen equal-weight result remains +1/384: the two marginal counts
sum to the either count plus the both count. Changing the treatment of
overlap therefore changes the estimand, not the evidence. Neo-monarchy's
own either count actually rose, from 482 to 500 per 960.

## Formal result

For a single common score, subtract the cost of neither harm. Call the
remaining costs of death alone, streak alone, and both `x`, `y`, and
`z`. Monotonicity only requires `0 ≤ x,y ≤ z`; it assigns no ordering
between death alone and streak alone. If `d,s,b` are the death,
streak, and both contrasts, the contrast of the score is
`x(d−b) + y(s−b) + zb`.

[Lean 4](../lean/FounderHarmOrder.lean) proves that this signed contrast
is nonpositive for every such integer score if and only if the four
indicator contrasts are nonpositive. The indicators prove necessity.
For sufficiency, split at `x+y=z` and express the score as a
nonnegative linear combination of three indicator contrasts. If both harms cost one and neither costs zero, the four indicators
are the corner scores of a square: each single-harm cost can range
independently from zero to one. Its sharp pooled score range is
[−64, −16]/960 versus vote and [−41, +46]/960 versus hereditary. The
same algebra applies to real scores; the checked theorem is over
integers (including rational scores after clearing denominators).
The theorem concerns linear averages of a shared score, not
interpersonal aggregation rules, severity beyond these indicators, or
differences in how observers value outcomes across regimes.

## Reproduction and limits

```sh
python3 -m validation.regime_deprivation_prospective.harm_order
```

The [exact report](../validation/regime_deprivation_prospective/harm_order_report.json)
uses the published eight-tick receipt for all 96 matched cells, with
opening origins, not exit destinations. The system-wide exit switch
does not isolate one ruler's choices. Death can remove opportunities
to record a later streak; either and both are observed endpoint
definitions, not deprivation-attributable mortality. Reused seeds
and equal cell weights describe this panel, not independent founder
draws. The proof checks the ordering criterion, not simulator
correctness or the empirical relevance of the outcomes.

**Empirical evidence added: none.** This identifies which parts of a
synthetic result depend on scoring. It neither estimates a real-world
effect of institutional exit nor ranks forms of government.
