# Aging a finite valuation horizon inside the coupled exit process

The previous model reused a rolling twelve-period expected owner PV at every
opportunity. This optional API instead consumes that horizon as opportunities
pass, while keeping the same rewards, discount, transition assumptions and
myopic policy rule. Historical rolling results and metadata are preserved.

## Timing and exact valuation

Let `v_h = sum(k=1..h) delta^k P^k r`, with `v_0=0`. At opportunity t starting
at zero, current residents are valued using `v_(H−t)` in the exact shared-exit
counterfactual utilities. After one owner's noisy policy revision, simultaneous
exits occur before the next receipts, then survivors take one labor transition.
That consumes one period. Terminal current value after T ticks is `v_(H−T)`.
No extra discount multiplies these already-discounted current-decision values.

`declining_distribution(..., net_rewards=..., discount=..., initial_horizon=H,
ticks=T)` requires exact bounded rewards/discount/transition probabilities,
0<=H<=12 and 0<=T<=min(3,H), with at most two residents. Initial resident PV
must equal the derived initial-state v_H, not be silently overwritten. The
shared engine accepts a private validated time-indexed value schedule and clears
its decision cache each opportunity so an earlier horizon cannot leak into a
later decision. The original rolling public API and report are unchanged.

Continuation values assume **no further exit** and fixed labor dynamics. They
ignore future endogenous departure and policy changes. This is a myopic valuation
proxy, not a Bellman-optimal dynamic utility, equilibrium planning solution,
realized discounted fiscal receipt total, or resident welfare. Immediate gain
per current resident remains fixed and stipulated; empty rosters still receive
zero gain. No cumulative receipt/removed-PV ledger or conservation claim is added.

One source-month labor transition per policy opportunity is an imposed clock
bridge, not estimated institutional cadence or calendar forecasting. State
rewards and fiscal interpretation are assumptions; CPS supplies marginal labor
transition evidence, not a validated institutional model. Prior development
forecasts lost to persistence. SHED is not used.

## Same source-linked scenario, honest unchanged exit result

The runner compares rolling 12 against declining 12→9 over three opportunities,
using the same fitted matrix, initial U/E residents, gain 40, epsilon 1/10 and
capacities 1/2. **Exit probabilities and terminal policy/labor state distributions
are unchanged in this particular fixture**: aging does not cross a best-response
threshold. This is retained, not hidden by choosing a more favorable gain.

Expected terminal remaining owner PV differs, because it now covers fewer periods:

| Capacity | Rolling owner 0 / owner 1 | Declining owner 0 / owner 1 |
|---:|---:|---:|
|1|11.277939 / 42.104759|9.106642 / 34.351248|
|2|10.680940 / 40.123857|8.636655 / 32.764594|

These are expected current valuation labels, not losses realized as cash or
improvements in welfare. A separate explicitly synthetic unit test demonstrates
that aging can change policy probabilities when it crosses a decision threshold;
that test is not substituted into the empirical-linked headline scenario.

## Reproduction and safeguards

```
python -m empirical.v24.declining_labor_exit --output /tmp/aging.json
python -m unittest discover -s tests -p test_declining_labor_exit.py
python -m unittest discover -s tests -p 'test_evolving_labor*.py'
```

Retained report: `validation/declining_labor_exit/stress_assessment.json`.
The runner verifies sources, links the unchanged rolling assessment, and refuses
overwrite/input-tree output. Tests include independent unmerged tiny policy-path
enumeration, identity-matrix discounted geometric sums, declining-horizon
threshold changes, zero terminal horizon while residents remain, exact count and
probability identities, input rejection, a deliberately reduced result-budget
guard, report/CLI reproduction and full old-output parity. The usual bounded
exact arithmetic is retained; no global integer conversion limit is disabled.
Old reports/defaults and empirical source files are untouched. No new causal,
calendar, whole-society or Lean-proof claim is introduced.
