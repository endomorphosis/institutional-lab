# Equal numbers of reviewed cases need not fit equal budgets

The [Colorado export reconciliation](../empirical/colorado_audit_exports/README.md)
records 191,363 card-contest rows across 5,553 distinct county/card keys.
This experiment uses only the observed multiplicity histogram in the second
export. It does not simulate or validate the Colorado audit itself.

Take a uniform fixed-size sample of 100 keys without replacement from the
observed roster. For each selected key assume a setup charge of 10 synthetic
work units and one unit for each of its comparison rows. Complete all selected
cases; no costly case is skipped, substituted or partly reviewed after a budget
is reached. This is a matched workload check: the only difference from the
mean-only proxy is that actual multiplicities vary instead of every case
costing the same mean amount. Sampling does not depend on governance labels.

The exact expected cost is 24,689,300/5,553 ≈ 4,446.1 units. Feasible size-100
workloads range from 1,120 to 5,809 units, given the retained roster. At equal
sample size the setup charge is identical and the difference comes entirely
from comparison rows. Under simple random sampling, if `σ²` is the population
variance of comparison counts with denominator `N`, the variance of total
work for `k` cases is `k(N−k)σ²/(N−1)` for `N>1`. This follows from the
inclusion probabilities `k/N` for a single key and `k(k−1)/(N(N−1))` for a pair.
The single-key roster and empty sample have zero variance.

| Synthetic work budget | Mean-only proxy | Complete draws fitting, out of 4,096 |
| ---: | --- | ---: |
| 4,400 | Does not fit | 1,455 (35.5%) |
| 4,450 | Fits | 2,098 (51.2%) |
| 4,700 | Fits | 4,030 (98.4%) |

These shares are seeded simulation frequencies, not exact fit probabilities
or a forecast. Lean proves the setup-cost decomposition and checks two
same-size witnesses on opposite sides of the 4,450 budget. Python connects
the witnesses to the observed histogram, calculates the exact moments,
and replays seeded draws. The empirical input is a count distribution,
not a measured time or cost distribution. The published selection process,
dependence structure, and staffing are not reproduced. There is no
extrapolation from these cards to all ballots, election-risk calculation,
or evidence for or against a regime.

For later matched institution comparisons, hold the work budget and the
sampling rule fixed, and report both completed cases and comparison workload.
Matching only the expected cost can hide a material chance that a fixed
sample cannot be completed.

Regenerate with CPython 3.12:
`python -m validation.audit_workload_budget.assay`.
