# Stopping when continuation must be funded

Operating-cost scenarios can induce early stopping, but the preceding model
allowed unlimited financing. This addition makes working cash an explicit
feasibility state. It separates inability to continue from a forecast-based
preference to extract.

Run `python3 -m empirical.v24.liquid_stopping` to reproduce
`validation/liquid_stopping/report.json`. Initial banks are0,2,6 and unlimited;
operating cost is2, gross receipts remain(6,1,2), and horizon is3. These
financing settings were declared before evaluation. The22 origins, seven
inherited gains and three forecast/radius settings produce5,544 frozen policies.
Both equal-state and origin-stock summaries are retained. All previous
models/reports are unchanged.

## Timing, cash and objective

At a decision boundary, retaining requires bank b>=c. Pay c **upfront**,
transition to state j, then receive r_j next period. Next bank is b-c+r_j.
If b<c, retention is unavailable and extraction is the only action.
Extraction pays g now and terminates. The optimal continuation comparison is:

retain value = -c + delta * E[r_j + V(h-1,j,b-c+r_j)].

The robust planner minimizes over the same state/time rectangular TV row balls,
now including cash in the decision state. Ties retain when feasible. An
adversary may choose a row separately by time, labor state and cash state;
this is not a single unknown stationary matrix. Policies are frozen at origin.

The unlimited-financing benchmark has the **same upfront-cost timing** but
does not impose a bank constraint. It differs from the earlier operating-cost
assay, which charged cost at next-receipt time. Therefore differences from
that earlier report cannot be called a pure liquidity effect. Comparisons
within this new report hold timing fixed.

The objective is incremental discounted owner cash flows: gross receipts
minus operating costs plus extraction proceeds. Initial bank is a feasibility
resource, not a new reward. Since received cash is already counted in flows,
terminal cash is not added again as salvage. Capital has no acquisition,
interest, financing or opportunity cost in this scenario. Comparing banks is
not a net-benefit evaluation of giving someone money or extending credit.

Cash takes bounded integer values over the finite horizon; no rounding, clipping
or bank-cap saturation is used. A retained transition cannot overdraw a finite
bank. No implicit loan, forced intermediate transfer or negative-bank state
is used for finite financing.

## Evaluation and comparator

Evaluation propagates the frozen policy over the chronological observed monthly
core matrices, keeping state and cash jointly. The hindsight comparator knows
that full path but has the **same initial bank and funding restriction**.
This prevents blaming forecast error for actions that are infeasible even with
perfect future information. Stopping probabilities, unfunded stopping mass,
gross receipts, upfront costs and extraction proceeds reconcile exactly.

An unfunded stop means the bank is below cost when the policy stops. It does
not prove that financing relief would change that decision: stopping might
remain preferred even with financing. The same-state label is not a causal
effect estimate.

## Retained findings

Equal-origin/equal-state means, also averaging gains0..6; radius0:

| Initial bank | Forecast | Incremental value | Hindsight regret | Early extraction probability | Unfunded stopping mass |
|---|---|---:|---:|---:|---:|
|0|all methods|3|0|1|1|
|2|Pooled|6.042886|.00041688|.406168|.174168|
|2|Lagged|6.042970|.00033248|.409764|.173740|
|2|Identity persistence|5.490751|.55255127|.679467|.003188|
|6 or unlimited|Pooled|6.146882|.00056307|.234949|0|
|6 or unlimited|Lagged|6.146926|.00051870|.238648|0|
|6 or unlimited|Identity persistence|5.490751|.65669341|.679467|0|

Bank0 forces immediate extraction. Its zero regret is **not good forecasting**:
both policy and hindsight comparator have only one feasible action. Regrets
across banks use different feasible hindsight benchmarks and should not be
read as a ranking of financing regimes.

Bank6 exactly matches unlimited financing throughout this three-period grid.
This has an ex-ante explanation: six units can cover all three costs of two
even if every gross receipt were zero. No longer-horizon equivalence is claimed.

At bank2, raising ambiguity radius to .05 increases pooled early extraction
from .406168 to .588709, and regret from .00041688 to .06172534. The full report
retains all radii and both initial weightings. More conservative planning is
not guaranteed to improve hindsight performance on the particular target path.

## Limits and tests

Cash, costs, owner receipts and extraction gains are synthetic units, not
calibrated household savings, observed credit access or empirical institutional
exit costs. Labor transition rows remain policy invariant by assumption, and
their multi-month composition assumes Markov transport rather than tracking
the same observed people. No borrowing price or default process is estimated.
Development paths overlap and were previously inspected; the gain grid inherits
the earlier exploratory selection. There is no causal institutional effect,
confidence interval, welfare ranking or equilibrium claim.

Tests enumerate feasible small-horizon policies, verify upfront discounting,
unfunded retention rejection, zero-cost parity, increasing-bank planning values,
and sufficient-bank equivalence. Full report reproduction checks probability,
cash-flow and regret identities. Perturbing the final target changes outcomes
without changing the ordered frozen-policy hash.
