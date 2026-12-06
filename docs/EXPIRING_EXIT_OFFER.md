# A fallback offer is useful only while a resident can still accept it

The existence of a second destination does not show that an individual can
accept it after hearing back from their preferred destination. This opt-in
three-jurisdiction fixture varies only that overlap in the offer windows.
Unlike the [priority-booking fixture](PRIORITY_BOOKING_CAPACITY.md), there is
no strategic building or correlated slot lottery. Unlike the
[admission information comparison](ADMISSION_INFORMATION.md), information
arrives to the resident after the incumbent's irreversible choice; it is not
a signal to which the incumbent can react.

## Timing

A resident in A can take B immediately for four utility units over staying.
They can instead wait for C, which will offer ten units with a known
probability. They cannot accept B and then change their mind. The two arms
have the same offers, prices, capacity, and answer time for C. Only the B
deadline differs: immediately before C is known, or after the C result.
If both choices yield zero, the resident stays. At a positive early tie,
the preregistered primary rule takes B; a separate run waits. At a positive
terminal tie the resident takes B over C. Owner ties are reported, not broken.

Under the short deadline, waiting is worth `10p`, so it strictly beats
immediate acceptance when `p > 2/5`. Under the later deadline waiting is
worth `10p + 4(1−p)`, and strictly beats immediate acceptance whenever
C can arrive. In both arms the exact comparison is of expected utility;
the resident is risk neutral and has no separate application or waiting
costs. Under restraint the resident stays by assumption. Only differences
from that counterfactual enter incumbent payoffs.

## Exact synthetic result

At `p=1/2` the resident waits in both arms. With the short deadline the
resident exits only if C arrives. With the longer deadline the resident
uses B if C does not arrive, so the conditional exit rate rises from
one-half to one. The owner loses eight units from each departure to C.
What it loses when someone moves to B is a different quantity, not the
resident's benefit.

| Owner's net loss on a move to B | Owner's initial extraction gain | Margin with short deadline | Margin with later deadline |
|---:|---:|---:|---:|
| +4 | 5 | +1 (extract) | −1 (restrain) |
| −4 | 3 | −1 (restrain) | +1 (extract) |
| 0 | 5 | +1 (extract) | +1 (extract) |

The negative loss could represent a financial interest in B or an avoided
cost in A; this study stipulates the net amount rather than separately
modeling either channel. The positive and negative reversals use different
stipulated gains; within each reversal, the only intervention is the
deadline. The exit rate is conditional on extraction, not the outcome
along the optimizing incumbent's actual choice path. At the exact short
deadline tie `p=2/5`, immediate acceptance and waiting yield identical
resident value but exit rates 1 and 2/5, respectively. The model preserves
both tie rules and the zero-loss control.

**Lean:** Six audited statements check exact thresholds and signed
owner-margin differences when both arms wait. They use scaled integer counts
and payoffs. Five numeric examples check reversals, ties, and equal values.
The proofs do not establish that the independently tested Python tree
refines Lean or that real institutions have these payoffs.

**Model:** The [locked design](../validation/expiring_exit_offer/design.md)
and [complete report](../validation/expiring_exit_offer/report.json) retain
144 grid rows and six controls. Replay with
`python -m validation.expiring_exit_offer.assay`. There is no change to
simulation defaults, and no new world runs.

**Empirical evidence:** None added. A future benchmark would need actual
offer start/expiry and notification dates, which alternatives stayed live
on the same case, binding acceptance and recorded use, and independently
established incremental losses after rerouting. Counts of jurisdictions
or moves do not identify those inputs. The result is a conditional test of
one exit-discipline mechanism, not a verdict on regime welfare, succession,
or the general neomonarchy thesis.
