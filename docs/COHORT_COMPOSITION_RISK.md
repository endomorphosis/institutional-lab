# Independent-resident labor composition moments

This separate exact API quantifies finite-cohort **model variation**, not the
observed forecast discrepancy assessed previously. It has no exits, admission,
owner policies, common shocks or endogenous fiscal decisions. It must not be
used as the variance of a coupled institutional simulation.

`institutional_lab.cohort_composition_risk.composition_moments(counts, p, P, h)`
accepts three nonnegative integer counts totaling 1..100, exact normalized
source shares p, a fixed exact E/U/N transition matrix and horizon 0..12.
Rows of P have the existing 32-bit input cap; shares have a 128-bit cap and
derived quantities a 12,000-bit guard. The public API accepts arbitrary fixed
integer counts; only this runner specifically uses Hamilton counts.

Let T = P^h, row T_i the endpoint distribution conditional on initial state i,
and q_i = n_i/n. Residents independently follow the same fixed matrix.

## Fixed initial counts

```
E[C] = sum_i n_i T_i
Cov(C) = sum_i n_i (diag(T_i) - T_i T_i^T)
E[C/n] = qT
Cov(C/n) = Cov(C)/n²
```

At h=0 or under identity transitions, fixed counts have zero endpoint variance.
An absent initial state does not preclude entering that state later.

## IID initial states from fixed source shares

If each resident independently draws an initial state from p, its endpoint
state distribution is r = pT. Hence endpoint counts are multinomial:

```
E[C] = nr
Cov(C) = n (diag(r) - rr^T)
Cov(C/n) = (diag(r) - rr^T)/n
```

This is randomness from a stipulated initialization and transition law, not
uncertainty in the published source shares, survey sampling error, empirical
posterior, parameter uncertainty or a confidence interval for observed stock
shares. Exact probabilities do not make the modeling assumptions true.

## Law of total covariance: compare matched initial laws

Conditioning on random initial counts under p gives:

```
within = n sum_i p_i (diag(T_i) - T_i T_i^T)
between = n (sum_i p_i T_i T_i^T - rr^T)
iid covariance = within + between
```

Both within and between are positive semidefinite, with exact zero row sums.
The within term is the expectation of conditional covariances under random
initial counts; it does not simulate fractional people. Symmetry, all principal
minors and the exact decomposition residual are checked without clipping.

Hamilton q generally differs from source p. Consequently iid(p) covariance
minus fixed(Hamilton) covariance is **not** necessarily positive semidefinite,
and cannot be called solely the extra initialization contribution. The API
separately reports the signed fixed-minus-within covariance adjustment and
qT−pT mean difference. Only matched source-weighted within/between terms support
the total-covariance interpretation. A test explicitly exhibits a negative
variance difference when initial laws differ.

## Source-linked assessment

```
python -m empirical.v24.cohort_composition_risk --output /tmp/composition-risk.json
python -m unittest discover -s tests -p test_cohort_composition_risk.py -q
```

The runner retains n=20/40/100 Hamilton initial counts and horizons 1/3/6/12
from the same December 2023 stock shares and frozen pooled 2022–2023 matrix.
Every case reports exact expected counts/shares, count/share covariance and
matched total-covariance decomposition. No future observation enters these
moments; valid 2024 perturbations leave the assessment unchanged.

The preceding observed-share development evaluation is linked by retained
report hash. Its discrepancy is a different quantity. These analytic model
variances are not probability intervals around the observed US population,
and no claim is made that empirical errors should lie within a multiple of
model standard deviation. There is no causal, institutional, convergence or
whole-society validation claim.

Tests independently enumerate both residents' full two-step paths, including
IID initial states, and reconstruct count mean/covariance. They also cover
h=0, identity/deterministic transitions, share scaling, matching and mismatching
initial compositions, input/reduced-result-budget guards, source chronology,
report reproduction and safe CLI output. Historical behavior is unchanged.
