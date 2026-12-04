# A partial return adjustment helps in the older holdout, not reliably at the archive edge

The [return-clock benchmark](ARCHIGOS_RETURN_CLOCK.md) split five-year
leader-spell forecasts by prior office. The full split helped under one
archive definition and hurt under another. This replay asks whether a
smaller adjustment can avoid that disagreement.

Use the same [pinned Archigos 4.1](https://rochester.edu/college/faculty/hgoemans/data.htm)
file and the same inclusive fifth-anniversary labels. Train only on
the original **652** regular or irregular starts in 1950–74. The
dated return flag requires a prior completed spell of the same person
within the same state code; the counter flag uses the archive's
positive prior-spell count. Each variant fits and routes with its
own definition, using the entry-only forecast for an empty split cell.
These are not verified career histories.

## Conditional score range at every weight

Blend each entry-only prediction `p` toward its fully split forecast
`q` by a common weight `w` from 0 to 1. Gain is entry-only minus
blended five-coordinate Brier loss. If `d=q−p`, the difference for an
admissible one-hot outcome `z` is
`w * 2 d·(z−p) − w² ||d||²`. Compare the two forecasts on the **same**
outcome each time. For a positive weight, outcome order depends only
on the linear coefficient. Minimizing and maximizing it per spell
gives bounds for the entire curve, not just a grid. They are sharp over
recordwise allowed completions for each definition separately, not
statistical intervals or jointly attainable bounds across definitions.

| Starts | Return definition | Gain from half split | Gain from full split |
| --- | --- | ---: | ---: |
| 1980–2009 | Dated | +0.001100 | −0.000426 |
| 1980–2009 | Archive counter | +0.001375 | +0.000822 |
| 2010–15 | Dated | [−0.015437, +0.014055] | [−0.032445, +0.026539] |
| 2010–15 | Archive counter | [−0.012907, +0.012662] | [−0.027020, +0.024118] |

Across the **944** older scored spells, both definitions improve
strictly for any positive common weight below **91.886%** (rounded;
the exact endpoint is a tie for the dated variant). The counter
variant also improves at full weight. Among **196** right-edge starts,
**97** labels are unresolved. For each definition, every positive
weight allows both a gain and a loss under different admissible
completions. Even an arbitrarily small positive weight fails to
guarantee improvement there. Zero weight ties the entry-only forecast.

[Lean 4](../lean/ReturnShrinkageSupport.lean) proves that after
clearing denominators a positive weight preserves completion ordering
by slope, and checks the sign rule and why a nonpositive lower slope
precludes strict guaranteed gain. It does not certify the archive's
coding or forecast accuracy. The [exact replay](../empirical/archigos_return_shrinkage/report.json)
retains the full curves, including break-even sets and hindsight
optimal weights.

The half split demonstrates sensitivity; these bounds do not validate
a chosen shrinkage weight on a new sample. The windows contain repeated
people and changing coverage. The comparison neither identifies a
causal return effect nor supports a regime ranking. No simulation
parameters or worlds changed.

```sh
python3 -m empirical.archigos_return_shrinkage.assay /path/to/Archigos_4.1_stata14.dta
python3 -m unittest discover -s empirical/tests -p test_archigos_return_shrinkage.py -v
```
