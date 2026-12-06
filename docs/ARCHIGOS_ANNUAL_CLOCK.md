# Can the first year calibrate the whole leadership spell?

A constant annual turnover clock is a simple baseline for an institutional
simulation. It says that, conditional on still holding effective control,
a leader faces the same departure probabilities in year five as in year
one. The [prior Archigos path benchmark](ARCHIGOS_JOINT_TRAJECTORIES.md)
fits two horizons separately and imposes absorbing exits. This test
asks whether repeating just the first-year distribution can stand in for
that richer fit.

## Matched evaluation

Use the same [Archigos 4.1](https://rochester.edu/college/faculty/hgoemans/data.htm)
archived years, regular and irregular entry strata and exit definitions.
This supplements the pinned vintage, not the newer releases. Both forecasts
use the first-year frequencies of the same 652 starts in 1950–74. The
two-horizon model also uses those spells' five-year outcomes. Freeze
both before evaluating the previously inspected 1980–2009 and 2010–15
cohorts. No world was launched, and no five-year rates were fitted to
either evaluation cohort.

If `s` is the one-year continuing share and `q_c` the one-year share of
exit cause `c`, the constant model puts mass `q_c` on early exit by
that cause, `q_c (s+s²+s³+s⁴)` on later exit by the same cause, and
`s⁵` on continuing through year five. After an exit the same spell
cannot exit again. This model fixes both annual turnover and cause mix
while a spell remains in office; this comparison does not isolate the
two restrictions. The two-horizon fit estimates neither an annual
trajectory inside years two through five nor a policy effect.

## Results

| Entry in training | Five-year continuation, constant annual | Five-year continuation, two-horizon |
|---|---:|---:|
| Regular | 15.83% | 29.41% |
| Irregular | 5.81% | 29.56% |

Both models have identical first-year distributions. On the 944 resolved
1980–2009 spells, the two-horizon fit reduces mean joint Brier loss by
**0.022952** versus the constant model. The gains are **0.017120**
for regular entry (838 spells) and **0.069065** for irregular entry
(106 spells), with the same 25 Brier coordinates as the prior benchmark.
This is a retrospective temporal comparison, not an untouched holdout.

For the 196 right-edge spells (2010–15 in this vintage), 97 lack a single
resolved joint trajectory. Using one admissible trajectory per spell for
both forecasts, the exact paired identification interval is
**[−0.167268, +0.129346]** after rounding. Either ordering is compatible
with those incomplete records. The extremes allow independent completion
of different spells, are not sampling intervals, and do not impute
leaders' exits.

[Lean 4](../lean/ArchigosAnnualClock.lean) proves that the integer-scaled
annual transition conserves total spell mass at every horizon, never
assigns an exit when its total hazard is zero, and adds terminal causes
consistently. This is conditional arithmetic, not a proof that real
turnover is memoryless or that predicted causes are empirically right.
Archigos describes effective-leader spells, not ownership stakes, ruler
replaceability under enforcement, or political regimes. Heterogeneity,
selection among survivors, period effects and record definitions can
all produce deviations from a constant clock. Keep the simple clock as
a comparator, not a calibrated default for neomonarchy or other regimes.

The [exact report](../empirical/archigos_annual_clock/report.json) pins the
previous trajectory report and preserves both forecast distributions and
all paired score bounds.

```sh
python3 -m empirical.archigos_annual_clock.audit
python3 -m unittest discover -s empirical/tests -p test_archigos_annual_clock.py -v
```

The [matched component swap](ARCHIGOS_CLOCK_ATTRIBUTION.md) separates
the effect on forecast scores of fitting five-year continuation from
the effect of fitting the conditional mix among late exits.

The [tenure exposure benchmark](ARCHIGOS_TENURE_EXPOSURE.md) shows
how the two continuation margins bound a hypothetical incumbent's
discounted exposure without inventing a year-by-year clock.
