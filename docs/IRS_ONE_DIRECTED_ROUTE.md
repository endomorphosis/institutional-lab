# One directed count can identify a three-state flow table

The [IRS route holdback](IRS_ROUTE_MARGINS.md) showed that before/after
totals and an exact aggregate crossing count cannot recover the
direction of net flows. This follow-up asks which additional
aggregate measurements would suffice in this three-state cohort.

Keep the same IRS matched-return table with both reported filing
addresses in California, Oregon, or Washington. For an exact
observation of the three within-state cells, subtract those cells
from the row and column totals to get off-diagonal margins. Within
state does not mean a household remained at the same address.

| Information retained | Exact directional scores, steps of six |
|---|---:|
| Both sets of margins and gross crossing count | −97,179 to +97,179 |
| Margins and exact within-state counts | −89,265 to +64,983 |
| Plus exact California→Oregon count (16,765) | +2,769 only |
| Plus that count with synthetic error at most 461 | +3 to +5,535 |
| Plus that count with synthetic error at most 462 | −3 to +5,541 |

The last three rows are alternatives sharing exact margins and
within-state counts. Errors are deterministic stress bounds around
the published count, not an IRS error estimate, survey interval,
or sample of observed errors.

## Why one count suffices here

Write off-diagonal row totals as `a,b,c` and column totals as
`u,v,w`, and set `x` to A→B. The other entries have no remaining
freedom: A→C is `a-x`, C→B is `v-x`, C→A is `c-v+x`,
B→A is `u+v-c-x`, and B→C is `b-u-v+c+x`. These satisfy
the margins if both sets of totals have the same sum. Every
nonnegativity or measurement condition intersects the possible
`x` with an integer interval, so there are no gaps in that interval.
Each increase of one in `x` raises the three forward counts by
one and lowers the three reverse counts by one: the score changes
by six. The exact interval from margins and within-state counts is
`1426 ≤ x ≤ 27134`. Either endpoint and every integer between them
are attained, not just bounded.

Lean verifies the unique table representation, its exact feasible
set, the six-to-one score change, and the sign cutoff. Python
handles bands on any combination of the six directed cells; no
claim about the IRS actually publishing noisy counts is implied.
Results apply only to this fixed three-site table with exact
diagonals and margins, not to arbitrary networks, uncertain
diagonals, open cohorts, or real political incentives.

For a directional exit test, this gives a concrete diagnostic:
measure one extra route if these other totals are reliable, and
check whether its error can reverse the result. The
[IRS methodology](https://www.irs.gov/pub/irs-soi/2223inpublicmigdoc.pdf)
concerns matched returns and reported mailing addresses, not the
full population or a causal response to institutions.

Replay: `python -m empirical.irs_route_margins.one_route`.
