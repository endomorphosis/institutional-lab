# Which stopping decisions are actually reached?

The stopping-policy report counts state/time policy cells. That does not measure
how often those decisions are reached. This addition follows probability mass
under each frozen policy and decomposes its hindsight regret into reached
decisions. It also exposes a structural limitation of the retained stopping game:
**none of its policies can extract early under the retained payoff bounds**.

Reproduce with `python3 -m empirical.v24.stopping_occupancy`; output is
`validation/stopping_occupancy/report.json`. The prior22 origins, seven gains,
three methods and three radii are unchanged. Two initial-state weightings give
2,772 forward audits, aggregated into18 method/radius/weighting summaries.
Hashes bind the ordered full audits to the source stopping report. No forecasts,
policies, prior reports or engine dynamics are changed.

## Exact accounting

At decision time t, mu_t(i) is unextracted probability mass in state i.
Extraction removes that mass immediately and pays g discounted by delta^t.
Retained mass transitions through the supplied chronological matrix and earns
next-state receipts discounted by delta^(t+1). No mass returns after extraction.
The final retained mass has zero salvage.

The audit reconciles:
- total extracted mass plus terminal unextracted mass =1;
- discounted receipt flows plus discounted extraction flows = policy value;
- the occupancy-weighted hindsight decision gaps = total hindsight regret.

For hindsight value V*_t and the frozen action a, define the one-step gap as
V*_t(i) minus g when a extracts, or minus
delta times E[r_j + V*_(t+1)(j)] when a retains. The contribution is
delta^t mu_t(i) times this gap. Summing over times/states telescopes to
initial hindsight value minus policy value. The gap assumes optimal continuation
after this single decision; it is not the full remaining loss of the frozen
policy at each node, which would double-count future mistakes.

Mass follows the **frozen policy**, not the hindsight policy. Unreachable bad
actions contribute zero. Tied actions may disagree with the hindsight tie-retain
convention while contributing zero regret. Positive-gap exposure is therefore
reported separately from action disagreement. These are exact finite-model
identities implemented/tested in Python, not a Lean refinement proof.

## The retained horizon does not exercise early stopping

At any preterminal decision there is at least one decision left after retaining.
Thus V_(h-1)(j)>=g for every state, since extraction remains available.
If delta*(r_min+g)>=g, retaining weakly dominates extracting now for every
probability row, including every row in a TV ball. Ties retain.

Here r_min=1 and delta=19/20, so the sufficient condition is g<=19.
Every inherited gain0..6 satisfies it strictly. The report retains margins
.95,.90,.85,.80,.75,.70,.65. Consequently every policy retains at the first
two decisions. **All observed extraction and regret occur at the last decision.**
This also applies to the earlier coarse trial gains0,3,6,9,12.

The third-period diagnostic still evaluates three-step transport and future
receipt values, but it does not demonstrate meaningful early-exit timing choice.
That requires a changed payoff setting where waiting need not dominate, such
as larger extraction gains relative to receipts, negative ongoing returns,
or a different opportunity/cost process. Such settings must be separately
justified, not tuned until a preferred institution wins. Failure of the
sufficient inequality permits early extraction; it does not require it.

## Retained exposure and losses

Equal-origin/equal-state averages, also averaging seven gains:

| Method/radius | Extraction probability at final decision | Positive-gap share of decision visits | Hindsight regret |
|---|---:|---:|---:|
| Pooled or lagged,0 | .368015 | 0 | 0 |
| Pooled,.05 or .1; lagged,.05 | .429235 | .020407 | .00294448 |
| Lagged,.1 | .435480 | .022488 | .00537877 |
| Persistence,all three radii | .456900 | .029628 | .02652782 |

Every initial unit reaches all three decisions in this retained grid, so the
visit denominator equals3. This is not a statement that2.04% of people suffer
a loss: a unit can visit multiple decision states, and the numbers are model
probabilities, not observed person counts. The same .05 pooled/lagged scenario
has origin-stock-weighted final extraction probability .366444 and positive-gap
visit share .017776. Weighting changes the estimand.

The final unextracted mass is the complement of final extraction here, not
an additional departure or final free payoff. Time/state regret contributions
and per-gain results remain in the report, rather than attributing all effects
to an aggregate policy-cell count.

## Interpretation and tests

This inherits the stopping report's explicit exploratory gain-grid selection,
rectangular maximin planning assumption, and hindsight comparator. Monthly
aggregate core transition rows are composed as Markov probabilities; they do
not identify the same survey individuals or observed institutional exits.
The contribution decomposition is model accounting, not an institutional
causal mediation analysis, and supplies no confidence interval or welfare claim.

Tests enumerate trajectory cash flows, check mass conservation and discount
timing, unreachable errors and ties, all-retain/all-extract policies, zero
discount, and invalid inputs. They verify the sufficient waiting condition,
including its equality boundary and an early-extraction case beyond it.
The retained report reproduces exactly and reconciles every aggregate identity.

[Operating-cost sensitivity](STOPPING_OPERATING_COST.md) explicitly introduces
signed net continuation receipts. It exercises early stopping without claiming
the hypothetical costs are empirically identified.
