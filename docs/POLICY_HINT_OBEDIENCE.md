# Can coordinated policy survive hints about a rival's recommendation?

The existing [correlated policy game](POLICY_CORRELATED_EQUILIBRIA.md) assumes
each ruler sees only their own recommendation. This extension tests that
trusted-privacy assumption when competitors coordinate restraint or extraction.
It holds fixed the two rulers' payoffs, resident decisions, admission quotas,
liquidity and portfolio stakes. It adds no mediator to the integrated engine.

## Model and API

An exogenous device draws a recommended profile from a commonly known joint
distribution. Ruler i privately sees their own action and a binary hint about
the **other recommendation**, not the other ruler's actual choice. Conditional
on each recommended profile, ruler i's hint is correct with stipulated
probability q_i in [1/2, 1]. The error rate does not vary by profile. Neither
ruler sees the other's observation or chooses precision. Given obedience by
the other ruler, only each ruler's marginal hint likelihood enters their
payoff comparison; independence of the two hints is not required. Residents
see the eventual realized policies as before.

For each of the eight (ruler, own recommendation, hint) observations, the
solver sums profile probability times hint likelihood times the gain of
following rather than flipping, over the compatible profiles. It requires
each sum to be nonnegative, without dividing by the observation probability.
Impossible observations impose no incentive requirement. With two actions
these inequalities screen all individual deviations in this protocol.

Use `institutional_lab.noisy_policy_recommendations.solve_noisy_policy_recommendations(payoffs, hint_accuracy=(q0, q1))`
with integers or `Fraction`, not floats. Payoffs and arithmetic use the
existing solver's 8,192-bit budget; input precisions use the bilateral 128-bit
budget. The output exposes coefficient rows, vertices and weighted slacks.
The hull of the vertices is the whole obedience set: the shared enumerator
tries every triple of active inequalities with normalization, rejecting
singular and infeasible candidates. An empty hull means the literal
recommendation-following strategy is impossible for all permitted priors,
**not** that the enlarged game has no equilibrium.

At q=1/2 the hint merely duplicates the existing constraints up to scale.
At q=1 for both rulers, a supported profile is recognizable to both, so only
pure Nash profiles can have positive mass; any mixture of those profiles is
feasible. Intermediate precision weakly shrinks the set as accuracy increases.
A lower-precision hint is equivalent to independently flipping the label of
the more precise signal with a suitable probability. This changes what is
feasible, not which feasible outcome is selected.

## Replay: fixed cross-ownership fixtures

In these [portfolio fixtures](PORTFOLIO_POLICY_COMPETITION.md) each ruler holds
one half of their local enterprise and one quarter of their rival. Each
jurisdiction has one resident who can afford to move and one admission slot.

| Both hint accuracies | Costly arrivals: maximum probability of a **specified** mismatch (RX or XR) |
| --- | ---: |
| 1/2 | 11/133 (8.27%) |
| 3/4 | 11/377 (2.92%) |
| 9/10 | 11/1109 (0.99%) |
| 99/100 | 1/1099 (0.09%) |
| 1 | 0 |

These are separately attained upper bounds, not observed event frequencies
or joint maxima. At symmetric finite odds k = q/(1-q), the two tightest
inequalities for RX mass m require RR mass ≥ 11km and XX mass ≥ km/11.
At equality and XR mass zero the other inequalities hold, so normalization
gives the sharp bound. Symmetry supplies the XR counterpart. Unilateral
perfect disclosure also rules out both mismatches in this specific fixture;
the report separately includes one-sided imperfect disclosure.

With costly arrivals, both mutual restraint and mutual extraction remain
feasible at every precision. Each resident's individual expected-utility
range stays [0, 4]. With valuable arrivals and these ownership stakes, both
rulers strictly prefer extraction at either rival action, so only mutual
extraction survives. An abstract matching-pennies control has a unique
uniform distribution when neither hint is informative. Any informative hint
to either ruler splits an otherwise binding incentive into a positive
and a negative slack, so no distribution sustains literal obedience.

**Lean 4:** `PolicyHintObedience` proves the two scaled endpoint identities
and that nonnegative mixing of a channel and its label reversal preserves
obedience. It does not certify the polytope enumerator, the model's inputs,
or the link between the finite model and the integrated simulation.

**Empirical evidence:** None added. Precision, payoffs and claims are
stipulated, not estimated. An empirical design would need pre-decision
messages, their observed recipients, and rival recommendations, rather
than final policy correlations. Profile-dependent accuracy, strategic
leaks, repeated bargaining, coalition deviations and equilibrium selection
are out of scope. This does not rank neomonarchy against other regimes.

Reproduce from the repository root:

    python3 -m validation.noisy_policy_recommendations.assay
    python3 -m unittest tests.test_noisy_policy_recommendations -v
