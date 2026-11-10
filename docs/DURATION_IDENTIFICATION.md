# Sharp duration-survival bounds from stationary aggregate rows

The [renewal-equilibrium diagnostic](STATIONARY_DURATION_LABOR.md) constructs two
models with the same stationary transition rows and different spell survival.
This extension quantifies the entire **pointwise identification region** for
prevalent first-exit survival under a specified stationary exit rate. It also
shows exactly how an additional hard maximum-duration assumption narrows it.

These are exact conditional model bounds, not empirical uncertainty intervals,
measured unemployment durations, causal effects or evidence of stationarity.
No default, historical evidence, source snapshot or Lean theorem is changed.

## API and admissible class

```python
from fractions import Fraction as F
from institutional_lab.duration_identification import prevalent_survival_bounds

unrestricted = prevalent_survival_bounds(F(2, 5), horizon=12)
capped = prevalent_survival_bounds(F(2, 5), horizon=12, maximum_duration=4)
```

Inputs are an exact `int` or `Fraction` exit probability `0 < e <= 1`, an integer
horizon `0..12`, and an optional positive integer maximum duration `H`. Booleans
and floats are rejected. Rate numerators/denominators and the cap have a 128-bit
budget. A cap below `1/e` is infeasible and raises `ValueError`. The calculation
uses sparse distributions, so even a large feasible cap does not allocate an
array of that size. Rationals serialize as strings.

The admissible class is **all positive-integer spell lengths L with finite mean
mu = 1/e**, sampled at renewal equilibrium conditional on being in the state.
This is broader than the existing API's at-most-12-age schedules with a constant
infinite tail. Absorbing states (`e=0`) are outside the class. A spell includes
its first occupied period. `R(t)` means no first exit during the next `t`
transitions from a prevalent spell; returns do not count as survival. It is not
new-spell survival `Pr(L>t)` or endpoint retention.

The cap is a hard restriction `L <= H`, not administrative censoring, an observed
maximum in a sample or the reported forecast horizon. Its feasibility does not
make it empirically justified.

## Derivation and sharpness

In a stationary renewal population, each spell contributes `L` occupied periods
and one exit. Thus its aggregate exit probability is `e = 1/E[L]`. A spell of
length `L` contributes exactly `(L-t)+` positions from which the next `t`
transitions contain no exit. Therefore

`R(t) = E[(L-t)+] / mu`, with `R(0)=1`.

For integer `t >= 1`, convexity gives the sharp lower bound

`R(t) >= max(1 - t*e, 0)`.

Put mass on `floor(mu)` and `ceil(mu)` with mean `mu` to attain it. If `mu` is
an integer, use the point mass at `mu`. This same distribution attains all the
reported integer-horizon lower bounds simultaneously.

Without a duration cap, `(L-t)+ <= L-1` gives the sharp upper supremum

`R(t) <= 1-e`.

At `t=1` the value equals `1-e` for every admissible law. At `e=1` it is zero
for all positive horizons. **For `e<1` and `t>1`, the upper endpoint is not
attainable:** some positive mass must have `L>1`, where the inequality is strict.
It is approached by the finite-support family

`Pr(L=H) = (mu-1)/(H-1)`, `Pr(L=1) = 1-Pr(L=H)`, as `H -> infinity`.

The unrestricted output includes one `upper_approach_example` with
`H=max(ceil(mu), horizon+1, 2)`. It is an illustration, not an optimizer or a
selected estimate. For fixed `t>=1` and `H>=t`, its gap below the supremum is
`(1-e)*(t-1)/(H-1)`.

Under a specified feasible integer cap `H>1`, the convex chord on `[1,H]`
gives the sharp attained upper bound

`R(t) <= (1-e) * max(H-t, 0)/(H-1)` for `t>=1`.

The two-point family above, at that cap, attains all upper bounds. If `H=1`,
feasibility forces `e=1` and every positive-horizon survival is zero. Both
bounds are zero at or beyond the cap. Mixing equal-mean attaining laws fills
every scalar value between the capped endpoints. In the uncapped case it
fills every scalar value below the nonattained upper endpoint.

Outputs distinguish `upper_supremum` from `upper_attained`, include the sparse
new-spell PMFs and their resulting prevalent survival, and check their means
and endpoint identities. These are **pointwise sharp** regions, not permission
to choose arbitrary values independently at different horizons. Valid survival
curves obey monotonicity and discrete convexity across horizons.

## Compatibility with all aggregate rows and stationary state shares

For an irreducible E/U/N transition matrix `P` with positive row exit rates,
let `e_i=1-P_ii` and choose each new-spell duration law to have mean `1/e_i`.
Choose its exit destination independently of duration, in proportions
`Q_ij=P_ij/e_i` for `j != i`. If `pi` is the invariant law of `P`, the embedded
entry weights are proportional to `pi_i*e_i`. Weighting by mean duration
recovers `pi`; aggregate off-diagonal flows are `pi_i*P_ij` and the full
one-step state joint is unchanged. Consequently the sharp laws can retain the
same rows, stationary shares and one-step flows, not only one isolated mean.
This is an existence construction, not a claim that destination is independent
of duration in real data, or that observed CPS stocks equal `pi`.

## Retained development diagnostic

```sh
python3 -m empirical.v24.duration_identification_diagnostic --output runs/duration-bounds.json
python3 -m unittest discover -s tests -p 'test_duration_identification*.py' -v
```

The [retained report](../validation/duration_identification_diagnostic/development.json)
uses unchanged Jan2022-Dec2023 pooled CPS rows. For U it imposes mean new-spell
length **1.881865 model periods** and one-step prevalent survival **0.468612**.
At two steps the unrestricted identified interval is **[0, 0.468612)**. The
constant-hazard implication **0.219597** is only one possible value.

The report also uses arbitrary caps equal to 1, 2 and 10 times the smallest
feasible integer cap for each state. U caps of **2, 4 and 20** give two-step
upper bounds **0, 0.312408 and 0.443948**, respectively, each attained and with
lower bound zero. These large differences illustrate assumption sensitivity;
none of these caps is estimated, preferred or validated by observed durations.
A geometric constant-hazard law with `e<1` has unbounded support and is not an
admissible reference under a finite cap.

The CLI verifies frozen source bytes, records source and fit hashes, rejects
existing outputs and resolved paths within empirical/historical trees, and
never downloads fresh observations. The fit validates the full file but uses
only the stated development months. Revised data are not authenticated as-of
vintages. Bounds treat rounded aggregate input rates as exact; they quantify
neither sampling error nor model misspecification. Source aggregation, labor
measurement, population scope, heterogeneity and calendar nonstationarity remain
unresolved. Labor-state spells are not job spells. Exact arithmetic, tests and
the algebra here are not machine-checked formal proof certificates.
