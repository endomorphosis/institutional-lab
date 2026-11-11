# Joint policy and migration incentives with one resident

The opt-in `institutional_lab.bilateral_joint_policy` module solves **one selected
finite-horizon Markov-perfect equilibrium of two policy owners and one mobile
resident**. All three optimize their own expected discounted payoffs. Owners
anticipate migration; the resident anticipates how location and moving funds
change future owner policies. Owners re-optimize after each realized state, so
future policy is not a promised schedule.

This closes a deliberately small part of the gap between the
[owner-only dynamic game](BILATERAL_DYNAMIC_POLICY.md), whose residents are myopic,
and the [resident planner](BILATERAL_RESIDENT_PLANNING.md), whose policies are
exogenous. It does not combine their separately selected paths or assume their
incentives remain valid after changing behavior. Exactly one resident is a
substantive restriction, not a representative-household calibration or a solution
of competition between households.

These are constructed exact game outcomes, not empirical evidence, estimated
preferences, causal policy rankings, an ESS claim or a new Lean theorem. Existing
models, defaults, data sources and historical findings are unchanged.

## Contract and timing

Call `solve_bilateral_joint_policy(residents, *, horizon, admission_slots,
extraction_gains, exposures=(1,1), policy_biases=(0,0), owner_discounts=(1,1),
resident_discount=1, tie_break='stay', equilibrium_order=('RR','RX','XR','XX'))`.

- `residents` must contain **exactly one** record, with the strict schema from
  the [persistent simulator](BILATERAL_RESIDENT_DYNAMICS.md): identity, origin,
  two-by-two utility table, signed per-period owner receipts, nonnegative moving
  cost and liquid resources, boolean departure/admission permissions, and
  priority. Extraction cannot improve stipulated resident utility.
- Horizon is an integer 0–8, excluding booleans. Horizon zero still validates all
  inputs and returns zero objective values and unchanged location/funds.
- Two gross inbound quotas are integers 0–16. Zero closes that destination;
  every positive quota is nonbinding with one resident. Priority is retained for
  schema compatibility but never rations anyone.
- Each player's discount lies in [0,1]. Fresh numerical inputs must be integers
  or `Fraction` values, not floats, booleans or numeric strings, with at most
  128 numerator/denominator bits.
- `tie_break` is `stay` or `move`. `equilibrium_order` is a permutation of the
  four joint policy profiles. Both are explicit strategy-selection assumptions
  applied at every state, including states not reached in selected play.

Each period starts with a public state of remaining time, location and liquid
funds. Owners choose simultaneous R/X policies, independently randomizing when
mixing. The resident observes the **realized pair**, then stays or makes a
permitted, affordable move to an open destination. Each move, including returns,
subtracts its cost from both utility and funds before current utility and owner
receipts are realized. That common numerical conversion is stipulated, not
estimated. Future policy follows the resulting state.

All information, preferences and accounting rules are common knowledge. Each
player's utility is cardinal and comparable over their own periods. Terminal
values are zero, including unused funds. There is no borrowing, income,
replenishment, entry, death, household formation or endogenous tax production.
Owner receipts are flows, not repeatedly collected future present values.
Exposure scales receipts and extraction gains; private biases are unscaled.
Separate extraction gains can remain positive in an empty jurisdiction.

## Backward induction and equilibrium scope

At each state s and realized profile a, each feasible resident action m has

`W(s,a,m) = current resident utility(s,a,m) + resident_discount * V_resident(next(s,m))`.

The solver retains both feasible actions even if a move loses current utility,
keeps all maximizing actions, and selects one using `tie_break`. Future resident
value uses future **state-dependent equilibrium owner policies**, not policies
held fixed from the original trajectory. For owners, the profile payoff is

`Q_i(s,a) = current owner payoff(s,a,selected_m) + owner_discount_i * V_i(next(s,selected_m))`.

The existing exact [two-policy Nash solver](POLICY_MIXED_EQUILIBRIA.md) computes
the static Nash support cells of this augmented owner game. The first pure Nash
profile in `equilibrium_order` is selected if any exist, even if mixed alternatives
also exist. Otherwise the unique interior independent mixed equilibrium is
selected. Each player's state value averages that player's profile-contingent
value over this owner policy distribution. The resident never optimizes against
an artificial average policy.

Every feasible resident continuation and every policy profile is solved,
including resident-suboptimal, unilateral-deviation and zero-probability paths.
Identical public states share a continuation. Exact checks reject any positive
one-step owner deviation gain or nonoptimal selected resident action. Finite
backward induction and the one-step deviation argument support the stated
three-player equilibrium interpretation; these checks are not machine-checked
Lean proofs of this new solver.

This is **one selected equilibrium**, not the full dynamic equilibrium set.
Resident indifferences can also support mixed actions, and alternative resident
responses can change owner equilibria. The report retains tied resident actions
and conditional static owner support cells, but does not enumerate those joint
continuation combinations or history-dependent equilibria. Changing either
selector can change earlier incentives and payoffs. The equilibrium claim is
conditional on the stated timing, information, horizon and preferences.

## Report and numerical limits

`nodes` contains all reachable states with report-local IDs. Every nonterminal
node includes four `outcomes`; each includes every feasible action, successor,
current and continuation resident values, owner receipts/payoffs, complete
resident tie sets and resident deviation gains. It also reports a strict current
utility `current_utility_myopic_action` as a **local diagnostic**, not a full
alternative equilibrium or path regret calculation.

Each node retains the owner Nash cells, selected pure profile or mixing
probabilities, both pure-action owner values and deviation gains. The report
separates the discounted `expected_resident_value` objective from
`expected_resident_net_utility` and `expected_moving_cost`, which are undiscounted
accounts. Remaining funds and terminal location probabilities are separate;
expected spending plus expected final funds equals current funds. Root expected
terminal populations sum to one. These are model expectations, not observed
population fractions or empirical confidence intervals.

With a positive constant cost, move count determines both location parity and
remaining funds. At horizon H there are at most `(H+1)*(H+2)/2` states, or 45 at
H=8, with 36 decision states and at most 288 profile/action edges. Zero-cost
paths merge states while retaining distinct stay/move actions. Derived arithmetic
is bounded to 8,192 numerator/denominator bits, including the static Nash solver;
excessive arithmetic raises `ValueError`, not a partial report. Derived balances
are not incorrectly rechecked as fresh 128-bit inputs. Inputs are not mutated.
The normalized input digest identifies scenario content, not executable identity,
empirical provenance or a prospective registration.

## Reproducible constructed examples

```sh
python3 -m validation.bilateral_joint_policy.run_checks --output runs/joint-policy.json
python3 -m unittest tests.test_bilateral_joint_policy tests.test_bilateral_joint_policy_examples -v
```

The runner refuses existing outputs and writes under neither empirical input
nor historical trees. Eleven retained examples cover joint incentives, terminal
choices, zero resident discount, mixed owners, a current-loss move, two resident
tie selectors, reversed owner ordering, closed admission, fractional/signed
accounts and zero horizon.

**An anticipated migration response changes owner policy.** One resident starts
in jurisdiction zero, gets utility 4 under restraint and 0 under extraction in
either location, has moving cost 1 and funds 2. Their per-period receipts are 4
for owner zero when located there and 1 for owner one when there. Both extraction
gains are 1, exposures and discounts are 1, biases are zero, and admission is
open. The known horizon is two periods.

The earlier owner-only game with a mechanical myopic resident selects XX in
both periods, giving owner totals (10,2) and resident utility zero. The joint
game instead selects RX initially, then XX after the resident stays. Owner totals
are (9,2) and the resident's value is 4. Under the initial counterfactual XX, the
optimizing resident would move despite current net utility -1, inducing the next
state's RX owner equilibrium and a return yielding 3. That deviation-contingent
resident value is 2 versus zero from staying. Owner zero therefore prefers the
initial RX payoff 9 to its deviation XX payoff 5. The example demonstrates
feedback between migration strategy and owner incentives, not a general welfare
or institutional-ranking result.

**Tie sensitivity.** With zero resident utility, zero moving cost and one
period, stay and move are equally optimal. The two tie selectors change terminal
location and owner receipts without changing resident value. A selected optimum
alone does not identify a population response or owner payoff.

**Mixing.** A free-moving resident with utilities (2,-2) at jurisdiction zero and
(4,1) at jurisdiction one, owner receipts (4,4), extraction gains (2,2) and a
three-period horizon produces independent owner extraction probabilities (1/2,1/2)
and resident value 33/4. This is an exact constructed strategy distribution,
not observed policy frequencies or a forecast.

Multiple optimizing households, admission rationing, incomplete information,
uncertain preferences, endogenous income/saving, endogenous institutions,
infinite-horizon behavior and empirical identification remain open. No
whole-society validation or causal superiority of an institution follows.
