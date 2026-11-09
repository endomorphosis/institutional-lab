# Multinomial initial composition versus deterministic rounding

The prior n=20 Hamilton cohort always starts with 12 E, 0 U and 8 N. That is a
rounding rule, not a probability statement about finite populations. This
separate API samples initial aggregate E/U/N counts under a declared
multinomial law with the same fixed December 2023 stock shares.

`sample_initial_counts(shares, n=..., seed=...)` draws n categorical outcomes
using exact rational integer weights and a dedicated local initialization RNG.
Allowed n is 20, 40 or 100. The three shares must be nonnegative, sum exactly
to one, and fit the existing 32-bit exact-input budget. Thus the categorical
common denominator is at most 96 bits (within the 128-bit sampler cap), and
analytic powers at n=100 have at most 3,200-bit denominators. No floating-point
probability sampling, global RNG or unbounded person loop is used.

`initial_count_moments` returns exact conditional multinomial quantities:

```
E[count_i] = n p_i
Cov(count_i, count_j) = n (p_i 1[i=j] - p_i p_j)
P(count_i = 0) = (1-p_i)^n
```

These moments are not uncertainty in the source estimates, an empirical
posterior, or evidence that actual residents are independent draws.

## One composition and one path per run

`sampled_ensemble` takes one generative configuration, a declared ownership
scenario and admission rule, and 2..32 explicit (initialization, dynamics) seed
pairs. Initialization seeds must each be unique; dynamics seeds must each be
unique; the two seed sets must be disjoint. Sorting pairs makes report order
reproducible. Unique pseudorandom seeds do not prove stochastic independence.
Changing only the dynamics seed cannot alter that run's initial counts.

Realized integer counts feed the existing deterministic cohort constructor.
Because the masses are already integer counts summing to n, Hamilton assignment
preserves them exactly. Balanced or E-first assortative ownership and fixed
round-robin state priorities then follow the previous conventions, including
integer remainder ties and priority associations. Both owners retain n/2
initial residents even when a state is absent. Individual initial draws are
exchangeable only for the aggregate count law; no observed ownership or
priority joint distribution is recovered.

One separately seeded dynamics path then evolves that roster. Whole-run fiscal,
occupancy and departure vectors feed the existing exact sample mean/covariance
and conditional MCSE estimator. Variation now includes both initialization and
dynamics, conditional on fixed source shares and all scenario parameters. There
are no repeated paths nested within a sampled roster and no within-roster
pseudoreplication. Initialization plus dynamics work is bounded by
runs × n × (1 + max(1,ticks)) ≤ 20,000, alongside simulator caps.

The report records both seeds, sampled counts, owner-state tables, roster and
trajectory hashes, run outcomes and the fixed generative configuration hash.
Count sample means/covariances are retained beside exact multinomial moments
as descriptive diagnostics, with no stochastic closeness test or seed selection.

## Retained source-linked demonstration

```
python -m empirical.v24.sampled_initial_cohort --output /tmp/initial-samples.json
python -m unittest discover -s tests -p test_sampled_initial_cohort.py -q
```

The runner uses n=20, six opportunities, capacity 5, and sixteen declared seed
pairs (i,1000+i), i=0..15. Source shares, pooled 2022–2023 core, rewards 6/1/2,
gain 40, discount 19/20, rolling horizon 12, noise 1/10 and initial HH remain
fixed. Balanced/assortative ownership and priority/lottery are compared without
claiming matched causal contrasts from reused seeds.

The exact initial U-absence probability is about 0.6200, unlike Hamilton's
certain omission. Twelve of the sixteen sampled compositions have no initial
U. Sample count means are 12.5 / 0.25 / 7.25 versus exact means about
12.0197 / 0.4723 / 7.5080. These finite-sample discrepancies are reported, not
used to accept/reject the simulator or choose seeds. Future valid 2024 changes
leave the full assessment unchanged; source-file provenance still records the
actual retained input file.

This adds an explicit initialization scenario, not a more empirically correct
population. CPS stock margins do not identify independent sampling, ownership,
affordability, fiscal returns or institutions. Earlier transition-core
forecasts lost to persistence. No causal, welfare or whole-society validation
follows from exact sampling or the analytic oracle.

Tests cover integer tickets, analytic covariance/absence and deterministic
extremes, count/owner margins, stream separation, unchanged fixed simulator
reconstruction, exact zero-variance accounting, seed/input/work guards,
future-data invariance, report reproduction and protected CLI outputs.
