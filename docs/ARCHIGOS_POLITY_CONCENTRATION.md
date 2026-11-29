# Does the leader-clock result depend on a few states?

The [Archigos 4.1 benchmark](ARCHIGOS_SPELL_CLOCKS.md) found that a forecast
split by entry type improved on a pooled forecast in 1980–2009. This check
keeps the original frozen forecasts, historical holdout, labels, and
regular/irregular entry groups. It asks whether that positive paired
Brier-score gap is concentrated in a small number of state codes. No
training rates, simulator defaults, or right-edge labels change.

The 944 scored spells span 169 source state codes with 1–30 spells per
code. Only 47 codes have both entry classes. An equal-state average gives
each code's average score the same weight; it does **not** condition the
comparison on both entry classes being observed in every code. We leave each
code out once and also report the smallest possible number of state-code
deletions that can erase the positive gap. These are descriptive sensitivity
checks on a fixed archive, not sampling intervals or a probability of failure.

| Exit target | Original spell-weighted gap | Equal-state gap | State codes favoring split | Worst-placed deletions to erase original / equal-state gap |
| --- | ---: | ---: | ---: | ---: |
| 1-year irregular | +0.00191 | +0.00133 | 126/169 | 9 / 4 |
| 1-year broad | +0.00274 | +0.00173 | 128/169 | 14 / 5 |
| 5-year irregular | +0.00763 | +0.00673 | 130/169 | 25 / 31 |
| 5-year broad | +0.00931 | +0.00759 | 131/169 | 29 / 33 |

The broad endpoint also counts exits coded Foreign. Positive values favor
the split. Equal weighting reduces the point gains, but all four remain
positive under either weighting and after any single-code deletion. The
one-year result is much more sensitive to which state codes are present.
It takes just four worst-placed omissions to erase the equal-state
one-year irregular-exit gap, versus 31 for the five-year counterpart.
This is not a claim that those deletions are plausible, random, or based
on political outcomes observed after this archive ends.

**Calculation and Lean 4.** Define a block's contribution as the sum of
its paired Brier differences under spell weighting, or their mean under
equal-state weighting. A deletion changes the denominator, but it stays
positive if any code remains, so the sign is that of retained mass. Only
positive contributions can shrink it. Subtract the largest *k* positive
contributions (or all positives if fewer); the first permitted *k* with
nonpositive remainder is the breakpoint. Integer scaling of the exact
rational contributions lets LeaderBlockRobustness verify the bound and
a witnessing loss. Lean does not verify archive coding, group construction,
predictive validity or political causation.

**Evidence limits.** This is a comparison of frozen scoring rules on
descriptive leader-spell evidence, not within-state causal identification,
a regime comparison, or proof of transport to other periods. It does not
resolve the 2010–2015 censoring question, and the state codes are the
archive's units rather than independent random draws. Use both weighting
choices when this benchmark is used to assess a simulator.

Replay with the source-pinned [Archigos Stata 14 release](https://rochester.edu/college/faculty/hgoemans/data.htm)
and pandas 2.2.3, as in the original benchmark:

    python3 -m empirical.archigos_polity_concentration.assay Archigos_4.1_stata14.dta
