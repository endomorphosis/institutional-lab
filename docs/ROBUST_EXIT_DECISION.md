# Decision robustness to transition misspecification

The earlier decision assay plugs one estimated transition row into a stipulated
exit game. This diagnostic asks whether its decision survives a neighborhood of
alternative rows, and evaluates a **deterministic (pure-action) minimax-regret**
choice when it does not. It does not estimate institutional exit behavior.

Reproduce with `python3 -m empirical.v24.robust_exit_decision`;
the retained output is `validation/robust_exit_decision/report.json`.
The same 24 revised-vintage CPS development origins, three origin-frozen
transition forecasts, and E/U/N states are used. No earlier reports, model
dynamics or forecast fitting rules change.

## Exact uncertainty set and decision rule

For a predicted probability row p, the scenario set is all probability rows q
with TV(p,q) = sum_i |p_i-q_i| / 2 <= epsilon. Radii are 0, .01, .05 and .1.
Receipts are discount 19/20 times (6,1,2). The sharp lower/upper expected
retention values L,U are computed by transferring at most epsilon mass from
low-receipt states to a highest-receipt state (and conversely for the minimum),
respecting source mass and destination capacity. Once no strict reward
improvement remains, unused budget is harmless. Exact rational witnesses are
retained. These are finite-simplex optimization bounds, not sampling confidence
bounds or a Lean-verified theorem.

At extraction gain g, retaining has worst regret max(0,g-L); extracting has
worst regret max(0,U-g). Select the smaller, retaining on ties. This minimizes
worst regret among the **two pure actions**, not over randomized mixtures:
a randomized action can improve worst regret when g lies strictly inside [L,U].
It is also not maximin payoff. All rows retain when g<=L; all extract when g>U;
otherwise the tie-retain point policies disagree somewhere in the ball.

The observed next-month row only evaluates the already chosen bounds/actions.
Its TV distance gives row coverage; its scalar receipt value gives value coverage.
Row coverage implies value coverage, but not conversely: different rows may have
the same receipt value. Conditional on value coverage, evaluated regret of the
selected action cannot exceed its calculated worst regret. An uncovered target
has no such guarantee. Tests perturb the final target and verify that every
bound, witness and action stays unchanged.

## Retained findings

Seven integer gains 0..6 are equally weighted. This is **not** the continuous
uniform-gain integral in the earlier assay. All origins receive equal weight;
the two state weightings are equal-state and origin-stock, not target exposure.

| Method | Radius | Equal-state row coverage | Equal-state value coverage | Mean grid regret |
|---|---:|---:|---:|---:|
| Pooled | .01 | .666667 | .736111 | 0 |
| Pooled | .05 | .972222 | .986111 | 0 |
| Lagged | .01 | .708333 | .819444 | 0 |
| Lagged | .05 | 1 | 1 | 0 |
| Identity persistence | 0 | 0 | 0 | .093232 |
| Identity persistence | .05 | .333333 | .666667 | .024111 |
| Identity persistence | .1 | .666667 | .666667 | .021502 |

At radius .1 both pooled and lagged cover every retained target row. Their
minimax pure actions remain identical to their point-forecast actions at every
tested radius and gain, and retain zero grid regret. That does **not** mean
their decisions are certified throughout each ball: at radius .1, respectively
8.53% and 7.74% of equal-weighted gain cases are ambiguous. A minimax choice
can stay the same even when another row would prefer the other action.

Persistence's robust choices change and its evaluated grid regret falls here,
but this is not a general dominance result or a reason to select a radius on
these targets. Radius .05 changes 4.76% of its equal-weighted gain decisions;
radius .1 changes 9.52%. Under origin-stock weighting its mean grid regret
instead runs .009386 at zero radius, .004457 at .05 and .001528 at .1.
Weighting materially changes both coverage and scoring.

## What this does not establish

Radii are explicit sensitivity scenarios, not fitted confidence levels or
statistically calibrated uncertainty. Outcomes were previously inspected,
windows overlap, and source revisions are retained: this is not a newly
untouched holdout. Reported fractions are finite development-grid averages,
not coverage probabilities for future populations. No radius is selected.

The game still assumes certain affordable departure after extraction, no
departure after retention, policy-invariant labor transitions and stipulated
owner receipts. Labor transitions are not observed institutional exits.
Robustness to a transition row ball does not repair those identification gaps,
nor does it jointly vary receipts, gains, exit costs or behavior. There is no
causal institutional effect, human welfare ranking, confidence interval or
evolutionary stability result.

Tests exhaust small rational simplexes against enumeration, check witnesses,
ties and degenerate rewards, reproduce the entire report, verify nested bounds
and conditional regret guarantees, and check target non-leakage.

[Finite-horizon stopping](STOPPING_EXIT.md) lets retention preserve later exit
options. Its rectangular maximin-payoff objective is distinct from this
one-period pure-action minimax-regret objective.

The [matched mixed-action comparison](MIXED_EXIT_REGRET.md) keeps the same
uncertainty sets and development targets. It separates the exact reduction
in worst-case regret from the change in regret at the observed values.
