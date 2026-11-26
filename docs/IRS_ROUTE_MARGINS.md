# What three states' migration totals hide

The [integer routing fixture](INTEGER_ROUTE_CIRCULATION.md) is a
balanced-stock example. This diagnostic generalizes to unequal
before/after stocks and validates on an observed origin-destination
table. It asks which directional conclusions survive if the published
routes are hidden and only margins and the total number of crossings
are retained. It does not fit an institutional payoff.

## Observed cohort and holdback

The IRS [2022–2023 migration release](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023)
publishes linked returns by filing-address pair. The table uses
`n1` (matched returns) and retains only pairs with **both** endpoints
in California, Oregon or Washington. It includes within-state
matches. The retained nine cells agree in the
[outflow](https://www.irs.gov/pub/irs-soi/stateoutflow2223.csv) and
[inflow](https://www.irs.gov/pub/irs-soi/stateinflow2223.csv) files,
two views of the same dataset, not independent samples.

| Origin → destination | California | Oregon | Washington |
|---|---:|---:|---:|
| California | 15,314,612 | 16,765 | 24,625 |
| Oregon | 10,369 | 1,641,896 | 15,339 |
| Washington | 17,871 | 12,212 | 3,074,607 |

The six off-diagonal cells sum to **97,181** matched returns.
The CA→OR→WA→CA orientation has **49,975** address changes versus
**47,206** in the reverse orientation, a difference of **+2,769**.
The orientation is a contrast of route counts, not a measurement
of individual people making full loops.

Keep only the three row sums, three column sums, and gross 97,181.
At these same constraints, the exact compatible directional scores
run from **−97,179 to +97,179 in steps of six** (32,394 scores). The
sign is not identified from those summaries, even though the six
direct counts identify it in the published table. The [replay report](../empirical/irs_route_margins/report.json)
retains full attaining alternatives. The interval is not a sampling
or prediction interval for the observed score.

## Exact accounting

Let `dA,dB,dC` be origin totals minus destination totals, and let
`k` be the net A→B flow. Then the three signed edge differences are
`k, k+dB, k-dA`, so the score is `3k+dB-dA`. Gross movement must
equal the sum of the three absolute edge differences plus twice
the number of reciprocal pairs. Thus feasibility requires the
absolute sum to be at most gross and the leftover to be even.
Conversely, lay down the directed flows and put all reciprocal
pairs on A/B, then fill diagonals. This construction fits when
every origin and destination total is at least gross, as here.
The exact Python replay finds an interval for `k` using eight
signed linear inequalities and retains only the permitted parity.
Lean proves the support condition and verifies the two attained
extrema and the exact observed route arithmetic.

The [IRS user guide](https://www.irs.gov/pub/irs-soi/2223inpublicmigdoc.pdf)
notes that reporting addresses can differ from residences, nonfilers
are not represented, and the matching method changed in this release.
This is about the retained tax-return cohort, not all people,
all routes, income, or a political effect. For institutional exit
tests, retain linked routes or certify that a threshold result
survives every compatible routing; do not infer a directional payoff
from aggregate turnover.

Replay: `python -m empirical.irs_route_margins.replay`.
To check the original extract against both IRS downloads, pass
`--verify-raw PATH_TO_OUTFLOW PATH_TO_INFLOW` in that order.

The [one-route follow-up](IRS_ONE_DIRECTED_ROUTE.md) asks how much
additional data is enough to recover the score and protect its sign
from bounded count error.
