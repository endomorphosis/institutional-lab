# Fixed-period female replacement diagnostic

This diagnostic combines existing female mortality and fertility inputs into a
newborn-cohort renewal calculation. It does not fit new parameters, inspect 2025
outcomes, change default demographic forcing, or modify the integrated society
engine. Run `python3 -m empirical.v20.replacement` to reproduce
`validation/demographic_replacement/report.json`.

## Defined model

Let l(a) be female survival from birth to age a under annual death probabilities
qx converted to a constant within-year force h=-log(1-qx). Let m(a) be expected
births per female-year and f=1000/2045 the existing adapter's rounded female share
of births. Define:

    R0 = integral from 0 to 50 of l(a) * m(a) * f da
    1  = integral from 0 to 50 of exp(-r*a) * l(a) * m(a) * f da

R0 is expected daughters per synthetic newborn girl under stationary period
rates. The real root r is the renewal model's intrinsic rate per year; exp(r) is
its annual multiplier. These are not observed national growth rates or actual
cohort lifetime reproduction. Initial population counts are not used, so current
age structure, momentum, migration and transient population growth are absent.

The table schedule uses the existing 2024 age-bin rates. The second schedule
uses the previously frozen 2024 fitted curve for ages15..44 and retains empirical
edges10..14 and45..49. Fertility is zero outside10..49. As in the existing adapter,
the45+ birth numerator is assigned to its45..49 denominator bin, a reporting
proxy rather than an identified individual-mother hazard. Source files are
verified against the retained manifest; the manifest and frozen fit byte hashes
are recorded. Local integrity checks do not independently authenticate extraction.

For each numerical cell starting at a, with width d, constant h and fertility m,
the discounted contribution is exactly:

    f*m*l(a)*exp(-r*a) * d * exprel(-(h+r)*d)
    exprel(z) = (exp(z)-1)/z, with exprel(0)=1

The table integral is exact under these piecewise-constant assumptions, apart
from floating-point arithmetic. The fitted curve is approximated by cell-midpoint
constant rates at12,24 and48 steps per year. These are numerical refinements, not
new fitted models or uncertainty intervals. A log-sum-exp calculation and stable
log-exprel expression avoid overflow when bracketing negative roots. The Laplace
transform is strictly decreasing for positive fertility supported at positive
ages, so bisection identifies its unique real root. The tiny returned bracket is
a floating-point bracket, not an interval-arithmetic certificate or Lean proof.

Zero fertility returns R0=0 and no finite root. Extreme mortality can underflow
the reported R0 to zero despite a positive schedule; log_R0 remains available,
with a finite root. An unrepresentable replacement multiplier is null. A null
root for zero fertility is not zero growth.

## Retained results

| Schedule,48 steps/year | R0 | r per year | Uniform replacement multiplier |
|---|---:|---:|---:|
| Empirical table |0.77042938|-0.00863985|1.29797750|
| Fitted interior |0.77697441|-0.00835339|1.28704367|

Both stationary schedules are below replacement. The fitted curve slightly
raises expected daughters and makes the negative intrinsic rate less negative;
this is not evidence that it forecasts better. Earlier retrospective fertility
assessment remains unchanged. Across12→48 steps, table R0 is unchanged to shown
precision and fitted R0 changes by about0.00000061. That small numerical change
says nothing about source uncertainty or model misspecification.

The uniform replacement multiplier is1/R0: it rescales every fertility cell,
including empirical edge cells, with mortality held fixed. It is an algebraic
scenario, not a feasible intervention, policy recommendation or parameter refit.
No claim about household behavior, institutional effects, genetic fitness or ESS
follows from this demographic renewal model.

## Checks

Tests compare exact constant-hazard integrals, a zero-growth replacement case,
fertility/mortality/sex-ratio monotonicity, extinction and extreme log-space cases,
malformed inputs, population-count independence, mutation detection and retained
report reproduction. Independent review reconstructs the results separately.
The engine's finite-population projection has its own discretization and timing;
this module does not assert an exact spectral equivalence to that implementation.

[Age-specific renewal sensitivity](RENEWAL_SENSITIVITY.md) gives local
fertility-bin and female mortality-hazard derivatives, with explicit units and
without interpreting them as policy effects.

[Remaining reproductive value](REPRODUCTIVE_VALUE.md) applies age-specific
conditional daughter-production weights to current female counts. This is
demographic accounting, not welfare or a population forecast.
