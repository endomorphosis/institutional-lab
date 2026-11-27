# How much service sharing prevents a welfare reversal?

The [receiving-side welfare test](RECEIVING_HEADROOM_WELFARE.md)
fixed 300 units of combined host headroom. The oversight swap saved
30,000 expected origin-cohort utility units, but with headroom split
50/250 it raised the combined loss by 7,500. Keep admissions and
executive choices fixed and let a destination share its unused
capacity with the overloaded one. Limited sharing can change the
ranking. Whether it does depends on how many units can be shared
and how many resources the sharing consumes.

## Capacity and resource constraints

In the tight extraction state both hosts receive 50 people; in the
roomy extraction state both receive 200. In other states the relevant
arm has no arrivals. Hosts share after arrivals, never beyond the
donor's spare capacity, the recipient's excess load, or an integer
transfer cap c. Sharing does not move residents or free admission
slots. The model assumes sufficient coordination to make all
beneficial transfers within the cap, without delays or fixed costs.

Rate each unit of residual overload at 500 modeled utility units and
each unit actually transferred at a real resource cost k on the same
scale. Costs are nonnegative; test k at most 500 so transferring to
reduce overload never increases the combined host and service burden
within a state. Both oversight arms retain their equal oversight
resource cost, reported separately. No willingness, budgets, votes,
or negotiated transfers are inferred.

## Exact break-even limits

Let m be the smaller original headroom allocation. In the tight
state the residual overload is max(0, 50−m−c); in the roomy state it
is max(100, 200−m−c). The difference is 200−m−c clipped to [100,150].
Divide by two for the two equal-probability states. With free
sharing, the swap reduces combined loss exactly when m+c > 80.
The 50/250 split ties at c=30 and first favors the swap at c=31.

When sharing costs resources, charge the **difference in actual
transfer use** between the two arms. Since one transferred unit
takes away one overload unit, twice the extra cost equals
k times the initial overload gap plus (500−k) times the residual
overload gap. Both gaps are greatest with headroom concentrated in
one host. That extreme is attainable, so testing it is sufficient
and necessary for a strict gain across all original splits.

| Cost per transferred unit | Minimum integer cap for strict improvement at every split |
| ---: | ---: |
| 0 | 81 |
| 100 | 88 |
| 199 | 100 |
| 200 | None; full sharing only ties at the extreme split |
| 250 | None |

At the extreme, the cap must be strictly greater than
50 + 15,000/(500−k) when k < 200. When k ≥ 200 no cap can
guarantee a strictly better ranking. This does *not* mean it is
then uneconomic to share in either world; it means sharing cannot
eliminate the ranking reversal for every headroom split.

Lean checks the two state formulas, the clipped gap, the free
break-even rule, and the worst-case cost with an exact expression.
Independent tests search both feasible transfer directions over
all 301 splits at the threshold examples. The calculations do not
estimate local service elasticity, the cost or authority to share
resources in practice, or a comparative political effect. A future
measurement would need the capacity actually available to share,
the time required, and the resources used, not just admission totals.

[Exact report](../validation/partial_service_sharing/report.json):
`python -m validation.partial_service_sharing.assay`.

[Connecticut reciprocal borrowing](BORROWIT_CT_AWARD_AUDIT.md) supplies an
observed transaction and expected reimbursement ledger, not a direct
estimate of service-sharing costs or capacity.

[Voluntary service sharing](VOLUNTARY_SERVICE_SHARING.md) tests whether
that physical opportunity is used under strict local consent and an
explicit recipient budget at the 50/250 split.
