# A lower levy target can erase a reported gap without restoring funding

The [capped lagged-rate test](CAPPED_LAGGED_LEVY.md) holds the levy target
constant. The [observed Hennepin bridge](HENNEPIN_RATE_BRIDGE.md) shows why
that is a useful control, not a description of actual annual budgets.
Here the authority can lower its certified target for one period, then
returns to the common benchmark. The two branches share their tax bases,
initial prior rate and hypothetical local rate ceiling.

## Two measures of the gap

Let T be the common benchmark, L ≤ T the first target and s the amount the
remaining base can support at that target. Then **T − s = (T − L) + (L − s)**.
The second term is the gap to the authority's current target. It can be
zero even when the levy falls short of the old benchmark. Reducing L to
exactly the support already available erases the own-target gap without
changing support or the applied rate under this rule.

Let B be local capacity, D be distribution capacity, c be the local rate
ceiling, and q be the incoming prior rate. Period one applies
r = min(c, (L − Dq)/B). Because the distribution levy uses the lagged local
rate, restoring T in period two provides at most Bc + Dr. Once L falls
below the amount that could already be supported in period one, it lowers
r. That can reduce second-period support without a new departure.

If D > 0, T > Bc, and the full rate ceiling could sustain T in period
two, recovery requires a first target of at least
Dq + B(T − Bc)/D. If the threshold exceeds T, no first target in
the permitted interval Dq ≤ L ≤ T reaches it. If T ≤ Bc, local capacity
alone suffices; if D = 0, varying the prior rate has no carryover.
The model requires B > 0, 0 ≤ q ≤ c, and Dc ≤ T so it never requires
a negative local rate. Lean checks the gap identity and the
cross-multiplied recovery condition on scaled values.

## Same postshock roll, different targets

In the synthetic fixture B = 100, D = 20, c = 0.5, q = 0.3 and T = 58.
Only the period-one target changes. The period-two target is always 58.

| First target | First gap to own target | First gap to benchmark | First rate | Second gap |
| ---: | ---: | ---: | ---: | ---: |
| 58 | 2 | 2 | 0.50 | 0 |
| 56 | 0 | 2 | 0.50 | 0 |
| 46 | 0 | 12 | 0.40 | 0 |
| 45 | 0 | 13 | 0.39 | 0.2 |

The same logic applies to the Minneapolis-based **simulation**, using
the previous experiment's 1% local and 8% distribution capacity losses
and a ceiling 100 basis points above the unshocked implied rate. Cutting
the first target to the roughly $535.19m already supported makes the
reported $2.72m gap vanish without adding funds. The next period can still
meet the common $537.91m benchmark if the first target is at least
approximately $519.62m. Taking the first target $1m below that exact
threshold leaves roughly $119,865 unfunded in the restored period.

This is a counterfactual accounting comparison, not a claim that a city
cut its target, incurred the modeled gaps, or that the benchmark is an
observed service requirement. It does not identify motives, private
exposure, actual collections, or the welfare effects of an adjustment.

[Exact report](../empirical/regional_tax_base/levy_target_reset_report.json):
`python -m empirical.regional_tax_base.levy_target_reset`.
