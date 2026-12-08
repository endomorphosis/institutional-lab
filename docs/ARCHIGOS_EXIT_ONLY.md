# How well does the forecast predict exit type among spells that end?

The [score-coarsening audit](ARCHIGOS_SCORE_COARSENING.md) found that
the absorbing Archigos forecast won on the timing of leader-spell
exits but lost on the five-year archival category that includes
continued control. This follow-up asks a different question:
**given that the spell ends within five years, how well is its
exit category predicted?**

Use the same frozen coherent and legal-conditioned product laws.
For each entry class, divide the four exit-category probabilities
by that forecast's positive five-year exit probability. No law is
refit or relabeled. Score the observed exit category against each
conditional distribution with four-category Brier loss. Positive
conditioned-product-minus-coherent score gap favors the coherent
forecast. The denominator is eligible **spells**, not distinct
people. A later return to office is not a continuation of this spell.

| Archive cohort | Total starts | Five-year exits included | Paired gap among exits |
|---|---:|---:|---:|
| 1950–74 training | 652 | 460 | +0.002600 |
| 1980–2009 held-out | 944 | 657 | **−0.011590** |
| 2010–15 right edge | 196 | 89–186 | [−0.025152, +0.053721] |

The held-out preference for the legal-conditioned product persists
when continuing spells are excluded and each forecast is conditioned
on exit. The unconditional five-category score gap was −0.002286,
but its magnitude is not directly comparable: this audit changes
both the scoring distribution and which spells are scored. This
is a descriptive evaluation of the fixed conditional forecast, not
something known prospectively about cohort membership.

## Incomplete follow-up changes the numerator and denominator together

For the right edge, 89 spells are fixed exits, 10 are fixed
continuations, and 97 could be included or excluded. At an exact
number of added exits, use the lowest eligible category contrast
for each possible included spell to minimize the total, and choose
the required number of smallest such terms. For the upper endpoint,
use the largest category and membership contributions instead. Both
constructions retain one compatible path per spell. Divide by the
resulting positive exit count; enumerate all 98 possible counts for
the overall range. At zero count no conditional score is defined.

Both overall extremes occur at **184 exits**, not at the highest or
lowest allowed denominator. At 89–102 exits the upper bound remains
negative, so the conditioned product wins under all completions
*at those counts*. At 103 exits the upper bound first turns positive
(about +0.000243); it remains positive at every allowed higher count
and the lower bound is negative. The archive by itself does not
identify a winner without knowing the total exit count. An independent
raw-source replay uses a dynamic program over count and score sum;
it does not rely on the sorting argument.

[Lean 4](../lean/ArchigosExitOnly.lean) checks the fixed-denominator
comparison and how adding an exit can change the mean. It does not
verify the archival labels or empirical scores. Source is the same
author-pinned [Archigos 4.1 release](https://rochester.edu/college/faculty/hgoemans/data.htm).
The bounds concern compatible records, not sampling uncertainty.
The category is an archival label, not a causal explanation.
No new worlds were run, and no regime ranking, causal claim or
simulator calibration setting follows.

```sh
python3 -m empirical.archigos_exit_only.assay --source /path/to/Archigos_4.1_stata14.dta
python3 empirical/archigos_exit_only/independent.py --source /path/to/Archigos_4.1_stata14.dta
python3 -m unittest discover -s empirical/tests -p test_archigos_exit_only.py -v
bash lean/check.sh
```

[Exact score and denominator table](../empirical/archigos_exit_only/report.json).
