# When a smaller exit-related shortfall exerts more pressure

A ruler who could suffer from lost public revenue might care more about
the lifetime loss than the first-year hit. The
[capped lagged-rate experiment](CAPPED_LAGGED_LEVY.md) supplies two
distinct **modeled** loss paths. Minneapolis has a large initial gap
that closes in period two. Brooklyn Center has a smaller initial gap
that falls but does not close. This replay asks when the ranking flips and
separates the public loss from the ruler's willingness to bear it.

## Public losses and the break-even horizon

Let A be the transient case's first gap, B the durable case's first gap
and G the durable case's stationary gap from period two onward.
The modeled values are A ≈ $2.724m, B ≈ $423,477 and G ≈ $73,277.
Weight the first gap by one and each later gap by one further power of
the assumed continuation factor δ. For a horizon H including the first
period, the durable loss is B + G × (δ + … + δ^(H−1)); the transient loss
is A for every H. The two paths are derived from the same hypothetical
permanent capacity shock and city-specific ceilings from the prior test.

For an infinite horizon and 0 ≤ δ < 1, the durable loss is
B + Gδ/(1−δ). For this pair it strictly exceeds A only if
δ > (A−B)/(A−B+G) ≈ 0.96912935. Even then it may require many
periods to overtake. At the exact infinite threshold, every finite
horizon has a strictly smaller durable loss. Lean checks the
cross-multiplied strict and tie criteria in scaled units;
the Python replay tests the finite-horizon thresholds with exact rationals.

| Assumed continuation factor | First finite horizon where durable loss strictly exceeds transient loss |
| --- | ---: |
| 0.95 | Never |
| 0.97 | 118 periods |
| 0.98 | 52 periods |
| 0.99 | 39 periods |
| 1 (undiscounted finite comparison) | 33 periods |

The replay bounds the search at 256 periods and checks the infinite
comparison separately. At δ = 1 no finite infinite-horizon value is
assigned. These horizons do not estimate tenure or how long either city's
tax roll, budget or gap would actually stay fixed.

## A separate test of the private incentive

In a matched scenario, give the ruler an immediate $3m-equivalent gain
from deviating and assume the ruler values a public dollar lost at one
private dollar. At continuation factor 0.99, both models favor deviation
over 30 periods: the durable loss is about $2.258m and the transient loss
$2.724m. Over 45 periods the durable loss reaches $3.016m and deters
deviation, while the unchanged transient loss does not. The same
durable 45-period path does not deter if private exposure is zero, and
the decision is unresolved if exposure can be anywhere from 0.8 to 1.
Lean bounds the private cost from the nonnegative public-loss and
exposure endpoints; the model does not treat exposure as observed.

The comparison is about conditional incentives, not about current
municipal policy, cash collections, services, or real rulers' payoffs.
In particular, the [observed two-vintage comparison](HENNEPIN_RATE_BRIDGE.md)
found that levy targets changed, so projecting these fixed paths is an
explicit sensitivity test rather than historical calibration of the tail.

[Exact report](../empirical/regional_tax_base/levy_discipline_horizon_report.json):
`python -m empirical.regional_tax_base.levy_discipline_horizon`.

[Exposure-duration follow-up](LEVY_EXPOSURE_HORIZON.md): a deterministic
horizon can overstate restraint even when it matches expected tenure.
