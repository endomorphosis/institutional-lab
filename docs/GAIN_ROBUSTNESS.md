# Do decision rankings survive a different gain distribution?

The earlier decision diagnostic averaged uniformly over extraction gains0..6.
This addition retains the **entire exact common-gain comparison**, rather than
assuming that distribution is observed or uniquely appropriate. Receipt mapping
6/1/2, discount19/20, one-period timing and the stipulated departure response stay
fixed. This complements, but does not jointly optimize with, receipt robustness.

Run `python3 -m empirical.v24.gain_robustness` to reproduce
`validation/gain_robustness/report.json`. All24 endpoints, three states, three
method pairs and both previous state weightings remain. No source, default,
forecast or earlier report changes.

## Why thresholds require one-sided limits

A forecast retains when predicted retention value p is at least gain g. Otherwise
it extracts and the resident departs. Under target expected retention value v,
evaluated payoff is v or g respectively. Since the same expected-value comparator
is used for both forecasts, their regret difference is simply:

    regret(first) - regret(second) = payoff(second) - payoff(first).

This function can **jump at a forecast threshold**. The tie uses retain, so the
value at a breakpoint need not equal the limit immediately above it. Treating the
curve as continuous, interpolating a coarse grid, or reporting only integer gains
can miss adverse decisions.

The solver collects all prediction thresholds plus0 and6, evaluates each exact
breakpoint, and derives an affine expression on every open interval. Infimum and
supremum include both one-sided limits. Each reported witness states whether its
bound is attained and whether a limiting gain is approached from above or below.
A flat interval provides an attained midpoint witness. Exact rational arithmetic
preserves all ties; a limiting bound is not silently presented as an achievable
point value. Integrating the intervals reproduces the previous uniform-gain score
difference exactly; isolated point values have zero uniform integral weight.

## Retained results

Differences below are first minus second regret. Negative favors the first.
All six comparisons change sign over the declared gain interval:

| Weighting; first / second | Infimum | Supremum |
|---|---:|---:|
| Equal-state; lagged / pooled |−0.015853010|+0.002602347|
| Equal-state; lagged / identity |−0.500511000|+0.004405305|
| Equal-state; pooled / identity |−0.500511000|+0.018371435|
| Origin-stock; lagged / pooled |−0.001510941|+0.000829604|
| Origin-stock; lagged / identity |−0.092939435|+0.000959860|
| Origin-stock; pooled / identity |−0.092939435|+0.001861219|

For example, the equal-state lagged-minus-pooled maximum is approached just
**above** gain2.183810620 and is not attained. Its minimum occurs **at**
gain2.512537206 with the declared tie rule. The exact rational breakpoints,
point values and open-interval formulas are retained, not just rounded examples.

Uniform gain averaging still favors the first method in every pair above. But
none is no-worse at every gain. In particular, the receipt-robust weak dominance
against identity was conditional on uniform gains; it is not a gain-distribution-
free result. This is not a contradiction: the two audits vary different
assumptions. Identity remains a transition benchmark here, not a verdict on stock
persistence forecasting.

## Distribution-free meaning and its limits

If a comparison were nonpositive at every gain, it would remain nonpositive under
any probability distribution on0..6, including atoms at exact thresholds. Here
both signs occur, so different gain concentrations can reverse each ranking.
A nonattained extremum can be approached arbitrarily closely, not achieved by an
atom exactly at its limiting breakpoint.

The same gain is applied across all weighted cases when tracing the curve. This
also covers averaging that curve over one common gain distribution independent
of case. It does **not** allow a different adversarial gain distribution for every
month/state, nor infer an empirical gain distribution. Receipt directions,
policy-dependent labor responses, affordability or capacity are not varied here.
These remain explicit transport/game assumptions, not calibrated institutional
behavior. No adverse threshold is selected as a policy or fitted into the model.

## Verification and evidence boundaries

Tests cover threshold jumps, retain-on-tie values, unattained/attained bounds,
flat intervals, endpoint thresholds and zero-weight cases. Random exact fixtures
compare every breakpoint and interior sample to direct evaluated payoffs and
verify analytic integrals. Report reproduction also checks all six sign changes.
Independent review reconstructs piecewise contrasts separately.

The empirical input remains previously inspected revised-vintage rounded CPS
core E/U/N transitions. They are not institutional exits, individual realized
owner payoffs, causal policy outcomes or independent validation trials. This
bounded diagnostic prevents a gain-weighted average from being sold as a universal
mechanism ranking; it establishes no human causal effect, welfare or ESS claim.
