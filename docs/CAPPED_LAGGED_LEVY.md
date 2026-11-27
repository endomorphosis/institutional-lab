# When an exit-related levy shortfall lasts

[The Hennepin stress test](HENNEPIN_LEVY_CALIBRATION.md) held the prior local
tax rate fixed. The [uncapped lagged-rate model](LAGGED_LOCAL_RATE.md) made
last period's rate matter but always targeted the levy. This experiment
combines the two. A first-period gap can vanish even if the smaller tax
base does not recover.

## Model and threshold

Let B and D be fixed postshock local and distribution tax capacities, T
the fixed target levy, c a hypothetical ceiling on the current local rate,
and q the preceding period's applied rate. The current year's distribution
levy is Dq, consistent with the timing of the ordinary formula in
[Minnesota's apportionment law](https://www.revisor.mn.gov/statutes/2026/cite/473F.08#stat.473F.08.3).
The synthetic policy applies a local rate r = min(c, (T − Dq)/B). It then
carries r forward as the new q. Total levy support is Br + Dq. The replay
assumes B > 0, 0 ≤ q ≤ c, and Dc ≤ T, so it never needs a negative local
rate or starts with a prior rate outside the hypothetical ceiling.

- **Below the steady threshold:** if c(B + D) < T, the first period
  applies c and falls short. From the second period onward both rates
  equal c and the shortfall is exactly T − c(B + D).
- **At or above the threshold:** if c(B + D) ≥ T and D ≤ B, every period
  from the second onward funds the target, whether or not the first
  period fell short. A short first period sets r = c, making enough levy
  available next period. If instead the target was met exactly, the next
  limit covers it because B(c − r) ≥ D(q − r). The same argument applies
  to every adjacent pair of periods.
- **Outside that guarantee:** D > B can make a shortfall recur even when
  the ceiling is above the steady threshold. With B = 1, D = 2, T = 9,
  c = 4 and initial q = 2, gaps begin 1, 0, 3, 0, 3, 0. The first
  recovery is not permanent. This synthetic counterexample is not a
  statement about any Minnesota municipality.

Lean checks the adjacent-period guarantee, the stationary positive gap
below the threshold, and exact regressions for both outcomes. Proofs use
scaled integer levy arithmetic; the replay computes each rate with exact
rational arithmetic. No administrative rounding is simulated.

## Same permanent shock, different budget paths

Use the four published Hennepin baselines and prior rates from
[the county tables](https://www.hennepincounty.gov/services/property/property-taxes/taxing-district-information).
Hold the certified target at its published payable-2026 value, impose a
permanent 1% local capacity loss and 8% distribution capacity loss, and
leave the hypothetical ceiling fixed at 100 basis points above each
city's unrounded, no-shock implied local rate. The two periods below are
**simulated vintages**, not observations or forecasts.

| City | First simulated gap | Gap from second period onward |
| --- | ---: | ---: |
| Minneapolis | $2,723,868 | $0 |
| Brooklyn Center | $423,477 | $73,277 |
| Bloomington | $0 | $0 |
| Edina | $0 | $0 |

The first modeled gap is larger in Minneapolis, but its ceiling exceeds
the postshock steady rate, so the later lagged distribution levy closes
the gap. Brooklyn Center starts with a smaller gap but is always short.
All four unshocked controls fund the target throughout. Treating the first
gap as permanent would misstate both the ordering and the durability of
the budgets' exposure.

These are levy support limits, not cash receipts. The calculation does not
assume that any city has this rate ceiling, fix how long a real tax roll or
budget stays constant, or estimate service effects, subsequent departures,
or a ruler's private exposure. It identifies a time dimension the
exit-discipline mechanism would have to measure, not an empirical test of
Yarvin's claim by itself.

[Exact report](../empirical/regional_tax_base/capped_lagged_levy_report.json):
`python -m empirical.regional_tax_base.capped_lagged_levy`.

[The horizon comparison](LEVY_DISCIPLINE_HORIZON.md) shows when the smaller
persistent gap overtakes the transient one, and models a ruler's private
exposure separately.

[The target-reset test](LEVY_TARGET_RESET.md) lets the first target fall
while preserving a common benchmark, then tests renewed funding in the
next vintage.
