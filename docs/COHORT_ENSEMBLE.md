# Run-level Monte Carlo summaries

`institutional_lab.cohort_ensemble.run_ensemble(residents, seeds=...,
configuration=...)` runs the bounded cohort simulator under one complete
configuration. The configuration contains `labor_matrix`, `net_rewards`,
`discount`, `initial_horizon`, `destination_capacity`, `gains_per_resident`,
`ticks`, `epsilon`, and `initial_profile`. It cannot contain a seed, alternative
resident roster, or per-run settings. Between 2 and 32 distinct unsigned
64-bit seeds are required. Seeds are sorted for reproducible, permutation-
invariant output. Normalized simulator inputs must match across all runs.

The pre-execution product of run count, resident count and opportunities is
capped at 20,000, with each of the latter two factors floored at one to account
for empty/zero-tick runs.
The underlying 100-resident/12-opportunity and exact-arithmetic limits remain.
No prior simulator, exact law, report or default is changed.

The six per-run outcomes are owner 0 and owner 1 discounted fiscal totals,
destination occupancy, owner 0 and owner 1 departures, and aggregate fiscal
total. The report retains each seed, exact outcome vector and full trajectory
hash, but not duplicate histories. The normalized fixed configuration and its
hash permit reproduction. Fiscal totals retain the underlying timing: pre-exit
D extraction at t, post-transition survivor rewards at t+1; no terminal PV.

## Estimation unit and interpretation

For R runs, exact rational means and unbiased sample covariance use

```
mean = sum(x_r) / R
sample_cov = sum((x_r - mean)(x_r - mean)^T) / (R - 1)
MCSE_j = sqrt(sample_cov[j,j] / R)
```

The unit is a **whole run**, never a resident or month. Within-run temporal,
owner and resident dependence remains inside each outcome. `summarize_vectors`
is an estimator helper for six exact outcomes; it cannot authenticate whether
arbitrary caller vectors are genuine independent runs. The ensemble runner
creates them from the one configuration instead of accepting external reports.

MCSE is a binary64 square-root display conditional on independent identically
configured runs. Separately seeded pseudorandom runs and unique seeds do not
prove independence. Nonfinite or positive-to-zero underflow displays are
rejected rather than reported as zero precision. Exact rational sample moments
remain authoritative. No normal confidence guarantee, intervals, p-values,
empirical parameter uncertainty, causal comparison or welfare ranking is given.
Zero sample variance is not proof of a deterministic process or zero error.

## Retained source-linked example

```
python -m empirical.v24.cohort_ensemble --output /tmp/cohort-ensemble.json
python -m unittest discover -s tests -p test_cohort_ensemble.py -q
```

The verified pooled 2022–2023 CPS core drives the same synthetic 20-resident
fixture as the trajectory demonstration: ten per owner, alternating initial
U/E and strict priority, all affordable, D-only demand. Sixteen predeclared
seeds 0..15 are used for each capacity 0/5/20. Rewards 6/1/2, gain 40, discount
19/20, rolling horizon 12, noise 1/10 and twelve opportunities are fixed.
Sources do not identify these joint traits or fiscal/policy assumptions. SHED
is not used. The source transition model previously lost to persistence in
inspected development forecasts.

Mean occupancy is 0, 5 and 16.25 respectively. In particular, all three paths
in the earlier demonstration filled capacity 20, whereas this larger declared
seed set does not: individual trajectories are not exact distribution evidence.
The capacity-20 occupancy MCSE is 1.25; this is conditional simulation precision,
not an empirical uncertainty interval. Reusing seeds across capacities does
not create matched causal trajectories because departures change draw use.

A separate 32-seed, two-resident, three-opportunity diagnostic retains exact
fiscal mean/covariance from the tiny law, its hash, and sample-minus-exact mean
differences. The exact covariance is compared only with the top-left fiscal
2-by-2 sample block. Occupancy is supplied with an exact mean, not an invented
mixed fiscal/occupancy covariance. Mean discrepancies are retained without
stochastic pass/fail thresholds or seed selection.

Tests independently reconstruct sample covariance using pairwise differences,
check exact deterministic zero variance, seed/configuration/work guards,
reduced result-budget and display overflow/underflow rejection, report
reproduction and source-tree/no-overwrite CLI guards.
