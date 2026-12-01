# Pairwise independence does not identify the value of pooling cash reserves

The [common-shock diagnostics](COMMON_SHOCK_MOMENTS.md) track individual and
pairwise labor outcomes. This one-period synthetic fixture asks what those
statistics can establish about a nonlinear service constraint: paying
simultaneous claims with limited cash. It changes no labor transition, assigns
no risk law to any regime, and does not run a society simulation.

## Equal shock measurements, different shortfalls

Two sites each have two one-unit potential claims and one unit of collectible
cash. Local settlement pays up to the local cap. With costless, unrestricted
sharing, the same two units serve any claimant across the two sites. There is
no borrowing, rollover, transfer delay or priority claim. We count unpaid
units, not which people are left unpaid. Each site has the same balance under
every claim law; moving cash does not change the occurrence of claims.

Compare three joint laws of the four binary claim indicators: independent
fair bits, uniform over the eight states with even total claims, and uniform
over the eight with odd total claims. Under all three laws each person claims
with probability 1/2, and **every pair** has the same four joint probabilities
of 1/4. Every law has two expected claims and aggregate variance one. The
difference lies beyond first and second moments.

| Joint law | Expected unpaid, separate | Expected unpaid, pooled | Expected unpaid avoided by pooling | Pooled chance of any unpaid |
| --- | ---: | ---: | ---: | ---: |
| Even total | 1/2 | 1/4 | 1/4 | 1/8 |
| Independent | 1/2 | 3/8 | 1/8 | 5/16 |
| Odd total | 1/2 | 1/2 | 0 | 1/2 |

Local shortfall equals the number of sites with both claims, so pairwise
information fixes its expectation. In each state, pooling cannot increase
total unpaid units. With odd parity it never helps: three claims already
use both sites' reserves, and one claim needs only one unit. With even parity,
pooling can move an idle unit to a site with two active claims.

## Sharp conditional bounds

With `K` total claims, pooled unpaid is `max(0,K−2)`. Since the centered
count `X=K−2` has mean zero, the expected positive part equals half the
mean absolute deviation. On the five-point count support,
`|X| ≤ X² ≤ 2|X|`. With variance one this bounds pooled unpaid between
1/4 and 1/2. Both endpoints are attained even when the full pairwise laws
are fixed as above, so expected gains from pooling range from zero to 1/4.
A model using independent shocks would estimate 1/8 under these stipulations,
but the pairwise observations alone cannot justify that point estimate.

Lean 4 proves the statewise pooling inequality and the scaled integer
shortfall bounds conditional on the first two count moments. Exact Python
enumeration checks the joint claim laws and supplies the endpoint witnesses.
Neither proves that these shock laws hold in real households, that real
jurisdictions can share cash without cost, or that one regime is better.
To calibrate a pooling test, measure the joint distribution of claims
over the actual settlement window, including correlated administrative
delays if they affect that window. Pairwise covariance by itself is
insufficient. The result does not estimate access, welfare, or durable
fiscal reserves.

`python -m validation.pooled_claim_moments.assay` reproduces the report.

The [ETA 8401 payment ledger](UI_PAYMENT_LEDGER.md) supplies observed monthly
account totals and shows what even the reported daily average cannot identify.

The [weekly claims benchmark](UI_CLAIM_WEEK_COUPLING.md) uses observed
arrival counts to contrast calendar-aligned and independent loads under
a separate hypothetical weekly limit.
