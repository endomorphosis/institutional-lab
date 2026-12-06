# Pooled coalition outcomes can hide inconsistent rule application

A ruler's removal on paper does not establish effective replacement.
Even when lawful installation is feasible, a second question is whether
the same disclosed rule would select it in matched circumstances across
jurisdictions. A pooled removal count can miss that question entirely.
This read-only audit extends the [archived pure-outcome observer](COALITION_OUTCOME_SUPPORT.md).
It uses the same six synthetic traces, not a new world or new solver.

## What is held fixed

Use the 10 due-audit rounds with nonempty recorded pure support. Keep
the nine observed decision-key groups fixed and exclude the three
empty-pure rounds rather than interpreting them as equilibrium refusals.
The key includes decision tick and audit target/effective tick, recorded
incumbent force, successor and capture candidate, and ordered actor IDs,
availability, decision budgets, force, operation costs and both sets of
configured terminal valuations. All cases share this key definition;
case name, declared selector and realized outcome are not inputs.
Repeated keys must have the same recorded action-profile set and outcome
support. This is an archive-specific comparison of represented inputs,
not a claim that the key captures all potentially relevant information.

A common deterministic **outcome** selector chooses one supported
outcome per key: lawful installation, capture, or retained incumbent.
It need not recover which same-outcome action profile was used.
We count how many recorded round outcomes would need to change for
compatibility. These are outcome-label differences against the fixed
record, not actual interventions. Changing a choice earlier could
change later budgets, support or who is in office.

## Fixed-record model result

The only repeated key is the paired refusal/removal tick 3. Both support
lawful installation and retaining the incumbent. One records each.
One outcome change is necessary and sufficient for common-rule
compatibility, if pooled totals need not be preserved.

Keeping the observed counts of **3 lawful installations, 2 captures
and 5 retained incumbents** requires **two** outcome changes. Make both
matched rounds lawful, and change the separate free-rider round from
lawful to incumbent, which that round's support allows. Keep the
capture choices fixed. Making neither matched round lawful cannot reach
three lawful outcomes: the forced lawful round and the free-rider round
supply at most two. The pooled vector is therefore compatible with a
common selector even though the recorded choices are not. In fact the
full eight attainable pooled vectors are the same with or without the
matching rule in this archive. They need not be the same on other inputs.

## Verification and evidence boundary

[Lean 4](../lean/CoalitionCommonSelector.lean) proves that equal inputs
cannot yield distinct outputs under one deterministic function, and
checks the one-change and counts-preserving two-change minima in the
finite reduction. Python validates and classifies the pinned archive
through the prior observer and computes exact counts and edit costs.
There is no machine-checked refinement from Python to Lean.

**Empirical evidence added: none.** For future matched tests, retain
decision-time constraints, disclosed selection rules, individual
outcomes, and independently verified changes in actual control. Do not
treat a pooled count as evidence of equivalent treatment, or interpret
these two deliberately different selectors as evidence of actual bias.
Unobserved context, history-dependent policies, stochastic selection,
missing observations and actual treasury authority are outside this
comparison. No jurisdiction or regime gets a different standard; no
regime ranking, new activation, or calibration parameter follows.

```sh
python3 -m institutional_lab.coalition_common_selector | diff -u validation/coalition_common_selector/report.json -
python3 -m unittest discover -s empirical/tests -p test_coalition_common_selector.py -v
```
