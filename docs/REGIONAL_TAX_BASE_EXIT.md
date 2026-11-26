# Exiting a jurisdiction is not always exiting its tax pool

The [recurring voucher example](RECURRING_VOUCHER_PAYER.md) separates
geographic exit from who pays for a service. This test looks at a
different mechanism: a jurisdiction can lose a local tax base
without the regional pool losing it. This is public tax-capacity
accounting, not a claim on an incumbent's private receipts.

## Observed rule and descriptive check

The [Minnesota Department of Revenue manual, p. 302](https://www.revenue.state.mn.us/sites/default/files/2025-09/manual-september-2025.pdf#page=302)
describes an areawide pool based on 40% of eligible commercial and
industrial tax-base growth since the base year. That is not a 40%
tax rate or a 40% share of all property value. Allocation of the
pool is separate from contribution and reflects population and
fiscal capacity. The [Minnesota House Research report, p. 14](https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=16)
reports rounded estimates for taxes payable in 2025: Hennepin
contributed 50% of the regional pool and received about 37%;
Ramsey contributed 15% and received 21%. These are shares of
tax capacity, not cash transferred or marginal responses to exit.

## Synthetic comparison

Let member A lose 100 units of eligible base and let the same 100
reappear at the selected destination. With 40% pooled, 60 stays
local. Fix the three members' distribution weights at 3/8, 1/8,
and 1/2, purely synthetic. Those weights do not respond to the move.

| Destination/rule | Pool change | A capacity change | B | C | Outside |
|:---|---:|---:|---:|---:|---:|
| Within region, without pooling | 0 | −100 | +100 | 0 | 0 |
| Outside region, without pooling | 0 | −100 | 0 | 0 | +100 |
| To B, shared pool | 0 | −60 | +60 | 0 | 0 |
| Outside shared region | −40 | −75 | −5 | −20 | +100 |

The pool is included in the member capacities, not added to them.
Inside the pool, its size and distributions are unchanged, so A
loses just the local 60. Outside, A also loses its 15-unit share
of the pool contraction. Regional allocations fall by the full
100, offset by the new outside capacity. In general the additional
loss to A is its fixed share times the shared component lost.
The choice can matter: a synthetic rule that requires at least
70 units of origin loss is met only by the outside move in the
pooled comparison. Without pooling, the model's local loss would
be 100 regardless of destination.

Lean checks the loss equations, conservation, and the threshold
reversal; Python recomputes the before/after allocations with exact
fractions. This is not a claim that a business takes real property
with it, that moving households removes commercial tax capacity,
or that authorities would obtain these fiscal or political effects.
Tax rates, levies, eligibility, fiscal-capacity recalculation,
legacy base, and timing are fixed or outside the model. Nothing
changes in the default simulator.

For the exit-discipline test, distinguish leaving an administrative
boundary from taking taxable capacity out of the shared fiscal
region before assigning an origin loss.

Replay: `python -m empirical.regional_tax_base.replay`.

The [historical contribution-floor test](REGIONAL_CONTRIBUTION_FLOOR.md)
shows how an in-region move can still shrink the pool if the receiving
municipality starts below its own qualifying base.

The [three-jurisdiction routing experiment](REGIONAL_EXIT_ROUTING.md)
puts that distinction into an owner-incentive comparison, with exit count
and total slots held fixed and an explicit assumed link to private value.
