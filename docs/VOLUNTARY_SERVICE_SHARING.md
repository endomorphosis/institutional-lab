# When will hosts actually share service capacity?

[Partial service sharing](PARTIAL_SERVICE_SHARING.md) assumes that hosts
coordinate whenever sharing reduces the combined burden. Here each host
must benefit from the same proposed trade. This tests whether competition
and exit alone can be credited with a welfare improvement that actually
depends on host cooperation. It does not alter admissions, executive
choices, or the matched oversight cost.

## One-shot consent and liquidity

Keep the synthetic 50/250 split and equiprobable tight and roomy states.
In the tight state each host gets 50 arrivals and neither is overloaded.
In the roomy state each gets 200: one host has 150 excess units of demand,
the other has 50 units to spare. Moving a service obligation costs the
donor 100 accounting units and avoids 500 units of recipient overload
loss. This transfers no residents.

For a positive quantity q at a posted integer price p, the donor gets
(p − 100)q and the recipient gets (500 − p)q, each relative to no trade
*in that same state*. With strictly positive local gains required and no
other donor benefit, trade is possible only at prices 101 through 499.
At such a price the hosts execute the smaller of 50 and the largest
integer quantity the recipient can pay for from its **in-state** budget.
There is no comparison between an expected budget and a realized bill.
The upper and lower price endpoints are rejected by convention because
one host is indifferent. This is not a bargaining or equilibrium price
model. Budget is a feasibility constraint, not an additional social
cost; the payment enters both ledgers and cancels.

## Model results and what Lean proves

The swap saves 30,000 expected origin-cohort units, but without sharing
adds 37,500 expected host overload units on the same welfare scale.
In the roomy state each traded unit avoids 500 and costs 100, so the
expected combined gain is −7,500 + 200q. It is strictly positive at 38
or more transfers. Python replays the original matched arms; Lean
proves cancellation, the 38-unit threshold, and the exact integer price
and budget criterion: 100 < p < 500 and budget ≥ 38p. Lean proves these
facts about the stated arithmetic model, not empirical parameters or
a general claim about constitutions.

| Posted price | In-state budget | Units | Expected gain of swap |
| ---: | ---: | ---: | ---: |
| 0 | 5,000 | 0 | −7,500 |
| 101 | 3,837 | 37 | −100 |
| 101 | 3,838 | 38 | +100 |
| 110 | 3,838 | 34 | −700 |
| 101 | 5,050 | 50 | +2,500 |

3,838 is the lowest successful budget across the admissible **integer**
prices in this model; it is not a measurement of municipal liquidity.
The same payoffs do not say each host prefers the whole oversight swap
relative to the original arm. The independent test enumerates feasible
quantities and recomputes overload from remaining host loads.

## Empirical scope

A no-payment agreement need not behave like the one-shot zero bid:
reciprocal access may itself be valuable, or an agreement may bind
commitments across states and time. The [Washington County Board's
April 2022 packet, p. 76](https://washingtoncounty.civicweb.net/document/25447/Board%20of%20County%20Commissioners%20-%20Apr%2019%202022.pdf?handle=D0AB2DFA0D684BF4860BE490ABB40751#page=76)
records that the Metropolitan Interlibrary Exchange had operated without
agency-to-agency payments since 2007 and describes a six-party renewal
through June 30, 2027. [Multnomah County Library's card options](https://multcolib.org/library-account-basics/library-card-options)
list direct reciprocal access through six Oregon and Washington systems.
This documents a different institutional arrangement from the
[Connecticut expected reimbursement schedule](BORROWIT_CT_AWARD_AUDIT.md),
not a comparable estimate of marginal cost or welfare. Neither source
measures the generosity, incentives, available service capacity, or
counterfactual impact of that agreement. Testing the participation model
empirically would require partner-level load and cost data and an
independent way to measure the reciprocal benefits or commitments.

[Exact report](../validation/voluntary_service_sharing/report.json):
`python -m validation.voluntary_service_sharing.assay`.

[Reciprocal service persistence](RECIPROCAL_SERVICE_PERSISTENCE.md) tests
when future access can sustain service without a cash payment.
