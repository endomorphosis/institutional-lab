# Opt-in finite integer labor cohort

`institutional_lab.empirical_labor_cohort` turns the existing fixed empirical CPS
core transition probabilities into an **explicit synthetic closed integer cohort**.
It is separate from all existing defaults and does not automatically join CPS
civilian noninstitutional age 16+ states to ACS households, demographic ages,
individual identities or the integrated society.

```python
from institutional_lab.empirical_labor_cohort import simulate_cohort, endpoint_moments
trace = simulate_cohort((600, 50, 350), fitted_matrix, 12, seed=7)
moments = endpoint_moments((600, 50, 350), fitted_matrix, 12)
```

Counts and every monthly 3×3 flow are integers, ordered E/U/N. Each month draws
one destination per starting resident from that origin's fixed row, aggregates
flows, then constructs the next stock vector. No arrival is moved again in the
same month. Row sums equal starting stocks, column sums equal ending stocks and
total population is conserved exactly. No per-person state is stored. External
universe/scope flows are absent by explicit closed-cohort assumption.

A local `random.Random(seed)` leaves the global RNG unchanged. Exact replay is
conditional on this algorithm and Python RNG implementation; no cross-language
or permanent runtime-version replay contract is asserted. Seed must be a
nonboolean integer from 0 through 2**64−1; horizon from 0 through 1200; counts must
be three nonnegative integers with total at most 2,000,000. Total person-month
draws per call may not exceed 2,000,000. These preflight limits bound runtime;
there is no unbounded population loop or new dependency, and Python 3.10 remains
supported. Zero cohort and zero horizon are defined. Input containers are not
mutated. Moment calls use the same validation/work domain as simulation calls.

## Floating-point probability policy

Existing `validate_matrix` accepts only nonnegative finite stochastic rows within
its 1e−12 sum tolerance. The cohort API additionally rejects any cell above one.
Accepted rows are explicitly normalized by their sum, then represented by the
canonical categorical threshold interval widths `(cut0,cut1-cut0,1-cut1)`.
The supplied and applied matrices are both reported. Simulation and moment
calculation use the same applied probabilities, rather than silently treating
the final category as a residual in only one path. This is declared numerical
roundoff handling, not fitting or substantive renormalization of bad inputs.

## Analytic endpoint moments

For fixed initial counts n_i and applied matrix P, let q_i be row i of P^h.
Independent resident paths imply:

```
mean = sum_i n_i q_i
covariance = sum_i n_i (diag(q_i) - q_i q_i^T)
```

These are exact conditional formulas evaluated in floating-point arithmetic, not
symbolic exact numbers or a claim that a finite-resolution pseudorandom generator
is a continuous-uniform oracle. Each probability-power row is renormalized within
a checked 1e−12 roundoff tolerance. Covariance uses nonnegative pair weights
`sum_i n_i*q_ij*q_ik`: off-diagonals are their negatives, and each diagonal is
the sum of its pair weights. This graph-Laplacian form is positive semidefinite
and avoids cancellation in `q-q*q` near absorbing states without arbitrary
covariance clipping. Power-row drift and mean/covariance conservation residuals
are reported; excessive drift raises. Fixed initial counts matter: this is not a multinomial
initial-state mixture. The covariance is singular in the total-count direction,
because cohort size is fixed. No survey estimation uncertainty, fitted-parameter
uncertainty or empirical sampling design is represented.

## Verified-source demonstration

```sh
python -m empirical.v22.cohort_demo --output runs/finite-labor-cohort.json
python -m unittest tests.test_empirical_labor_cohort -v
```

The runner verifies unchanged source artifacts and fits only January 2022 through
December 2023 core masses. It stipulates synthetic counts `(600,50,350)` and runs
12 months for 100 explicitly retained seeds 0–99. It retains endpoint counts, the
first complete trace, analytic moments, Monte Carlo mean/sample covariance and
analytic standard error of the simulation average. The compact report is
`validation/empirical_labor_cohort/demonstration.json`. CLI output must be new and
outside the empirical input tree.

This conditional experiment's endpoint analytic mean is approximately
`(609.220,22.601,368.178)`; the seeded 100-run mean is `(606.59,22.82,370.59)`.
Variation between them is conditional simulator noise, not validation or a
population confidence interval. Distinct local seeds implement an independent-run
simulation design but do not create independent empirical evidence. No holdout,
forecasting superiority, household/age compatibility, institutional effect or
whole-society validity is claimed. Existing fitted-matrix predictive failures
remain unchanged and are not repaired by stochastic realization.
