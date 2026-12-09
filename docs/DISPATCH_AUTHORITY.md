# Who pays to keep an exit offer from expiring?

[Run 499](PROTECTED_EXIT_FALLBACK.md) set a released seat's reoffer
clock from outside the model. This follow-up holds the same two
receiving seats and eligibility rules fixed, but makes prompt
dispatch a decision by one desk. A technical ability to process
a release is not a commitment to pay for it.

## Matched mechanisms

Y holds C while waiting for the higher-priority contest for B. If
Y gets B, timely dispatch lets Z take the released C seat. If the
desk acts late, Z's outside option expires. Nothing about Y's
options or the priority rules changes. Conditional on the incumbent
choosing extraction, a single desk chooses a processing policy
before the readiness ticket is known. The owner anticipates this
conditional response. Restraint is assumed to produce no moves
or processing costs. This is not a game between two veto holders.

The desk may wait, reserve staffing at a fixed upfront cost, or
make a payment conditional on a release to summon on-call staff.
The two staffed modes give the same physical routes. The on-call
mode requires the full payment in the release branch, not merely
its expected cost. Neither desk can borrow or charge the other.
Give the origin or the receiving host the same decision right,
funding and technology. Each maximizes its own expected private
gain. The cost is charged once to the decision maker. In a release
with probability p, the fixed reserve costs r; on-call expected
cost is p times the call price, if the full call price is affordable.

## Exact synthetic results

In the worked case, Z gets a timely reoffer on half the tickets if
the desk staffs it. Either desk has one unit and can reserve for
one, but cannot pay the three-unit call price. The origin loses five
per additional resident departure. The host gains four per additional
placement before processing expenses.

| Desk in charge | Best policy | Expected exit count | Origin's extraction margin |
| --- | --- | ---: | ---: |
| Origin | Wait | 3/2 | +9/4 |
| Receiving host | Reserve | 2 | −1/4 |

The host spends one to capture expected private value two. The
origin controlling the same clock would have spent one to make
itself worse off. Host-funded staffing changes the sign of the
origin's modeled extraction incentive. It adds no seat and keeps
Y's expected utility at seven. Reverse the origin's signed departure
loss and set the host's private placement value to one: now the
origin reserves and the host waits. In that case more exit coincides
with a **higher**, not lower, extraction margin.

In a separate cash check, an on-call payment of three is triggered
with probability 1/4 and produces expected private surplus 1/4 for
the host. With cash two it cannot pay the bill when called and waits.
With cash three it calls and raises expected exits from 7/4 to two.
Cash at risk is not expected cost. The checks also preserve a tie
between late and reserved processing and a separate equality of
the two funded staffing contracts.

In 1,320 matched cells including every Y tie, there are 2,218
best-policy comparisons. The host yields more exits in 93, the
origin more in 116, and exits tie in 2,009. Host authority adds
strict deterrence in 23 and loses it in none in this grid. These are
counts of constructed settings, not institutions or a rule for
choosing an authority. In particular, face-value placement gains
and losses and permitted contracts are assumptions.

## Evidence boundary

- **Model:** the [frozen design](../validation/dispatch_authority/design.md)
  and [exact receipt](../validation/dispatch_authority/report.json) retain
  all funded and unfunded plans and both controllers' objective ties.
  All outcomes are conditional on the specified protected arm.
- **Lean:** seven audited statements check funding versus expected
  profit, threshold comparisons, ties and the worked sign crossing.
  They do not prove Python refinement or the general institutional
  assumptions.
- **Empirical:** the [Parcoursup metadata](PARTIAL_REOFFER_BOUNDS.md)
  documents dispatch policy, not who paid to speed up an actual linked
  reoffer. A calibration test would additionally need dated staffing
  expense and commitment, usable treasury before the deadline, legal
  authority over the queue, a release-to-reoffer trace that includes
  misses, and independent measurements of host gain and origin loss.
  No processing costs, authority effects, welfare, or regime
  performance are estimated here. No defaults change.

```sh
python3 -m institutional_lab.dispatch_authority > /tmp/dispatch-summary.json
cmp /tmp/dispatch-summary.json validation/dispatch_authority/report.json
python3 -m institutional_lab.dispatch_authority --full | sha256sum
python3 -m unittest discover -s tests -p test_dispatch_authority.py -v
```
