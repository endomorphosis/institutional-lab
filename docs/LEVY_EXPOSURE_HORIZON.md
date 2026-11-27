# The same expected tenure can yield opposite incentives

A long average private-exposure horizon is not enough to discipline a
ruler in this model. Reusing the [Brooklyn Center fiscal
scenario](LEVY_DISCIPLINE_HORIZON.md), keep the public first-period
shortfall at about $423,477, the stationary shortfall at about $73,277
per subsequent period, pure time discount at 0.99 and the immediate
private gain from deviating at $3 million. Assume one private dollar
of cost per public dollar lost while exposed and no later private
cost after the ruler departs. The public loss path does not change.

| Private exposure horizon | Expected periods | Expected undiscounted private loss | Expected discounted private loss | Incentive |
| --- | ---: | ---: | ---: | --- |
| Certain for 45 periods | 45 | $3,647,649.91 | $3,016,111.55 | Restrain |
| Equal odds of 1 or 89 periods | 45 | $3,647,649.91 | $2,552,822.85 | Deviate |

The certain case favors restraint by about $16,112. The lottery favors
deviation by about $447,177 despite having the same mean and the same
undiscounted expected loss. Both have certain first-period exposure.
The decision is made before the horizon is revealed, with risk-neutral
expected monetary payoffs. The lottery is a stress test, not a claim
that 89 periods is realistic or that monarchs actually face this risk.

## What the mean alone identifies

For first gap B, stationary gap G, exposure multiplier k and pure time
discount δ, the private cost at horizon h is
k × (B + G × (δ + … + δ^(h−1))). One more period adds kGδ^h.
Those increments are nonincreasing for 0 ≤ δ ≤ 1. Interpolate the loss
linearly between integer horizons. Its concavity gives two sharp bounds
for all distributions on integer horizons in [L, U] with a fixed mean m:

- The chord through L and U lies below the loss curve. Taking
  expectations gives a lower bound attained by putting probability
  (U−m)/(U−L) at L and the remainder at U. If L = U the distribution
  is certain.
- The supporting line at m lies above the curve. Taking expectations
  gives an upper bound attained by certainty if m is integral, or
  by mixing the two adjacent integers bracketing m otherwise.

For support 1–89 and mean 45 the two rows above are the sharp extrema.
At δ = 0 or 1, zero tail or zero exposure, the bounds coincide for any
fixed mean. The executable report uses exact rational arithmetic and
checks the interval independently against finite enumerations.
Lean proves that a later equal-length block accrues no more under
nonincreasing increments and that a symmetric lottery weakly (or,
under strictly decreasing increments and distinct horizons, strictly)
reduces the expected cost. Separate exact Lean regressions check
both $3m comparisons and the equal undiscounted expectations. The
general arbitrary-support envelope above is a mathematical argument,
not a Lean-verified claim.

The institutional implication is conditional: modeling private exposure
as lasting its expected duration can overstate deterrence. A dynasty
that internalizes losses after succession, a horizon correlated with
the fiscal shock or the deviation, or nonlinear utility would require
a different payoff model. Neither the illustrative horizon distribution
nor the private exposure multiplier is measured by the city data.

[Exact report](../empirical/regional_tax_base/levy_exposure_horizon_report.json):
`python -m empirical.regional_tax_base.levy_exposure_horizon`.

[Historical-duration replay](REIGN_EXPOSURE_REPLAY.md): transport a
distribution of nominal reign lengths without assuming it measures exposure.
