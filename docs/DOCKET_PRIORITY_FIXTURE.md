# Docket effort, open age and delivered relief

The [federal civil docket benchmark](CIVIL_DOCKET_STOCK_FLOW.md) shows
that time among closed cases and the aged share of the open docket can
move in opposite directions. This deterministic software fixture turns
that distinction into three separately auditable metrics: completed-case
median age, pending age (absolute count and share), and delivered relief
by an explicit deadline. No real clock, empirical parameter, or regime
label is imported into the fixture.

Each tick admits scheduled filings, spends an identical three units of
adjudication effort, registers closures and authorizations, then applies
a separate delivery capacity. The three legacy cases need four work units
each. Three new one-unit cases arrive per tick for six ticks. Any unfinished
work carries forward. If there are no open cases, unspent effort lapses.
A case is aged once elapsed ticks reach three, both at selection and at
the final snapshot. A same-tick close has elapsed age zero. Pending shares
and closed-case medians are null when their respective denominators are zero.

The variants set aside zero to three units of each tick's effort for the
oldest already-aged cases (by filing tick then ID); unused reserved
effort falls back immediately to the shortest remaining work, with the
same tie rule. The queue for relief deliveries is ordered by closure tick
then ID; slots are per tick, not banked. A qualifying closure is stipulated
to authorize one delivery. It is distinct from actual delivery, which may
be same-tick if a slot is available. Delivery is timely through a case's
own deadline tick, inclusive; late work and payments are still possible.
Eligibility and deadlines are fixture inputs, not features used by the
adjudication policy.

## Matched results

| Age-reserved work units per tick | Closed / median age | Aged open / all open | Timely deliveries with one slot per tick |
| --- | ---: | ---: | --- |
| 0 | 18 / 0 | 3 / 3 | 2 new cases |
| 1 | 12 / 1.5 | 1 / 9 | 1 old, 1 new |
| 2 | 9 / 3 | 3 / 12 | 3 old cases |
| 3 | 9 / 4 | 3 / 12 | 3 old cases |

All four use identical adjudication effort. A zero median hides the
three old cases left without relief. Two age-reserved units deliver
timely relief on all three legacy claims but trade away two timely
new-case remedies. They leave the same **number** of aged open cases
as zero reserved units; the smaller aged **share** reflects a larger
remaining docket. One reserved unit minimizes the aged count within
this fixture without maximizing either throughput or timely delivery.

Separately varying the number of delivery slots leaves adjudication
unchanged by design. With one age-reserved unit, four closures authorize
relief; none is delivered with zero slots. Increasing one slot to two
delivers one more award by the end, but it is **late**, so the two
timely deliveries do not increase. Track authorized-but-undelivered,
still-open qualifying, timely, and late cases rather than treating any
one of those categories as another.

Lean 4 proves aggregate conservation of the two queues, delivery
bounds under the stated ledger assumptions, and the cross-multiplied
aged-share dilution inequality. It does not verify Python scheduling
or assign causal or welfare interpretations. These are synthetic
fixtures for evaluating institutional instrumentation, not a calibrated
court simulation or evidence for a regime. The integrated model and
historical study are unchanged.

Replay all 12 matched fixture trials:

    python3 -m validation.docket_priority.assay
