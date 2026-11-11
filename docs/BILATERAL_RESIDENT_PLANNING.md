# Forward-looking migration under known policy paths

The opt-in `institutional_lab.bilateral_resident_planning` module solves a
remaining boundary of the [persistent-resident simulator](BILATERAL_RESIDENT_DYNAMICS.md):
residents can now choose when to move in anticipation of future utility and
liquidity needs. Each resident maximizes their own discounted, finite-horizon
net utility under a **supplied, fully known deterministic policy schedule**.

Admission must be closed or provably nonbinding. This makes the resident
problems independent. It does not solve the strategic interaction between
forward-looking residents and [forward-looking owners](BILATERAL_DYNAMIC_POLICY.md),
whose separate solver continues to assume myopic residents. In particular,
feeding its selected policy path into this planner does **not** produce a joint
equilibrium: changing resident behavior generally changes owner incentives.

This is a constructed exact optimization model, not empirical calibration,
a prediction of mistakes or preferences, a new Lean theorem, or a policy ranking.
Existing engines, defaults, source snapshots and previous reports are unchanged.

## Input contract

Call `plan_bilateral_residents(residents, *, policies, admission_slots,
extraction_gains, exposures=(1,1), policy_biases=(0,0), owner_discounts=(1,1),
resident_discounts=None, tie_break='stay')`.

The strict resident schema and owner-account inputs are those of the persistent
simulator: 1–16 identified residents, fixed utility tables, signed per-period
`owner_net_receipts`, nonnegative moving cost and liquid resources, boolean
eligibility flags and unique priorities. Fresh exact numeric inputs must be
integers or `Fraction` values, not booleans, floats or numeric strings, and are
bounded to 128 numerator/denominator bits. Extraction may not raise the
stipulated resident utility at either location.

- `policies` is an explicit sequence of 0–64 joint profiles RR, RX, XR or XX.
  The entire sequence and its end are known in advance; there is no calibrated
  calendar duration, policy uncertainty or modeled commitment mechanism.
- Each gross inbound quota must be **zero or at least total population**, and
  at most 16. This sufficient restriction rules out competition for admission
  on every feasible counterfactual path, not merely on the selected path.
  Positive quotas below population are rejected even if an individual case
  might happen not to ration anyone. Priority is retained for input compatibility
  and deterministic reporting, but cannot ration under this contract.
- `resident_discounts` is either omitted/`None` (all one) or a dictionary with
  exactly one exact value in [0,1] for every resident ID. Owner discount factors
  remain separate and affect only owner accounts, never resident choices.
- `tie_break` is `stay` or `move` and selects among equally valued Bellman
  actions at every state. All optimal actions remain visible in the report.
  This choice is an assumption, not an estimated equilibrium selection rule.

Resident utility is cardinal and comparable over that same person's periods.
Moving cost subtracts the same stipulated numerical amount from both utility and
liquid funds, on every move including a return. This conversion is not estimated.
Unused terminal liquidity and terminal location have **zero terminal value**.
There is no income, borrowing, replenishment, interest, consumption choice,
family formation, birth or death. Retained liquidity matters only for future
moving feasibility. This is not a complete household saving model.

## Exact optimization and myopic comparison

An individual public state is `(period, current jurisdiction, liquid funds)`.
The resident chooses stay or, if departure/admission permissions, open destination
and affordability allow it, move. An admitted move changes location and pays its
cost before that period's utility is received. Empty jurisdictions are allowed.

For resident r with discount d, backward induction uses

`V(t,s) = max_a [u(t,s,a) + d * V(t+1,next(s,a))]`,

with terminal value zero. All feasible actions are evaluated, **including moves
with a current utility loss**, and every feasible continuation state is retained.
Identical states share one value and selected action. This computes individual
Bellman-optimal policies, conditional on the known schedule and no rationing.

The comparison policy uses the previous simulator's strict current-utility
improvement rule, with ties staying. Its actual sequence is evaluated with the
**same resident discount** as the optimum; the discount does not change the
myopic decision rule. Its accounts are checked against that simulator at runtime.
For d=0 and the default stay tie rule, selected actions agree at every state.
With d=0, later actions have no weight in the initial objective, but the solver
still chooses a Bellman optimum at each later state. It does not enumerate all
full paths tied solely from the initial perspective.

For each resident, `myopic_regret = optimal_value - myopic_value` is nonnegative.
The report also decomposes that difference along the **myopic path**: each chosen
action loses `V(t,s) - [u(t,s,a) + d*V(t+1,next(s,a))]`; summing these losses with
weights `d^t` exactly recovers root regret. These are one-action losses relative
to optimal continuation, not repeated comparisons of whole remaining myopic
paths. On the selected optimal path every such loss is zero. Runtime checks
verify both the decomposition and the objective totals without using assertions.

## Report and bounds

Each `resident_plans[id]` contains the root, every reachable node, its optimal
and myopic values, feasible action transitions, complete tied optimal-action
list, selected and myopic actions, state count and regret. Node IDs are local to
that resident's report. Node `period` is zero-based; trajectory period labels
are one-based. Terminal nodes contain zero values and no action menu.

The `optimal` and `myopic` accounts retain their period-by-period actions,
locations, balances, utility, spending, discount factors, Bellman losses and
owner receipts/payoffs. Final populations and both discounted/undiscounted
individual utilities and owner totals are separate. No utilities are summed
across residents. Owners receive exposure-scaled destination-specific flow
receipts plus extraction increments, and unscaled private policy biases.
Extraction increments can exist in an empty jurisdiction, as in the predecessor.
Owner-account comparisons are not solved owner best responses or welfare claims.

With a constant positive moving cost, move count determines both location parity
and remaining funds, so there are at most `(H+1)*(H+2)/2` nodes per resident: 2,145
at the 64-period limit. Zero-cost paths merge more states. There are at most
34,320 nodes across 16 residents, without enumerating their joint state space.
Inputs are not mutated; reversing resident input order preserves the report.

Arithmetic is bounded to 8,192 numerator/denominator bits. Overflow fails with
`ValueError` instead of returning partial output. Derived balances may exceed
the fresh-input 128-bit limit and are not revalidated as new inputs mid-run.
A normalized input digest identifies scenario content, not executable identity,
empirical provenance, authentication or prospective registration.

## Reproducible constructed cases

```sh
python3 -m validation.bilateral_resident_planning.run_checks --output runs/resident-planning.json
python3 -m unittest tests.test_bilateral_resident_planning tests.test_bilateral_resident_planning_examples -v
```

The runner refuses existing output files and writes under neither empirical
inputs nor historical trees. Eleven examples are retained in
`validation/bilateral_resident_planning/examples.json`.

**Foregoing a current exit.** One resident begins in jurisdiction zero, has
utility 4 under restraint and 0 under extraction in either jurisdiction, moving
cost 1, liquid funds 1 and discount 1. The known three-period policy path is
XR, RX, RX, with open nonbinding admission. Myopia moves immediately, receives
net utilities 3, 0, 0 and cannot afford a return. Planning stays throughout,
receives 0, 4, 4 and retains the moving funds. The same person's totals are
8 versus 3; regret 5 is concentrated at the first decision. This is a
finite-horizon conditional opportunity cost, not an observed failure of exit.

**Accepting an immediate loss.** A different resident gets utility 0 at their
initial location and 2 at the other under either policy. Moving costs 3, funds
are 3, and three RR periods are known. Moving immediately gives -1, 2, 2,
total 3, while myopia never moves and receives zero. With discount 1/4, the
optimal policy also stays. Thus current utility improvement is neither a
necessary nor sufficient test for the optimal move in the stated path model.

**Tie dependence.** Over two RR periods, changing that cost and budget to 4
makes moving immediately and staying equally optimal at value zero. The
explicit tie selector changes the terminal location and owner receipt totals
without changing the resident's optimum. No unique population response or
causal institutional ranking follows from the utility optimum alone.

Other examples retain two residents, a closed destination, free movement,
zero resident discount, fractional/signed owner accounts and an empty schedule.
All outcomes depend on stipulated information, preferences, budgets, terminal
conditions and policy paths. Full owner-household equilibrium, binding admission
competition, uncertainty, endogenous income/saving and empirical identification
remain open scientific gaps. Exact tests and Bellman consistency do not supply
new formal proofs, empirical evidence, evolutionary stability or whole-society
validation.
