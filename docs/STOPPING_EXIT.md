# Retain now, or exit: a finite-horizon diagnostic

The one-period exit diagnostics force a single choice. This addition makes
retention a continuation decision: an owner can retain now and extract later.
It separates a conservative planning objective from the payoff actually
evaluated on a subsequent transition path.

Reproduce with `python3 -m empirical.v24.stopping_exit`, retaining
`validation/stopping_exit/report.json`. There are 22 origins with three complete
subsequent months, three origin-frozen forecasts, seven gains 0..6 and radii
0,.05,.1: 1,386 policies. Each policy has three states at each of three remaining
horizons. Earlier forecasts, reports and simulator dynamics are unchanged.

## Timing and the objective

With h decisions remaining, extraction pays g immediately and ends the process.
Retention moves to next state j, earns receipt r_j, and allows continuation
there, both discounted once. Receipts are (6,1,2); discount is19/20.
There is **zero salvage** after the final retained transition, not an additional
free extraction. Write V_0=0. For each state i:

V_h(i) = max{g, discount * min_q sum_j q_j [r_j + V_(h-1)(j)]}.

The row q lies within total variation epsilon of the stationary origin-fitted
row p_i. Ties retain. The minimum uses exact rational mass transfer to the
lowest continuation-value state; minimizing rows are available from the core
solver. Row choices are independent across states and decision times. This
**rectangular** adversary can change its row after each state/time; it is not
a single unknown transition matrix fixed for the whole trajectory. Without
that assumption this Bellman recurrence need not solve the intended problem.

The objective is **maximin expected payoff**, not the previous one-period
minimax-regret objective. The model admits deterministic optimal Markov
policies under these specified finite-horizon rectangular assumptions.
It does not solve an institutional equilibrium, strategic exit game or human
choice model.

## Evaluation without target-fitted policies

At each origin the full remaining-time/state policy is frozen from its
forecast matrix. No refitting happens during the three subsequent months.
Evaluation uses the chronological sequence of observed next-month normalized
core E/U/N matrices, working backward only for arithmetic. Future receipts and
extraction proceeds are discounted from their actual decision time.

A separate hindsight dynamic program knows the entire future matrix sequence
and chooses its optimal policy. Reported regret is its expected value minus
the frozen policy's expected value. It is an **ex-post information benchmark**,
not an implementable forecast policy, realized individual payoff, or causal
counterfactual.

If every row of every target matrix lies in its origin-centered ball, the
evaluated frozen-policy value is at least the robust planning value. This is a
conditional lower-payoff guarantee, not a promise of lower regret. Full-path
coverage is stringent: all nine state/month rows must be covered, including
rows unreachable from a particular initial state. It is recorded once per
origin; repeating it over gains does not create more evidence.

## Development findings

A trial grid (0,3,6,9,12) produced zero regret for every method and radius.
**After seeing that result**, the diagnostic switched to the inherited integer
0..6 grid to expose decisions between those coarse gains. This is exploratory
development, not a prespecified experiment or untouched validation set. No
radius is selected as best.

Equal-origin/equal-state means, also averaging the seven gains:

| Method | Radius | Mean hindsight regret | Full-path coverage |
|---|---:|---:|---:|
| Pooled | 0 | 0 | 0 |
| Pooled | .05 | .00294448 | .727273 |
| Pooled | .1 | .00294448 | 1 |
| Lagged | 0 | 0 | 0 |
| Lagged | .05 | .00294448 | .863636 |
| Lagged | .1 | .00537877 | 1 |
| Identity persistence | 0,.05,.1 | .02652782 | 0 |

Greater uncertainty makes some policies more conservative and **increases**
evaluated regret here, even where all future rows are covered. This is
compatible with the conditional lower-bound guarantee. Pooled changes1.59% of
its policy cells at either positive radius; lagged changes1.59% at .05
and2.31% at .1. These fractions count all state/time policy cells, not realized
visits or people.

Origin-stock-weighted regrets are .00256412 for pooled at positive radii;
lagged has .00256412 at .05 and .00318209 at .1; persistence has .00840245.
State weights are initial stocks, not core exposure counts. Overlapping paths
and repeated gain scenarios are not independent observations.

## Limits and verification

CPS labor transitions are not institutional exits. The game stipulates
policy-invariant transition dynamics, affordable certain terminal departure,
and owner receipts; these mechanisms are not estimated from the source.
Composing monthly aggregate transition rows is a Markov transport assumption,
not tracking the same observed survey people across all three months.
Radii are scenarios, not statistical confidence sets. Sources are revised,
previously inspected development data. There is no human causal effect,
welfare ranking, confidence interval, whole-model calibration or formal
Lean refinement claim.

Tests compare nominal planning with all512 deterministic three-step policies,
check chronology with asymmetric time matrices, one-step parity, discount-zero
ties and zero salvage, and show rectangular minimizing witnesses attain the
robust value. Full retained reproduction checks nonnegative regret and the
conditional lower bound. Perturbing the final target changes evaluation but
not any forecast, policy or robust planning value.

[Forward stopping occupancy](STOPPING_OCCUPANCY.md) reconciles reached decisions,
cash flows and regret. It also proves an important scope limitation algebraically:
the retained gain/receipt bounds force waiting at every preterminal decision,
so this grid does not exercise genuine early-stopping variation.
