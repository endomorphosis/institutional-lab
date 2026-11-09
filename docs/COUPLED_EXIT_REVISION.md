# Myopic policy revision with actual shrinking origin rosters

This opt-in simulator couples noisy owner-policy updates to the persistent stock
ledger. Unlike the earlier fixed-fixture revision chain, residents actually move
once, origin rosters shrink, and destination slots stay occupied. The process is
state-dependent, not a stationary four-profile chain.

## Precisely ordered tick

1. For each of HH/HD/DH/DD, run a counterfactual one-step shared allocation on
   **current** remaining residents and **free** destination slots.
2. Compute owner utility: retained current residents' fixed expected PV plus
   explicit gain-per-current-resident times current owner count if its action is D.
3. Uniformly choose one owner. With epsilon explore H/D uniformly; otherwise
   choose an exact best response, with uniform ties, given the other's policy.
4. Realize simultaneous relocation under the revised joint policy. Remove newly
   moved IDs, debit their owner PV once, and occupy destination slots permanently.

An empty owner has zero utility under both actions and zero extraction incentive:
no ghost tax base. Its policy may still fluctuate through ties; that is not
institutional success. Priority acts only among current eligible applicants, not
by eviction. There are no arrivals, releases, replacements or return moves.

`simulate_coupled(residents, destination_capacity=..., gains_per_resident=(40,40),
initial_profile='HH', epsilon=Fraction(1,10), ticks=10, seed=17)` supports up to
12 residents, 100 ticks and an unsigned 64-bit seed. Exact rational epsilon has
at most a 32-bit denominator. A local RNG chooses the owner and samples exact
integer action weights (at most 64-bit denominator), preserving global RNG.
Existing stock input/value/aggregate budgets apply. `current_decision` exposes
the exact current counterfactual utility table for independent inspection.

The audit retains pre-rosters, free slots, four counterfactual payoffs/move sets,
chosen owner, exact action probabilities, realized policy, new moves and PV loss,
post-rosters and cumulative occupancy/loss. Schedule prefixes from the same seed
are stable; initial population equals remaining origins plus destination stock.
Initial owner PV labels equal retained plus once-departed labels. This is label
accounting, not destination benefit or actual fiscal cash conservation.

## Source-linked illustration and nonclaims

The runner uses the prior two synthetic U/E residents, verified CPS-derived
expected PVs, fixed priorities/affordability/demand and gain 40 **per current
resident**. Epsilon 1/10, owner cadence and all joint fixture assumptions are
stipulated, not estimated. SHED is not used. Ticks are not calendar months and
fixed PV labels do not age. These are myopic decision utilities, not accumulated
cash payments, full dynamic optimization, resident welfare or causal regime ranks.

For both declared seeds 17 and 29 and both capacities 1 and 2, the ten-tick retained
paths move owner 0's U resident while owner 1's E resident remains. Capacity 2 is
not automatically filled: residents still need a willing realized policy, and
these particular paths do not realize the additional exit. This negative contrast
is retained rather than selecting a favorable seed or claiming larger capacity
necessarily causes immediate relocation. Outcomes of interest are remaining
residents and occupied slots, not policy shares after rosters empty.

```
python -m empirical.v24.coupled_exit_revision --output /tmp/coupled.json
python -m unittest discover -s tests -p test_coupled_exit_revision.py
```

Retained report: `validation/coupled_exit_revision/stress_assessment.json`.
Source verification/upstream hashes and no-overwrite/input-tree guards remain.
Tests independently replay each policy utility using the stock ledger, replay
exact owner/action random draws, verify conservation/current-roster dependence,
no ghost gains, empty/full/zero-tick behavior, prefix invariance, deterministic
seeds/global RNG preservation, guards and CLI/report reproduction. Historical
reports/defaults are untouched. No stationary, empirical behavioral or
whole-society validity claim is introduced.
