# Exact common-shock moments over multiple labor transitions

`common_shock_horizons(counts, matrix, horizon=12)` propagates exact count means
and covariance for a fixed cohort of 0..100 residents over 0..12 steps. It
compares the existing E/U/N shared-quantile scenario with independent transitions.
Every opportunity uses a fresh quantile, independent of previous opportunities.
The initial counts and matrix stay fixed. **There is no exit, birth, death,
policy revision or selection process in this diagnostic.**

Instead of enumerating 3^n joint resident states, propagate the expected mass
of ordered distinct-person pairs over nine E/U/N pair states. Initially mass
(i,j) is n_i*(n_j-1[i=j]). Each exact common-quantile interval maps both pair
states simultaneously. Expected counts separately follow the original marginal
matrix. Then E[N_j*N_k] is pair_mass(j,k)+1[j=k]*E[N_j], and covariance subtracts
the product of the means. Including the same-person term only on the diagonal
avoids double-counting. Pair total n(n-1), pair marginals, equal coupling means,
covariance conservation, symmetry and positive semidefiniteness are checked.

Independent covariance is the sum of initial-group categorical covariance under
P^t, not n times a pooled categorical covariance. Derived fractions retain a
12,000-bit guard, and input rows retain their prior exact bounds. Empty and
single-person cohorts are supported. No stochastic draws or default simulator
changes are introduced.

## Source-linked results

```
python -m empirical.v24.common_shock_horizons --output /tmp/shock-horizons.json
python -m unittest discover -s tests -p test_common_shock_horizons.py -v
```

Using the December 2023 apportioned 60/2/38 roster and pooled 2022–2023 matrix,
next-step unemployment count variance is 55.94694 under the common shock and
1.69409 under independence. After twelve steps these are 176.13376 and 2.21589.
All intermediate horizons are retained. These are exact conditional scenario
moments in people-squared units, not estimates of observed population volatility.

Equal marginal means do not imply equal dependence or aggregate uncertainty.
The calculation does not solve covariance for the evolving exit simulator:
its survivor roster and selection history change endogenously. Dependence is
not identified by CPS marginal rows; one source-month transition per step is
explicit but policy cadence remains uncalibrated. Revised-vintage inputs,
parameter uncertainty and empirical forecast failures remain separate. This is
not a bound over all dependence structures, a causal/welfare conclusion or a
Lean proof.

Tests independently enumerate three-step quantile paths for all 27 initial
three-person configurations; compare independent moments with the earlier
exact module; verify one-step parity, empty/single/100-person bounds, prefix
invariance, identity transitions, invalid inputs and retained-report CLI guards.
