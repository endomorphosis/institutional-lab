# Higher-order check of the stable move-month propensity benchmark

This report asks whether the earlier feasible two-point stable propensity
benchmark, set using only monthly rates and pooled joint pairs, also reproduces
the count histogram. It reuses the frozen matched December complete-record
adult domain in the 2023 SIPP release (2022 reference year): 32,006 people
across all four panels, one December primary person weight each. The count
K measures February–December edited flagged months, not the number of actual
moves, and does not include January. Missing or suppressed histories were not
coded as no moves. See [COUNT_BENCHMARK.md](COUNT_BENCHMARK.md) and
[LAG_PAIRS.md](LAG_PAIRS.md) for the source, universe, and weighting rules.

## Fit and check

Use the eleven weighted marginal rates q_i and the pooled unordered pair
sum J. The inherited multiplier M is J divided by the sum of q_i q_j over
i<j. A positive independent pair sum is required to identify M, and the
specific construction requires M≥1 and M max(q_i)≤1. Draw A=M with probability
1/M and A=0 otherwise; conditional on A, draw independent flags with
probabilities A q_i. The count law is the Poisson-binomial distribution with
rates M q_i, multiplied by 1/M, plus a zero-count atom of mass 1−1/M.
The calculation checks probability mass, first and second factorial moments
exactly. The monthly independent comparator sets A=1. Neither fit uses the
third factorial moment, any or repeat share, or full histogram as targets
to match. These are checks of a model fitted to lower-order summaries of
the **same data**, not a holdout.

| Quantity | Observed | Monthly independent | Stable two-point |
|---|---:|---:|---:|
| Mean K | .101914574 | .101914574 | .101914574 |
| Share K≥1 | .092107984 | .097342371 | .091984238 |
| Share K≥2 | .009163974 | .004447436 | .009328575 |
| E[K(K−1)] | .021114844 | .009398550 | .021114844 |
| E[K(K−1)(K−2)] | .005154282 | .000776442 | .003918890 |

The stable two-point construction is much closer on any/repeat than the
monthly independence benchmark, but understates the third factorial moment
by .001235392 (about 24% of the observed value). Neither model reproduces the
entire count distribution exactly. Repeated flagged months and ordered triples
are distinct targets, not interchangeable measures of real moves.

## A necessary bound, not a class rejection

For any nonnegative stable multiplicative A normalized to E[A]=1, with
conditional independence and feasible probabilities A q_i∈[0,1], fitting
the same pooled pair sum forces E[A²]=M. The nonnegative quantity
E[A(A−M)²] expands to E[A³]−M². Thus E[A³]≥M², with equality exactly when A is
supported on zero and a single positive value M (including M=1 degenerate).
This gives the bound

E[K(K−1)(K−2)] ≥ 6 M² Σ_(i<j<k) q_i q_j q_k.

It applies to the specified stable multiplicative class, not arbitrary
heterogeneity or dependence. The feasible two-point fit attains it. If
fewer than three months have positive marginal rates, the triple bound is
zero. Here the observed third factorial moment is **above** the bound, so
this necessary check does not rule out the broader class and does not show
that another member matches the full count distribution. Every member of this
scalar class predicts the same constant pair multiplier, so the previous
exact lag-shape discrepancies still apply. Neither is a statistical rejection. A discrepancy
would be a plug-in descriptive mismatch, not a design-based population
rejection. Sparse high counts, editing, selection and sampling variation
matter; no p-value, population CI, causal dependence, feasible institutional
exit, or simulation tick conversion is inferred.

## Reproduction

Run `python3 -m empirical.sipp_mobility.propensity_counts`. Only the two
hash-pinned previously audited aggregate receipts are used; the cohort, count
mass and monthly mass must reconcile. No person-level records are read or
added. The report retains all three exact distributions and moment differences.
