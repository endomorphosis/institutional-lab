# Sharp one-coordinate variance bounds from fixed marginals

The six nominal common-quantile orders are only selected dependence scenarios.
`count_variance_bounds(probabilities)` now gives sharp lower and upper variance
bounds for a **single** count S of at most 100 Bernoulli indicators, with exact
fixed probabilities p_i. It returns the mean, independent variance, both bounds,
and verified attaining count laws. Input probabilities use the existing exact
32-bit guard; no random draws, optimizer tolerances or simulation changes occur.

Let mu=sum(p_i), k=floor(mu), f=mu-k. Every integer S satisfies
(S-k)(S-k-1)>=0. Taking expectations gives Var(S)>=f(1-f).
An attaining coupling shifts a unit-spaced lattice uniformly across contiguous
segments of lengths p_i; indicator i records whether its segment contains a
lattice point. Each marginal is p_i, while S is always floor(mu) or ceil(mu).
The implementation partitions at fractional cumulative endpoints, audits every
marginal and verifies the variance identity exactly.

For the upper bound, E[X_i X_j]<=min(p_i,p_j), giving
Var(S)<=sum_ij(min(p_i,p_j)-p_i*p_j). Taking X_i=1[U<p_i] for one uniform U
attains every pairwise upper bound at once. Both constructions have at most
n+1 intervals. Empty inputs produce a point mass at zero. Neither uses sampled
residents to estimate a variance.

For a chosen labor category, any such indicator coupling can be extended to
full E/U/N outcomes: conditional on not being in that category, assign each
person to the remaining categories in proportion to their original row.
Zero-complement cases need no such assignment. Thus the coordinate extrema are
attainable under the original marginal rows. **Different category minima need
not be simultaneously attainable.** These are not elementwise bounds defining a
feasible covariance matrix, or a universal welfare/fiscal variance bound.

## Source-linked diagnostic

```
python -m empirical.v24.count_variance_bounds --output /tmp/count-bounds.json
python -m unittest discover -s tests -p test_count_variance_bounds.py -v
```

The retained fixed 100-person roster has December 2023 apportioned counts
60/2/38 and the existing pooled 2022–2023 transition fit. For next-step
unemployment count variance, the unrestricted dependence range is approximately
0.12715–104.41507; independence gives 1.69409. The earlier six category-order
scenarios span only 55.94694–104.41507. Their maximum reaches the sharp coordinate
upper bound, but their minimum is far from the sharp lower bound.

These are people-squared units conditional on the synthetic **fixed** roster
before one transition, with no admission or policy process. Source marginals
do not identify where within the range actual dependence lies. Parameter,
survey and revised-vintage uncertainty are excluded. Earlier development
forecast losses to persistence remain; no empirical validation or conclusion
about neomonarchy follows. The analytical argument and exact Python witness
checks are not a machine-checked Lean proof.

Tests independently enumerate all 512 equiprobable three-ticket laws for three
people (64 distinct marginal vectors), check attaining witnesses at the 100-person
boundary, reject invalid inputs, and reproduce source results/CLI protections.
