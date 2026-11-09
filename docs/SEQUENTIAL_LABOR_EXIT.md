# Equal decision exposure: sequential sweep versus synchronous revision

The earlier synchronous/asynchronous comparison made two versus one policy
choices per physical opportunity. This separate model control holds both at
**two choices**, while changing what the second owner observes. It does not turn
the comparison into empirical causal identification.

## Exact sequential sweep

Each opportunity begins with one fixed current roster, labor state, free-slot
count and four-profile expected-payoff table. Choose order 0→1 or 1→0 uniformly.
Each owner revises exactly once, using fresh noisy-best-response randomness.
The first sees the old opponent action; the second sees the first owner's
**realized new action**. Only policy information changes during the sweep.

There is **no intermediate extraction payment, relocation, slot consumption or
labor transition**. After both decisions, realized policies generate extraction
once, one shared admission allocation, and one survivor labor transition. Lottery
utilities remain expectations over subsets, while actual admission outcomes
branch afterward and retain their correlation with fiscal path moments.

The exact random-order law is the equal mixture of deterministic order 01 and 10
laws. Those modes are exposed as diagnostics, not alternative headline choices.
Random order avoids privileging a named owner through a fixed first-mover rule,
but is itself an unestimated scenario assumption, not a fairness guarantee.

`revision_branches` shares the validated fixed payoff table across all protocols.
The original async/sync rules retain their outputs. The new
`sweep_fiscal_distribution(..., revision_rule='sequential_random_order',
admission_rule='priority'|'uniform_lottery')` also accepts `synchronous`,
`sequential_01` and `sequential_10` for comparison/diagnostics. All retain tiny
exact bounds: two residents, three opportunities and guarded arithmetic.

Synchronous still means two independent choices against the **old** profile.
Sequential sweep is not an equilibrium solver or full dynamic optimization.
Neither protocol recalculates labor or rosters during the information exchange.
At epsilon 1, each final profile has probability 1/4 under either sweep order;
noise is fresh, not one reused exploration draw.

## Retained original-HH fixture

Same source-derived transition/valuation matrix, U/E residents, net rewards 6/1/2,
per-current-resident gain 40, discount 19/20, epsilon 1/10 and capacities 0/1/2. After
three opportunities with one slot:

| Protocol / admission | P(initial U resident moved) | P(initial E resident moved) |
|---|---:|---:|
|Synchronous / priority|.985029|.004733|
|Sequential random order / priority|.985029|.004733|
|Synchronous / lottery|.959779|.029983|
|Sequential random order / lottery|.738952|.250810|

Equal exit probabilities under priority do **not** mean all outcomes agree.
Expected discounted owner 1 total is about 85.601460 under synchronous versus
103.274921 under sequential random order, because observed policy information
can alter extraction even when the same resident wins admission. With lottery,
owner 0/owner 1 totals are about 41.763306/83.503351 synchronous versus
59.029590/82.520471 sequential. These conditional synthetic fiscal totals do not
measure resident welfare, fairness, observed tax revenue or causal regime value.

Both protocols use two decision draws and one physical step per opportunity.
This controls the prior decision-count confound within the model, but ordering,
information, reward and clock assumptions are not empirically identified. The
one-source-month-per-opportunity clock remains imposed, and CPS marginal
transitions are not validated forecasts; prior development tests lost to
persistence. SHED is not used. Terminal continuation PV is excluded from fiscal
totals; no destination welfare or new source calibration is inferred.

## Reproduction and tests

```
python -m empirical.v24.sequential_labor_exit --output /tmp/sweep.json
python -m unittest discover -s tests -p test_sequential_labor_exit.py
```

Retained report: `validation/sequential_labor_exit/stress_assessment.json`.
Tests independently compose both deterministic orders and their equal mixture,
check anti-coordination/order symmetry, fresh epsilon 1/tie behavior and bounds,
and enumerate unmerged order/action/lottery/nontrivial-labor paths with cumulative
fiscal totals. State laws, means and raw second moments match exactly. Existing
synchronous results/report bytes, CLI reproduction and source/output protections
are verified. Previous defaults/reports and sources remain unchanged. No new
causal, welfare, whole-society or Lean-proof claim is made.
