# Joint policy and admission incentives with two residents

The opt-in `institutional_lab.bilateral_joint_residents` module solves **one
selected finite-horizon Markov-perfect equilibrium of two policy owners and two
identified residents**. Owners choose simultaneous R/X policies. After observing
the realized policy pair, residents simultaneously decide whether to stay or
apply to move. Fixed priority allocates scarce admission slots. All four players
anticipate the resulting state-dependent future equilibrium, including changes
in location, funds, policy incentives and competition for admission.

This extends the [single-resident joint game](BILATERAL_JOINT_POLICY.md) to permit
strategic interaction between applicants. It does not treat a mechanically
rationed myopic migration path as an equilibrium. It is a constructed four-player
game, not calibrated migration, empirical evidence, a general institutional
ranking, evolutionary stability or a new Lean theorem. Existing models, defaults,
source data and historical findings are unchanged.

## Contract and timing

Call `solve_bilateral_joint_residents(residents, *, horizon, admission_slots,
extraction_gains, exposures=(1,1), policy_biases=(0,0), owner_discounts=(1,1),
resident_discount=1, application_order=('SS','SA','AS','AA'),
equilibrium_order=('RR','RX','XR','XX'))`.

- Exactly two records use the strict [persistent-resident schema](BILATERAL_RESIDENT_DYNAMICS.md).
  Each has an ID, origin, two-jurisdiction/two-policy utility table, signed
  per-period owner receipts, moving cost, liquid resources, departure/admission
  permissions and unique priority. Extraction cannot improve stipulated utility.
- **Resident arrays and application characters follow ASCII ID order**, listed
  explicitly in `resident_order`. The first resident is not necessarily the
  highest-priority applicant. Allocation separately uses ascending unique
  priority. Input-list order has no effect. Normalized input records retain the
  underlying simulator's priority order; match those records by ID.
- Horizon is an integer 0–4. Two gross inbound quotas are integers 0–16. Horizon
  zero still validates all inputs. Booleans are not accepted as numeric inputs.
- Exact integer or `Fraction` fresh inputs have at most 128 numerator/denominator
  bits; floats and numeric strings are rejected. Exposures and all discounts lie
  in [0,1]. Both residents share the supplied discount, not utility levels.
- Each selection order is a permutation of its four profiles, used at every
  state and counterfactual. These are substantive equilibrium-selection
  assumptions, not estimated behavioral rules.

At each period's public state, the owners independently choose R or X. Residents
observe both realized policies, then independently choose S (stay) or A (apply).
Application is feasible only with permission to depart and enter, enough moving
funds, and a positive destination quota. An eligible application is retained
even when another applicant would take the slot or the move loses current
utility. Residents cannot condition their simultaneous action on the other's
realized application.

Each destination admits applicants in fixed priority order up to its gross quota.
Rejected applicants remain in place and pay nothing. An admitted mover pays the
moving cost in both utility and liquid funds, including on returns. Quotas renew
each period and are not occupancy caps. Outbound departures do not create extra
inbound slots. The post-admission population determines current utility and
owner receipts, then becomes next period's public state.

Resident preferences, costs, eligibility, priorities, quotas and owner payoffs
are stipulated and common knowledge. Terminal values are zero, including unused
funds. There is no income, saving decision, borrowing, replenishment, entry,
death, household formation, endogenous admission policy or production model.
Owner receipts are flows, not repeatedly collected future present values.
Exposure scales receipts and extraction gains; private policy biases are
unscaled. Extraction gains may persist in empty jurisdictions.

## Backward induction

For each state, policy profile and feasible application profile, the solver
recomputes the allocation, individual costs and successor state. Resident i's
application-game payoff is current net utility plus its discount times its
expected value in that successor's selected future equilibrium. These are
individual payoffs, not a social objective.

The application game may be 1x1, 1x2, 2x1 or 2x2, depending on feasibility. The
solver enumerates its entire pure Nash set and selects the first profile in
`application_order`. If there is no pure equilibrium, the game must be 2x2 and
has the unique interior independent mixed equilibrium. The existing exact
[two-policy Nash solver](POLICY_MIXED_EQUILIBRIA.md) supplies that mixture after
relabeling actions. Unavailable applications are removed, not assigned arbitrary
penalties or included as fake strategies.

The owners' augmented policy-game payoffs average current owner payoffs plus
discounted successor owner values over this selected resident equilibrium. The
same pure-order/otherwise-interior-mix rule selects the owners' equilibrium.
Each player's value then averages over owner profiles and their respective
resident continuations. Owners and residents re-optimize after migration; there
is no promise to hold the original continuation policy fixed after a deviation.

Resident unilateral deviations hold the other resident's application probability
fixed and recompute admission plus future behavior. Owner deviations hold the
other owner's policy probability fixed, but use the new realized policy's own
resident equilibrium. Every feasible application profile, including suboptimal,
rejected and zero-probability choices, has a solved continuation. Exact runtime
checks reject positive one-step deviation gains. Finite backward induction
supports the stated equilibrium interpretation; no new Lean proof verifies this
solver or its equilibrium theorem.

This is **one selected equilibrium**, not the full dynamic correspondence.
Alternative pure selections, ties and mixed selections when pure equilibria
also exist may alter earlier incentives. The report gives complete conditional
pure Nash lists and the chosen mixture, not all static mixed support cells or
all combinations of future equilibria. Conditional independent mixing is
stage-specific: the probability of owner profile p and application profile a is
`Pr(p) * Pr(a | p)`. The four players are not generally independent
unconditionally. There is no public correlation device or private information.

## Reports and limits

`nodes` retains all feasible public states with report-local IDs, jurisdictions
and funds. Each nonterminal node includes `owner_equilibrium`, `can_apply` and
four policy `outcomes`. Each outcome has `resident_equilibrium` and all feasible
`application_profiles`, with admissions/rejections, costs, current utilities,
continuation values and successor IDs. Admission/rejection entries use resident
array indices. Each stage's equilibrium report gives its pure Nash profiles,
selected profile or mixture, action values, expectations and deviation gains.
`second_action_probabilities` means X for owners and A for residents.

Discounted `expected_resident_values` are separate from undiscounted
`expected_resident_net_utilities` and `expected_moving_costs`. Accounts remain
separate by person. Expected spending plus expected final funds equals current
funds for each resident. Terminal jurisdiction-one probabilities are individual
marginals; `root_expected_terminal_population` sums to two. They are model
expectations, not observed migration frequencies, confidence intervals or a
joint terminal-state distribution.

The separate opt-in [forward distribution audit](BILATERAL_JOINT_DISTRIBUTION.md)
computes that joint terminal law, including moving funds and dependence, from
the same selected equilibrium. It leaves this solver's report unchanged.

At elapsed t, each resident has at most t+1 move counts. Fixed costs determine
remaining funds and location parity. Thus at most `sum((t+1)^2, t=0..H)` public
states are needed: 55 states, 30 decision states and 480 policy/application edges
at H=4. Zero-cost paths merge states but retain distinct actions. Derived exact
arithmetic is capped at 8,192 numerator/denominator bits; overflow raises
`ValueError` rather than returning a partial report. Derived balances are not
revalidated as fresh 128-bit inputs. Inputs are not mutated, and the normalized
input hash is a content identifier, not empirical provenance or code identity.

## Reproducible examples

```sh
python3 -m validation.bilateral_joint_residents.run_checks --output runs/joint-residents.json
python3 -m unittest tests.test_bilateral_joint_residents tests.test_bilateral_joint_residents_examples -v
```

The runner refuses overwrites and output in empirical or historical trees.
Sixteen retained scenarios cover strategic scarcity, nonbinding admission,
owner and resident mixing, priority reversal, rejected applications, quota renewal, two-way
moves, indifference selection, closed admission, signed/discounted accounts and
zero horizon.

### A rejected application changes the other resident's incentives

Both residents begin in jurisdiction zero, with cost 1 and moving funds 3.
Resident a has priority over b. Their utilities (R,X) are:

- a: jurisdiction zero (5,2), jurisdiction one (2,1); owner receipts (3,4).
- b: jurisdiction zero (2,-2), jurisdiction one (5,3); owner receipts (5,0).

The horizon is two periods, extraction gains are (3,0), both quotas are one,
exposures and discounts are one, biases zero, and permissions open. The initial
owner equilibrium is XR. Its resident game has application payoffs:

- SS: (7,0)
- SA: (4,9)
- AS: (5,2)
- AA: (5,2)

AA is the only pure Nash profile. Resident a is admitted while b is rejected.
Given b applies, a prefers applying for total value 5 to staying for value 4,
even though a's current utility falls from 2 to 1. Rejection leaves b indifferent
between applying and staying against a's application. But AS is not equilibrium:
if b stays, a would switch from applying (5) to staying (7). Identical realized
migration does not imply identical strategic incentives.

Under the selected two-period equilibrium, owner values are (11,4), resident
values (5,2). With both quotas raised to two and everything else unchanged, the
initial owner equilibrium becomes RR and residents choose SA. Owner values are
(9,0), resident values (7,9). This is a conditional equilibrium comparison, not a
claim that observed quotas cause these changes or that one admission system is
generally superior.

### Scarcity can change owner mixing

A separate retained case starts both residents in jurisdiction zero. Resident a
has utilities ((0,0),(2,-1)), receipts (4,0), cost 1 and funds 3; b has utilities
((2,-1),(3,-2)), receipts (2,4), cost 0 and funds 3. Priorities are a then b,
horizon two, extraction gains (1,1), and other parameters as above. With quotas
one, owners mix with X probabilities (2/7,1/8), yielding owner values (17/4,4)
and resident values (149/56,15/4). With quotas two, the selected initial profile
is XR, with owner values (2,8) and resident values (3,6). These are exact game
probabilities, not measured policy frequencies.

### Resident mixing is needed in an off-path subgame

The `mixed_resident_continuation` fixture starts both residents in jurisdiction
one with funds 4. Resident a has utilities ((2,0),(3,-2)), receipts (2,1), cost 2;
b has utilities ((5,3),(4,-1)), receipts (-2,-3), cost 1. Priorities are a then b,
horizon three, quotas (1,1), extraction gains (1,0), and other parameters as above.
At the feasible off-path state with two periods left, locations (0,1), funds
(2,4), and observed XR, resident payoffs for SS,SA,AS,AA are respectively
(0,6),(2,7),(-1,6),(4,5). There is no pure Nash equilibrium. Application
probabilities (1/2,1/3) yield values (2/3,6), with zero one-step deviation gains.
This demonstrates why solving only pure or realized-path resident subgames is
insufficient. It does not claim that residents mix at the initial state or that
these probabilities describe observed behavior.

Larger populations, endogenous quotas and priorities, uncertainty and private
information, income and budgets, full equilibrium correspondence,
infinite-horizon results and empirical identification remain open. No causal
whole-society validation follows from this bounded example.
