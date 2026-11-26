# When fractions of movers change the conclusion

The [joint exit allocation model](JOINT_EXIT_ALLOCATION.md) bounds
signed losses using individual eligibility and destination capacity.
This diagnostic starts with less information: equal before/after
stocks **at each** of three sites and one exact aggregate count of
endpoint movers, without linked origins and destinations. In that
setting, relaxing whole people to fractional mass can make a
directional incentive look possible when it is not.

## The count constraint

Let `G` be the number of people whose sites differ between the two
snapshots of one closed cohort. Each person contributes exactly one
cell to the origin-by-destination table; repeated or return trips
between snapshots are not counted. No one enters or leaves the
cohort. The site sizes may differ from one another but each must
be at least `G` for the sharp sufficiency result used here.

Give movements along A→B→C→A score +1, movements in the reverse
direction score −1, and staying score 0. These are synthetic contrast
weights, not estimated revenue losses. Equal endpoint stocks at
each site force a common net clockwise count `k` across all three
edge pairs. Under whole-person counting, the residual is reciprocal
flow: `q` one-for-one pairs across the routes. Therefore

- the score is `3k`;
- gross movers satisfy `G = 3|k| + 2q` with integer `q ≥ 0`.

Conversely, a cycle of `|k|` on each edge in the indicated direction
and `q` reciprocal swaps on the A/B pair realize every allowed score.
The remaining people stay. The lower bound on each site's stock
ensures this construction fits. Necessity holds without the stock
lower bound, but other capacity or eligibility constraints can rule
out some witnesses.

| Gross endpoint movers | Exact whole-person scores | Fractional score range |
|---:|---|---:|
| 1 | Infeasible | [−1, 1] |
| 2 | 0 | [−2, 2] |
| 3 | −3, 3 | [−3, 3] |
| 5 | −3, 3 | [−5, 5] |
| 6 | −6, 0, 6 | [−6, 6] |

At `G = 2`, a real pair can only swap sites, so its directional
score is zero. The fractional model can send two-thirds of a
person along each of three clockwise edges for score +2. If a
synthetic rule requires the score to cover a one-unit extraction
gain, the relaxation says restraint is possible. Every feasible
whole-person routing fails that threshold. The exact test should
distinguish infeasible counts from a feasible count with zero score.

Lean proves the lattice condition in both directions under the
stated stock assumption and checks the smallest failure cases.
Python computes sharp endpoints arithmetically, constructs explicit
whole-person tables, and checks them against enumeration of all
small tables with the attached row and column totals. With fractional
mass, `G/3` per directed edge attains ±`G`, and mixtures span the
interval; each move has absolute unit weight, so no mass assignment
can exceed those endpoints.

This diagnostic is not an estimator for weighted survey counts,
uncertain gross counts, open populations, repeated moves, or
observed political outcomes. Fractional weights can be appropriate
when modeling mass rather than actual persons. It does not change
the default simulator or measure the empirical prevalence of
directional exit.

Replay: `python -m validation.integer_route_circulation.assay`.

The [IRS route holdback](IRS_ROUTE_MARGINS.md) extends the calculation
to unequal endpoint stocks and checks what is lost when direct
California, Oregon and Washington route counts are hidden.
