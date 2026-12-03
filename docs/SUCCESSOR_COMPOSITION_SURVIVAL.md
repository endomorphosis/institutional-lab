# Does successor-claim restraint survive a change in weighting?

The [delay and survival replay](SUCCESSOR_DELAY_SURVIVAL.md) gave each
observed accession equal weight. The earlier [polity comparison](SUCCESSOR_POLITY_SENSITIVITY.md)
reweighted the same clocks but held claim survival at certainty.
This replay combines the checks. It asks whether a positive **average**
incentive margin persists when each polity code, rather than each
accession, contributes one mean.

Hold fixed the 716 accession-observed reigns across 27 archival polity
codes. Use 45 fiscal bins, a 0.99 fiscal discount, a hypothetical 9%
retained stake on all observed terminal codes and a $1.6M immediate
deviation gain. Keep both successor-link screens (same or next year,
and same year only) and both payment rules (forfeit early bills or
collect conditional arrears at the first eligible date). Test delays
of zero through eight bins under per-bin survival of 99.5% and 100%.
The extinction clock starts at departure even when collection cannot
yet begin. These are the same assumptions and archival completions
as the prior delay-and-survival comparison.

## What changes when the average changes?

An accession-weighted margin treats each accession alike; an
equal-polity margin first averages within each archival polity code.
Codes contribute from 7 to 56 accessions, so the two averages answer
different questions. The lower and upper margins use the same
per-clock completion rules and are calculated before aggregation.
A positive lower margin means strict restraint for **that average**
across the allowed clock completions; it does not mean every
polity or ruler had a positive margin. A code-level count refers
only to means over the clocks within that code.

At 99.5% assumed survival and no delay, modeled lower margins are:

| Link screen | Accession-weighted | Equal-polity | Accession-weighted after omitting one polity at a time |
| --- | ---: | ---: | ---: |
| Same or next year | +$791 | +$87,855 | −$13,917 to +$28,848 |
| Same year only | −$1,535 | +$85,592 | −$16,348 to +$26,418 |

At 99.5%, equal-polity weighting gives strict restraint through the
last tested delay (eight bins) under both payment rules and screens.
Accession weighting at the same survival rate gives strict restraint
through only one bin for the broader screen with arrears, and none
even at zero delay for the same-year screen. Forfeiture loses it
after zero delay under the broader screen. Neither weighting
makes the margin positive in every polity: 18 of 27 code-level
means meet the strict threshold in each tested cell.

A zero-successor-cash control changes the interpretation. With
no retained claim collected, the equal-polity loss already spans
about $1.630M–$1.680M, above the $1.6M gain. The accession-weighted
loss spans $1.544M–$1.583M, below the gain. The equal-polity result
therefore does not show that delayed payments rescued restraint;
the weighting changes the baseline even without payments.
Without successor cash the lower margin crosses zero only above
about 65.50% weight on the equal-polity mean.

The same-year, immediate-payment example crosses the strict threshold
once the mixture weight on the equal-polity average exceeds about
**1.762%**. On the broader screen with two bins of conditional arrears
the corresponding threshold is about **0.261%**. The exact cutoff
permits a tie. These mixtures describe sensitivity to the chosen
target population, not the probability that a polity uses a rule.

The report also omits each whole code once at 99.5% survival and no
delay, renormalizing the remaining accession weights. This is a
composition sensitivity, not a confidence interval, held-out
forecast, or claim that the codes are independent. Nine omissions
leave a positive lower margin under the broad screen; eight produce
a positive lower margin under the strict screen.

## Formal, historical, and model evidence

[Lean 4](../lean/SuccessorComposition.lean) checks the exact sign and
tie criteria for a mixture of two supplied margins after clearing
denominators. If accession margin is `A ≤ 0` and equal-polity margin
is `P > 0`, the mix that gives weight `λ` to equal polity strictly
clears zero only when `λ > −A/(P−A)`. An example also shows a
positive pooled mean coexisting with a negative component. This is
arithmetic, not verification of the archival data or payment model.

The [historical archive](https://www.journals.uchicago.edu/doi/abs/10.1086/715065)
supplies calendar observations and terminal codes, not financial
ownership or enforcement rates. Code zero does not certify a
nonrelative successor. This replay estimates no survival hazard or
causal effect, does not value risk beyond linear expectation, makes
no regime ranking, and ran no new society simulation.

[Exact report](../empirical/succession/successor_polity_survival_report.json)

```sh
python3 -m empirical.succession.successor_polity_survival
```
