# Does exit discipline survive action-dependent placement?

The [joint placement and timing test](WAIT_PLACEMENT_SENSITIVITY.md)
used one probability of placing in time under both ruler choices. This
test relaxes that assumption while holding the split gain, audit signal,
and downstream receipts per timely move fixed. Let (t_L) be the
timely placement probability under lawful conduct and (t_S) the
probability under selective diversion (the inherited split option).
Within each action, use the same probability for the two modeled moves;
their realized outcomes need not be independent.

Expected losses in the silence branch are ((48/31)t_L) for lawful
conduct and ((76/31)t_S) for diversion. Strict deterrence requires
their difference to exceed the fixed gain (4/5). Equivalently,

```text
95 t_S - 60 t_L > 31.
```

It is the **difference** in expected losses that changes the decision.
Setting (t_L=t_S=t) recovers the previous threshold (t>31/35).

## What can the conditional moments tell us?

For action (j), let (p_j) be the eventual placement probability and
(q_j) the deadline probability conditional on eventual placement, so
(t_j=p_j q_j). With (q_j) in the sharp range ((l_j,h_j]),
the score has infimum (95 p_S l_S - 60 p_L h_L) and supremum
(95 p_S h_S - 60 p_L l_L). The infimum is excluded exactly when
(p_S>0); the supremum is excluded exactly when (p_L>0). If both
placement probabilities are zero, the range collapses to zero.

Strict deterrence is possible exactly when the supremum exceeds 31.
It is guaranteed exactly when the infimum exceeds 31, or equals 31
and is excluded. These bounds are sharp when each action's law can be
chosen separately from its feasible set. This is a set of allowed
counterfactual laws, not a stochastic independence assumption.

## Four-year example: same moments, different ruler decision

At (p_L=p_S=1), take the four-year ceiling from the
[deadline bounds](WAIT_DEADLINE_BOUNDS.md). Two feasible wait laws each
have mean 2.39 years and second moment 7.873 years². One has deadline
probability (3297/4000) (82.425%); the other has
(314461/1200400) (about 26.20%). Under a common law the maximum
score is 28.84875, below the cutoff 31. If the two laws can differ across
actions, assigning the faster-at-the-deadline law to diversion yields
a score of about 62.59 and deters; swapping the assignments yields about
−24.57 and does not. Each action has the same conditional moments in
both assignments. The sign change is not a change in average waiting
time or eventual placement.

The executable replay checks the payoff normalization and retains exact
laws and score extrema. Lean checks endpoint inequalities on a common
integer scale, the reduction to the shared-law condition, and the
four-year sign comparison and shared moments. Tests independently check
that both laws are feasible and match the moments.

This is a sensitivity result, not evidence that diversion changes
waiting times. The illustrative rounded moments, the support ceiling
and the separable feasible sets do not establish realistic capacity,
counterfactual feasibility, or an empirical regime effect.

```sh
python -m validation.action_dependent_wait.assay
python -m unittest empirical.tests.test_action_dependent_wait
```
