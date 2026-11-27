# The same reciprocal access can give a donor different reasons to stay

[Voluntary service sharing](VOLUNTARY_SERVICE_SHARING.md) shows when a cash
payment makes one trade attractive to two hosts. This separate experiment
asks when future reciprocity can replace that cash. It uses the same
synthetic donor cost and recipient benefit per shared unit and fixes the
quantity at 38 units. This is not a repeated replay of the original
oversight contest; it isolates the incentive to honor a reciprocal pact.

## Hold expected access fixed and vary the order of roles

Each period exactly one host has spare capacity and the other receives
the service. Their roles switch with probability 1−a and persist with
probability a. A fair initial role draw makes each host equally likely
to be the donor at every date. That is a probability, not a guarantee
that the roles alternate or that a particular host spends half its time
as donor. If a=1, for instance, each host's initial role is permanent.

Giving costs C=3,800 modeled units; receiving provides B=19,000 units
of avoided overload loss. There are no cash payments. Under the specified
strategy, hosts observe performance. A donor may refuse now, avoiding
the current cost and ending all future service. The assumed payoff from
refusing is zero relative to no pact. There is no renegotiation,
withdrawal delay, or change in capacity triggered by refusal.

## Exact values and Lean proof

At per-period discount d<1, let V_D and V_R denote the value of
cooperation from the donor and recipient roles. Their equations are:

- V_D = −C + d[a V_D + (1−a)V_R].
- V_R = B + d[(1−a)V_D + a V_R].

Writing v=1−da and y=d(1−a), the determinant (v+y)(v−y) is
positive. The donor value is (yB−vC) over that determinant. A donor
strictly prefers honoring iff d(1−a)B > (1−da)C. At d=1/2 and
these costs and benefits, that is a<3/4. A tie means a donor can
honor without loss but does not strictly prefer doing so.

| Probability the donor role persists | Donor value if honored | Per-host payoff per period, averaging the initial role and assuming continued cooperation |
| ---: | ---: | ---: |
| 0 | +7,600 | +7,600 |
| 1/2 | +3,800 | +7,600 |
| 3/4 | 0 | +7,600 |
| 9/10 | −3,800 | +7,600 |
| 1 | −7,600 | +7,600 |

The last column is conditional on continued cooperation, not the
payoff the public-trigger strategy realizes when the donor refuses.
This explains why evidence of equal access in aggregate is not
enough to infer that a pact is self-enforcing. Lean proves preservation
of equal role mass in a symmetric step, the donor sign from the
cross-multiplied balance equations, and the fixed half-discount
threshold. Python solves the exact values; an independent test
propagates role occupancy and compares discounted sums with a
geometric error bound. The result tests a single deviation under
a specified trigger, not all enforcement or bargaining strategies.

## What can be calibrated?

The [Portland-area access agreement](VOLUNTARY_SERVICE_SHARING.md#empirical-scope)
is evidence that reciprocal access need not require cash payments.
It is not evidence of a two-host Markov process, an immediate
trigger, or these costs and payoffs. Calibration would need the
sequence of partner-level service obligations and available capacity,
not just annual shares or current eligibility, plus evidence on
what happens when one party fails to deliver. This assay does not
identify any regime-level effect.

[Exact report](../validation/reciprocal_service_persistence/report.json):
`python -m validation.reciprocal_service_persistence.assay`.

[The service grace-period test](RECIPROCAL_SERVICE_GRACE.md) varies
when future rights and obligations are lost after a modeled refusal.
