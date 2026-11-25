# When a second audit weakens deterrence

The [single-channel audit assay](AUDIT_SIGNAL_DISCIPLINE.md) separates
informative evidence from mere coverage. Here two audits can both flag
the same choice, and their errors can overlap differently under
misconduct and compliance. This differs from [correlated alerts to
residents](NOISY_EXIT_CAPACITY.md), which changed the conversion of
demand into completed moves. Here the bottleneck is the rule that
turns two audit flags into a single enforceable charge.

An officeholder chooses compliance or misconduct before seeing signals.
Misconduct yields a private advantage G before charges; a committed
charge costs L regardless of why it was triggered. Both flags are
observed for every case, and the officeholder knows the conditional
distribution and the rule. There is at most one implemented charge.
A policy reduces the misconduct advantage by L times the difference
between the probabilities of charging misconduct and compliance.
Audit costs, fairness, appeal, and scarce follow-through are not modeled.

## What separate audit rates do not identify

Let p1 and p2 be the flag rates under one action, and q the probability
that both flag. The four cell probabilities, in the order 00, 01, 10, 11,
are (1 − p1 − p2 + q, p2 − q, p1 − q, q). Feasibility is exactly
max(0, p1 + p2 − 1) ≤ q ≤ min(p1, p2). Write delta for q under
misconduct minus q under compliance. Then the charge gap is delta
under the both-flags rule and the sum of the two marginal flag gaps
minus delta under the either-flag rule.

Fix misconduct marginals (70%, 60%) and compliance marginals (10%, 20%).
The sharp charge-gap range is [0.2, 0.6] for both flags and [0.4, 0.8]
for either flag. These ranges come from endpoints of the two overlap
intervals, not assumptions about independence.

| Dependence, same marginals throughout | Either-flag charge gap | Both-flags gap | First-only gap | Best known-law gap |
| --- | ---: | ---: | ---: | ---: |
| Misconduct flags nested; false flags disjoint | 0.40 | 0.60 | 0.60 | 0.60 |
| Misconduct flags overlap as little as possible; false flags nested | 0.80 | 0.20 | 0.60 | 0.80 |
| Independent conditional on the action | 0.60 | 0.40 | 0.60 | 0.60 |
| Same conditional second-audit behavior given the first flag | 0.52 | 0.48 | 0.60 | 0.60 |

At G=5 and L=10, first-only deters in both endpoint cases, but
either-flag deters only at the higher end. In the worse endpoint,
switching from first-only to either-flag raises charges against
compliance from 10% to 30% while leaving charges against misconduct
at 70%. Each auditor is individually informative. The problem is the
rigid combination rule, not the availability of more information.

## Known dependence versus a guarantee

With a known joint law and no restriction on the decision rule, charge
on the cells whose mass is greater under misconduct. This yields the
sum of positive cell differences, equivalently total variation between
the two laws. It cannot be worse than first-only because the authority
can ignore the second channel. In the pinned case this optimum is
max(0.6, 1 − delta). One feasible joint law makes the second channel
conditionally redundant: once the first result is known, its flag
probability is 4/5 if the first flags and 2/15 otherwise, independent
of the action. This shows why a positive marginal detection gap is not
the same as independent corroboration.

If only the marginals are known and a single deterministic rule must be
chosen before dependence is known, first-only uniquely guarantees 0.6
in this example. No rule can guarantee more, even allowing later use of
the full four-cell law, since the best attainable gap is 0.6 at one
feasible endpoint. These are incentive results, not recommendations to
maximize charges or to punish any individual on an audit flag alone.

[Lean](../lean/DualAuditSignals.lean) verifies feasible overlap,
the optimum and its total-variation identity, and the pinned intervals,
endpoints and robust rule over integer masses (scale to a common
denominator for rational probabilities). Python uses exact fractions.
An independent subset search checks all 16 rules over 3,136 pairs of
four-cell laws, alongside feasibility and the pinned grid.
The [Gujarat benchmark](REGULATORY_DISCRETION_BENCHMARK.md) motivates
not assuming additivity between oversight channels, but its treatment
coefficients do not identify the conditional alert probabilities here.

Replay: `python -m validation.dual_audit_signals.assay`.
[Exact cases](../validation/dual_audit_signals/report.json).

A [separate follow-up](AUDIT_ACTION_SUBSTITUTION.md) allows the actor to
switch between deviations and compares audit objectives under a wrongful-charge cap.

The [Brazil enforcement benchmark](BRAZIL_AUDIT_OUTCOME_COVARIANCE.md)
illustrates a separate kind of dependence: published effect estimates
can have strongly correlated sampling errors. That covariance is not
the probability that both signals fire in the same case.
