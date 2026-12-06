# Which part of the leadership clock needed fixing?

The [annual clock benchmark](ARCHIGOS_ANNUAL_CLOCK.md) found that the
first-year-only model lost to a model fitted at both years one and five.
That comparison changed two things at once: how many spells continued
through year five, and the mix of causes among spells ending after
year one but by year five. This replay changes one input at a time.

## Four matched forecasts

Keep every early path probability fixed. In the remaining mass,
choose five-year continuation from either the constant clock or the
two-horizon training fit. Allocate the mass left over after that to
the late paths using either model's own **conditional** late-cause
shares. Both underlying models have positive late-exit mass in each
entry stratum; the implementation refuses to manufacture shares when
the input contains no late exits.

This produces the original forecasts and two hybrids. The forecasts
are exactly the same at year one and assign no mass to impossible
paths. No model learns from either evaluation cohort. The four laws
use the original regular/irregular-entry strata, same 25 Brier
coordinates, and same outcome support for each observed spell.

## Fitting five-year continuation helped; fitting causes did not transfer

Among 944 resolved 1980–2009 spells, positive values below mean lower
mean joint Brier loss:

| Input switched from constant to fitted | Switch first | Switch second | Order-average contribution |
|---|---:|---:|---:|
| Five-year continuation | +0.031188 | +0.023900 | +0.027544 |
| Conditional late cause mix | −0.000947 | −0.008235 | −0.004591 |

Switching just continuation beat the original constant clock by
**0.031188**, more than the **0.022952** gain from changing both.
The fitted cause mix helped in training (+0.009183 averaged across
orders), but that benefit did not transfer. On the resolved evaluation
cohort its order-average effect was negative for both entry strata;
for regular entry, the first-switch contrast was slightly positive
(+0.000106), so the result is not uniform across all cells.

In the 2010–15 right-edge cohort in the pinned Archigos 4.1 vintage,
97 of 196 spells still lack a resolved path. Sharp paired bounds
under the stated per-spell supports straddle zero for the
continuation contribution [−0.119168, +0.120804], the cause-mix
contribution [−0.048713, +0.049265], and their direct difference
[−0.086884, +0.112263]. Optimize each contrast on a common outcome
for the four laws, not by subtracting separately optimized endpoints.
Bounds for different contrasts need not be jointly attained.
These are identification bounds, not confidence intervals.

[Lean 4](../lean/ArchigosClockAttribution.lean) proves that the two
order averages sum to the total change on each matched outcome and
that their difference equals the direct difference between the two
hybrids. The arithmetic does not establish an annual hazard profile,
identify why leaders leave, classify regimes, or prove a policy effect.
The practical calibration lesson is to evaluate durability of control
and conditional causes separately rather than assuming a richer joint
fit improves both. No world was launched or default changed.

```sh
python3 -m empirical.archigos_annual_clock.attribution
python3 -m unittest discover -s empirical/tests -p test_archigos_clock_attribution.py -v
```

The [exact report](../empirical/archigos_annual_clock/attribution_report.json)
pins both earlier inputs and gives every contrast, stratum, and forecast.
