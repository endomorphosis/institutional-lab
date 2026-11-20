# A monthly opportunity benchmark for the observed SIPP signal

The previous selected-domain repeat proportion alone can be matched by many
mechanisms. This report adds the whole edited-month count distribution and asks
whether a simple independent-opportunity benchmark also matches its mean,
any-move proportion, and repeat proportion. It is an **in-sample descriptive
model check**, not a statistical rejection of independence or a calibrated
institutional-exit mechanism.

## Frozen observable and domain

We reuse the exact `CONDITIONAL_RATIO.md` matched December complete-record
adult domain, across all four contributing panels of the 2023 release
(reference year 2022). Each person contributes their December WPFINWGT exactly
once. Membership requires a December match, domestic in-frame status and age
at least 18 in December; all twelve monthly records must satisfy the existing
domestic/frame/household-status conditions, with valid edited mover/allocation
flags in February–December. Missing histories are excluded, not treated as
nonmovers. The already documented unmatched primary records are excluded by
definition; their zero primary weights do not supply missing replicate weights.

For month m=February,…,December, Y_m is one if TMOVER is 2–7 and zero if it is
1. Define K=sum(Y_m), from zero to eleven. January is not an opportunity here.
K counts **flagged months**, not necessarily actual moves: repeated moves within
a month are not enumerated and edited/imputed records remain included. No
conversion from simulator ticks to calendar months is supplied. The
[official SIPP guide](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2023_SIPP_Users_Guide_AUG26.pdf)
describes monthly reference records, the edited mover signal and January
limitations (pp.33,60–61). The weighting and selection cautions in the prior
reports remain in force.

## Two explicitly restricted mechanisms

Let H_k be the retained primary-weight share with K=k. Let q_m be the weighted
marginal mean of Y_m. All calculations below are exact rational arithmetic.

1. **Homogeneous independent opportunities:** Y_m independently follows
   Bernoulli(p), with p fitted to the observed mean K divided by eleven. The
   count distribution is Binomial(11,p). In particular, predicted any is
   1−(1−p)^11 and repeat is 1−(1−p)^11−11p(1−p)^10.
2. **Month-specific independent opportunities:** Y_m independently follows
   Bernoulli(q_m), with each marginal fitted separately. The count distribution
   is the coefficient sequence of product_m[(1−q_m)+q_m z], computed by exact
   convolution. This permits month-specific rates, but not person heterogeneity
   or dependence between a person's monthly signals.

Both fits reproduce mean K by construction. Neither fit uses the observed
repeat share to choose a parameter. We retain every predicted count probability,
observed-minus-predicted any/repeat/mean/factorial-second moment, and every
monthly marginal. The factorial-second moment E[K(K−1)] is the sum of ordered
pairwise joint flag probabilities. Under independent opportunities it is
(sum q_m)^2−sum q_m²; under the homogeneous benchmark it is 110p².

A discrepancy is a failure to reproduce these retained weighted descriptive
moments exactly, **not** a sampling-distribution p-value. Even an underlying
independent process can produce a finite-sample discrepancy. We do not derive
a design-based uncertainty distribution for fitted-model discrepancies or
correct selection into complete records. The code returns no p-value.

## Retained comparison

The domain contains 32,006 people. Its unweighted counts for K=0,…,11 are
`29334, 2391, 262, 16, 3, 0, 0, 0, 0, 0, 0, 0`. Weighted comparisons are:

| Moment | Observed | Homogeneous independent | Month-specific independent |
|---|---:|---:|---:|
| mean | 0.101914573991 | 0.101914573991 | 0.101914573991 |
| any | 0.0921079837217 | 0.0973222252091 | 0.097342371027 |
| repeat | 0.00916397383377 | 0.00446589402747 | 0.00444743606364 |
| factorial_second | 0.021114844051 | 0.00944234581077 | 0.00939855028941 |

Values above are rounded displays of retained exact fractions. Mean is fitted,
not an independent validation target. Both independence benchmarks predict
a substantially lower share of people with repeated flagged months and a
higher share with any flagged month than observed at the same mean. Allowing the observed month-specific
rates does not close that discrepancy. This is descriptive concentration of
flags within people relative to the two restricted benchmarks, not proof of
true serial dependence or of any particular source of heterogeneity.

## What a model would need to explain

A future compatible simulator observer could produce these eleven monthly
binary signals on the same declared person domain and expose its distribution
of K. Matching only the repeat proportion is insufficient: the mean, any share,
full histogram and monthly marginals impose additional observable restrictions.
Before comparing a simulator, it must supply real calendar and residential
measurement semantics rather than treating an arbitrary site transition or
tick as a survey move/month.

This comparison does not identify why the signals differ from an independence
benchmark. Heterogeneous person propensities, correlated moves, editing,
selection, or other mechanisms can change the count distribution. It does not
identify actual admission capacity, voluntary exit feasibility, institutions,
causal effects, welfare, or population prevalence. The data were already
inspected; there is no new holdout. Tests include a deterministic seasonal
example and an all-or-none shared latent state to illustrate why the two
benchmarks impose distinct assumptions, not to explain the observed data.

## Reproduction

Run `python3 -m empirical.sipp_mobility.count_benchmark PRIMARY_DIR REPLICATE_DIR`.
Fresh primary records and replicate joining keys are read from hash-pinned
archives; eligibility uses the frozen collapse function. The prior conditional
ratio receipt is hash-pinned, and domain/repeat counts and weighted numerator
and denominator must agree exactly. Earlier sources, reports and code remain
unchanged. Only aggregate histogram/month masses are retained; no respondent
records or identifiers enter git. CI tests independently enumerate small binary
paths, check exact fits and scale invariance, guard invalid inputs, and replay
retained arithmetic. Full real-file replay is separate from ordinary CI.
