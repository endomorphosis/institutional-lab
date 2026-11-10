# Equilibrium spell ages and aggregate non-identification

The separate `institutional_lab.stationary_duration_labor` API derives the
invariant age mix from stipulated age-specific E/U/N transitions. The earlier
[compatibility diagnostic](DURATION_CALIBRATION_DIAGNOSTIC.md) supplies age
weights externally and shows that initial compatibility need not persist.
This extension asks a different question: **does enforcing renewal equilibrium
identify spell durations from aggregate transition rows? It does not.**

This is a closed semi-Markov model calculation and a constructed counterexample,
not evidence that CPS labor transitions are stationary or duration-calibrated.
No default model, historical forecast or source data are changed.

## API and the infinite tail

```python
from fractions import Fraction as F
from institutional_lab.stationary_duration_labor import stationary_duration_labor

P = ((F(1, 2), F(1, 3), F(1, 6)),
     (F(1, 4), F(1, 2), F(1, 4)),
     (F(1, 3), F(1, 3), F(1, 3)))
result = stationary_duration_labor((P, P), horizon=12)
```

Supply one to twelve exact rational 3-by-3 stochastic matrices. Matrix one acts
at spell age one; a stay increases age and a switch starts age one in its new
state. **The final matrix repeats forever**, including all ages beyond its
index. Thus `(P, P)` has classes `[age 1, age 2+]`, not a two-period cutoff.
One supplied matrix has a single `[age 1+]` class. This tail convention is
specific to this API; the finite-horizon prevalent-duration APIs still require
explicit matrices for the ages they reach.

The API requires positive exit probabilities in every final row, even if an
earlier certain exit makes that tail unreachable, and an irreducible embedded
three-state jump chain. Reducible schedules and absorbing tails raise
`ValueError`, because they are outside this API’s supported full-state equilibrium class. Other
invalid types, dimensions, row normalization or exact-arithmetic budgets also
raise. Input cells are `int` or `Fraction`, excluding booleans and floats, with
a 128-bit numerator/denominator budget. Derived results have a 12,000-bit
budget. Inputs are not mutated. Outputs serialize rationals as strings.

The optional integer horizon is 0..12 and limits only the displayed survival
curves, **not** the equilibrium or duration moments. Each curve includes step
zero. `new_spell` starts at age one; `prevalent_spell` starts from the derived
equilibrium age law conditional on the specified state. Both record no first
exit, excluding returns. Labor-state spells are not job spells.

## Exact renewal calculation

Let `K` be the final supplied age, `p_i(a)` the stay probability in state `i`,
and `S_i(a) = Pr(L_i >= a) = product(p_i(b), b < a)` for a newly entered spell.
`L_i` counts occupied model periods, including the first period at age one.
The source diagnostic imposes one source month per step without estimating
actual elapsed spell durations.
Then the expected visits per spell are `S_i(a)` for `a < K` and
`S_i(K)/(1-p_i(K))` for the open tail. Their sum is mean spell length `mu_i`.

Dividing these visits by `mu_i` gives equilibrium ages conditional on state.
The embedded jump row is the visit-weighted sum of each off-diagonal
age-specific transition cell. It sums to one and has zero diagonal. If `nu`
is this jump chain's invariant distribution, the calendar-period state share
is `pi_i = nu_i * mu_i / sum_j(nu_j * mu_j)`. `nu` describes entries at jump
times, not calendar-period state shares or observed CPS exposures.

The implementation obtains `nu` from the three directed spanning-tree weights
and checks its invariant equation. It also independently advances the full
state/age-class joint law and checks that it is unchanged, and reconciles
incoming/outgoing aggregate flows. Age-dependent exit destinations are allowed;
they need not have the same proportions at every age.

For exact moments, let `A_i = sum_a a*S_i(a)`. The open-tail contribution is
`S_i(K) * [K/(1-p_i(K)) + p_i(K)/(1-p_i(K))^2]`. Then:

- `E[L_i^2] = 2*A_i - mu_i` and `Var(L_i) = E[L_i^2] - mu_i^2`.
- Mean age in a prevalent spell is `A_i/mu_i`. This includes exact ages inside
  the open tail, not the class label `K` for everyone in that class.

Irreducibility establishes the unique invariant distribution, not convergence
from every initial distribution. Periodic cycles are accepted. No unproved
mixing-rate or empirical-stationarity claim is made.

## A stationary observational-equivalence witness

For each row of an irreducible target matrix, let the exit probability be
`e = 1-P_ii`, with `0 < e < 1`, and retain off-diagonal destination proportions
`P_ij/e`. Compare:

1. **Constant:** exit hazard `e` at every age.
2. **Early exit:** exit hazard `(1+e)/2` at age one and `e/2` at every later age.

Both have mean new-spell length `1/e`. Both have equilibrium conditional class
masses `[e, 1-e]` on `[age 1, age 2+]`; their **exact ages within the open tail
are different**. Both reproduce the same aggregate transition row, the same
embedded destination row, the same stationary state shares and the same
one-period joint state-flow distribution. This equality is for normalized
stationary model flows, not a reconstruction of the observed survey flow
counts or observed origin stock shares.

Yet for `t >= 1`, constant new/prevalent no-first-exit survival is `(1-e)^t`.
Under early exit, new-spell survival is
`(1-e)/2 * (1-e/2)^(t-1)` and prevalent survival is
`(1-e) * (1-e/2)^(t-1)`. The prevalent two-step difference is `e*(1-e)/2 > 0`.
The new-spell variance triples from `(1-e)/e^2` to `3*(1-e)/e^2`, despite the
same mean duration. Thus aggregate stationary rows, state shares, one-step
flows and mean spell lengths still do not determine duration timing.

The retained [development report](../validation/stationary_duration_diagnostic/development.json)
applies this algebra to the unchanged Jan2022-Dec2023 pooled CPS rows. For U:

- Both constructed schedules have mean new-spell length **1.881865 model
  periods** and one-step prevalent survival **0.468612**.
- Constant versus early-exit prevalent two-step survival is **0.219597 versus
  0.344105**; new-spell variances are **1.659550 versus 4.978649 periods squared**.
- Mean prevalent ages are **1.881865 versus 2.763729 periods**.

These are model implications, not estimates of observed unemployment durations.
The common stationary state shares, approximately `(0.606756, 0.022638,
0.370606)`, are derived from the model; they are not set to the pooled observed
origin exposures. No assertion is made that actual source stocks have these
shares or that either constructed schedule fits every source month.

## Reproduce and interpret

```sh
python3 -m empirical.v24.stationary_duration_diagnostic --output runs/stationary-duration.json
python3 -m unittest discover -s tests -p 'test_stationary_duration*.py' -v
```

The CLI verifies the retained source bytes, records the full CSV and fit hashes,
and rejects existing outputs and resolved paths inside empirical or historical
trees. It does not download new observations or overwrite historical evidence.
The fitting routine validates the complete file but pools only Jan2022-Dec2023
core flows. Changing valid post-2023 or Dec2021 flow values does not alter
`evaluate`; the CLI still verifies and hashes the whole retained file. Revised
vintage data are not an authenticated as-of snapshot.

The report is a constructed non-identification example using inspected
development inputs, not a prospective evaluation, duration estimator, sampling
distribution, confidence interval, causal effect or whole-society validation.
Infinite-tail extrapolation and closed-population equilibrium are explicit
assumptions. Scope changes, subgroup selection, heterogeneity and labor-state
measurement errors remain unidentified. Rational arithmetic is exact for the
supplied rounded numbers and assumptions, not exact population probabilities.
Executable checks and the algebra above add **no Lean theorem**.
