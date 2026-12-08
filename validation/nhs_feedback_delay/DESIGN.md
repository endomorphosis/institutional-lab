# Run483 frozen design: feedback one choice late

Reuse Run482's exact observed pool sizes 27 and 180, the same latent
response scenarios and prior weights, budgets 1/2/4/8 and finite/IID
opportunity semantics. In the new arm the policymaker commits to the
next action before the preceding action's outcome is revealed. All
actions and all acceptances count, including pending terminal outcomes.
The lag affects information, not execution, payoff timing, physical
stock depletion, observable capacity, or available actions. No signal
is given by a pending outcome. No actions skipped, retried or displaced.
No empirical delay, likelihood or regime effect inferred.

Replay the pinned Run482 matched static and immediate frontiers in all
32 cases. Calculate the exact optimum among one-choice-lag policies
and compare both gaps separately, retaining ties. Use state compression
with an unobserved pending pool and observed sufficient statistics;
independent branching must instead track hidden physical stock and
pending outcomes explicitly. First-action tie breaks by pool zero.
Preexisting static plan tie breaks need not match one-lag tie breaks.
The no-information budget-one/two cases and known-rate IID control are
structural checks. Lean proves nested-policy/value order only, not the
Python model nor any historical claim. No engines or defaults change.
