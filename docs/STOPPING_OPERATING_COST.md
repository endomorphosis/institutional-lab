# Operating costs and genuine early stopping

The preceding occupancy audit showed that nonnegative receipts and small
constant extraction gains force every retained policy to wait until its last
decision. This sensitivity study relaxes that payoff restriction explicitly,
rather than treating a three-period horizon as evidence of early timing choice.

A constant operating cost c is charged **for each retained transition**, at the
same next-period time as the receipt. Net receipts are (6-c,1-c,2-c). Nothing
is charged after extraction. Costs0,1,2,3 were declared before this assay ran;
the inherited gains0..6 were exploratory in the earlier stopping work.
Costs are hypothetical receipt units, not estimated dollar costs or measured
institutional burdens. None is selected as the correct scenario.

Run `python3 -m empirical.v24.stopping_cost` for
`validation/stopping_cost/report.json`. There are22 origins, three methods,
seven gains, three radii and four costs:5,544 frozen policies and11,088 audits
under equal-state and origin-stock initial weights. All earlier reports and
forecasts remain unchanged.

## Model extension and accounting

The core stopping solver/evaluator now accepts **signed net receipts**.
Negative returns do not invalidate finite-horizon Bellman planning, since
extraction remains available and the horizon is bounded. Zero-cost inputs
reproduce the previous report exactly.

This is an owner expected-value model without liquidity or borrowing constraints:
a hypothetical negative receipt does not trigger bankruptcy, forced exit or an
unfunded balance-sheet transfer. It must not be interpreted as executable
household finance or a conserved resource ledger.

The recurrence remains maximin expected payoff under state/time rectangular
TV balls, not minimax regret. Retention earns discounted net next-state receipt
plus continuation; extraction pays g now and terminates; terminal salvage is0.
Worst rows can vary with state and decision time. Evaluation uses the frozen
policy and the chronological observed core matrices, with a hindsight policy
knowing the whole path as comparator.

The audit separates gross receipts, operating costs, net receipts and extraction
proceeds. For a fixed policy, expected discounted cost is c times discounted
retained-transition mass. Cost is not charged to already extracted mass or
again at the opening boundary. Gross receipts minus costs plus extraction
equals evaluated policy value exactly. Regret remains a nonnegative difference
from the hindsight optimum, even if a forced policy has negative net value.

## Early exit is now possible, but not uniformly required

The sufficient waiting margin is
delta*(r_min-c+g)-g. Its failure allows early stopping, but does not force it.
At cost1, pooled and lagged policies still never extract early in this grid;
identity persistence extracts early with mean probability .293333 under
equal-state weighting. At cost2 and3, all three methods can exercise early
stopping. That variation was absent at zero cost.

Equal-origin/equal-state means, also averaging seven gains; early extraction
means time0 or time1, excluding the final time2 decision:

| Cost | Method | Radius | Early extraction probability | Hindsight regret |
|---|---|---:|---:|---:|
|2|Pooled|0|.171754|.00031963|
|2|Pooled|.05|.418590|.09573914|
|2|Pooled|.1|.487817|.13744695|
|2|Lagged|0|.172819|.00021686|
|2|Lagged|.05|.426224|.09797991|
|2|Lagged|.1|.505056|.14537721|
|2|Identity persistence|0|.631289|.73414933|
|2|Identity persistence|.05 or .1|.679467|.77559838|
|3|Pooled|0|.540953|.00702912|
|3|Lagged|0|.568899|.00510649|

Conservative planning induces substantially more early extraction in the
cost2 scenarios, with larger evaluated hindsight regret. That is not a
contradiction: maximin payoff protects against specified adverse rows and does
not promise best hindsight performance on the particular realized path.
The full report retains both weightings, all costs/radii, time-resolved stopping,
cost/PV decomposition and per-gain results. No preferred policy or radius is
selected from these inspected outcomes.

## Scope and verification

This isolates one stipulated payoff mechanism. It does not estimate operating
costs, receipt responses, affordability, institutional exit demand or causal
effects. Labor transition matrices remain policy invariant by assumption.
Composing aggregate monthly survey rows remains a Markov transport assumption,
not longitudinal person tracking. Forecast origins overlap, source vintages
were revised, and this is inspected development data. There is no confidence
interval, welfare ranking, institutional validation or equilibrium claim.

Tests compare signed-receipt nominal planning with all512 deterministic
three-step policies, verify adverse-row witnesses attain robust planning
values, and check monotonic planning values as costs rise. Negative-return,
zero-gain, retained-cost timing and immediate-extraction cases are explicit.
Report reproduction verifies exact arithmetic, all cash-flow/probability/regret
identities and zero-cost parity. The original stopping report reproduces
unchanged after the core's signed-receipt extension.

[Cash-feasible stopping](LIQUID_STOPPING.md) adds working-capital constraints,
with an unlimited-financing benchmark using the same upfront-cost timing.
It deliberately does not treat differences from this next-receipt-time cost
assay as pure liquidity effects.
