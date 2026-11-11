# Forward-looking owners with persistent residents

The opt-in `institutional_lab.bilateral_dynamic_policy` module closes a specific
boundary of the [persistent-resident path simulator](BILATERAL_RESIDENT_DYNAMICS.md):
owner policy choices can now anticipate how present policies change later
resident locations and moving funds. The solution is **one selected finite-horizon
Markov-perfect equilibrium of the two-owner game**. Residents still follow a
mechanical, myopic movement rule, so this is not an equilibrium of optimizing
owners and households together.

This is exact backward induction in a constructed game, not new empirical
calibration, a forecast, an infinite-horizon result or a new Lean theorem.
Nothing changes previous models, integrated-engine defaults or empirical inputs.

## Contract and period timing

Call `solve_bilateral_dynamic_policy(residents, *, horizon, admission_slots,
extraction_gains, exposures=(1,1), policy_biases=(0,0), owner_discounts=(1,1),
equilibrium_order=('RR','RX','XR','XX'))`.

The resident schema, limits and policy accounting are those of the persistent
simulator: 1–16 identified residents, signed per-period `owner_net_receipts`,
nonnegative moving cost and liquid funds, fixed unique admission priorities,
current-location departure/admission permissions, and two gross inbound quotas.
Fresh numeric inputs must be integers or `Fraction`, not floats or booleans;
numerators/denominators have a 128-bit limit. Receipts are **flows**, not repeated
future PV. Extraction gains remain separate enterprise increments available even
in an empty jurisdiction. There is no automatic population-scaled tax mechanism.

- `horizon` is an integer from 0 through 6, excluding booleans. There is no
  calendar duration. Horizon zero validates inputs and has no policy choice.
- `equilibrium_order` must list each of RR, RX, XR, XX exactly once. It is an
  explicit selection convention applied at **every** decision state.
- Owner-specific discount factors lie in [0,1]. The current period is
  undiscounted; zero discount ignores future owner payoffs, not current payoffs.
- Both owners observe remaining time, every location and every liquid balance,
  and know all stipulated model inputs. They choose simultaneous policies,
  independently randomizing when selected to mix. Neither observes the other's
  current policy before choosing.
- Residents observe the realized pair. A resident applies only for strict
  current utility improvement net of moving cost, with ties staying. Eligible
  applicants are admitted by priority under renewed gross inbound quotas.
  Movements are simultaneous; rejected applicants stay and pay nothing.
- Admitted residents pay again on every move, including returns. Locations and
  balances persist. Individual identities are fixed, with no income, borrowing,
  replenishment, entry, death or household formation.

## Backward induction and selection

The public state is `(remaining periods, locations, liquid balances)`. Earlier
policy history and move counts have no additional payoff relevance under these
assumptions. A repeated state is solved once; selection is identical after all
histories reaching that state. All states reachable from **any** policy sequence
are evaluated, including zero-probability and unilateral-deviation continuations.
An empty jurisdiction does not end the game.

At remaining horizon zero each owner's value is zero, with no terminal capital
value. At each earlier state, profile a has owner i's augmented payoff

`Q_i(state,a) = current_receipts_and_policy_payoff_i + delta_i * V_i(next_state)`.

The exact existing [two-policy Nash solver](POLICY_MIXED_EQUILIBRIA.md) finds
all static Nash support cells for this augmented game. If pure profiles exist,
the first in `equilibrium_order` is selected, even if other pure or mixed
equilibria also exist. Otherwise a two-by-two game has one interior independent
mixed equilibrium; that point is selected. Expected augmented payoffs become
the state's owner values.

The report checks both owners' R and X one-step deviations exactly. No positive
gain is allowed. The check includes the selected continuation after each
alternative profile. Backward induction and the finite-horizon one-step
deviation argument support the stated owner-game solution concept; they are
not machine-checked Lean proofs of the new Python implementation.

**Selection is an assumption, not a prediction.** The report retains the complete
static support cells conditional on the already-selected future continuations.
It does not enumerate the full dynamic equilibrium correspondence, alternate
continuation combinations, history-dependent punishments or correlations.
Changing the selection order can change earlier equilibria, not just break a
tie at the initial state. No unique outcome, socially preferred selector or
causal policy recommendation is implied.

## Reports and numerical bounds

`nodes` includes terminal and decision states, with deterministic IDs local to
that report. Each decision state retains all four transitions, admission lists,
current owner payoffs, next-state owner values, augmented payoff tables, static
Nash cells, selected probabilities and both pure-action deviation gains.
`root` identifies the initial state; `state_count` and `decision_state_count`
count deduplicated reachable states, not samples or evidence.

`expected_owner_payoffs` discounts separately for each owner from the current
state. Each resident's `expected_resident_net_utilities` is an **undiscounted**,
same-person cumulative utility account. It is not the objective residents
optimize, and utilities are never summed across people. Expected moving costs
are also kept separately. Each resident's terminal probability of jurisdiction
one determines the two expected terminal population counts. Fractional expected
counts are averages over modeled policy randomizations, not fractional people;
individual realizations always conserve the fixed population. Marginals do not
represent a joint terminal-location distribution or empirical uncertainty.

All reported exact numbers use rational strings. Computed arithmetic is bounded
to 8,192 numerator/denominator bits and fails with `ValueError` on overflow rather
than returning partial results. Derived funds may exceed the fresh-input
128-bit limit within a run; they are not resubmitted as new resident inputs.
There is no serialized checkpoint/resume API. Horizon six bounds the full
undeduplicated policy tree to 5,461 nodes, including at most 1,365 decision
nodes. Exact arithmetic may still reject a valid-looking large-fraction input
whose subsequent calculation exceeds the computed budget. Inputs are not
mutated; reversing resident input order preserves the full report.

The normalized input digest identifies scenario content, not executable identity,
authentication, prospective registration or empirical provenance.

## Constructed comparisons

```sh
python3 -m validation.bilateral_dynamic_policy.run_checks --output runs/dynamic-policy.json
python3 -m unittest tests.test_bilateral_dynamic_policy tests.test_bilateral_dynamic_policy_examples -v
```

The runner refuses to overwrite existing outputs or write under empirical and
historical trees. Nine retained scenarios are in
`validation/bilateral_dynamic_policy/examples.json`.

The base comparison starts one resident in each jurisdiction. Both have utility
4 under R and 0 under X in either location, moving cost 1, funds 2 and unrestricted
eligibility. Priorities are 0 then 1, with inbound quotas (1,1). Each contributes
per-period receipts 4 to their initially local owner and 1 to the other owner.
Extraction gains are (3,3), exposures and discounts are one, biases zero.

- With the default order, horizon one selects RR from the two pure equilibria
  RR and XX, with owner payoffs (4,4).
- At horizon two the selected path is RR, RR, with owner totals (8,8).
- At horizon three the initial augmented game has **only XR** as a pure
  equilibrium. The selected path is XR, RX, XX and owner totals are (14,19).
  The higher-priority resident moves twice, pays twice and exhausts their funds.
  The terminal population returns to one resident in each jurisdiction.
- If the order instead prefers XX, XR, RX, RR at every state, horizon three
  selects XX, XX, XX and totals (21,21). Neither comparison identifies which
  selector actual institutions would use or establishes a welfare ranking.

Thus extending a horizon can change current incentives when policy changes
future locations and exit liquidity. The result depends jointly on the chosen
finite horizon, resident myopia and continuation selection. It is not evidence
that foresight generally encourages extraction or restraint.

The `mixed_continuations` example uses different stipulated utility and receipt
tables and has no pure root equilibrium. At horizon three its exact extraction
probabilities are 79/197 and 239/784. All four profiles have positive probability
and the expected endpoint counts are nonintegers. These are independently
randomized owner policies in the constructed game, not measured behavior or
frequency estimates. Other cases retain zero discount, exhausted initial funds,
an initially empty jurisdiction and a zero horizon.

## Scientific boundary

Owners are forward-looking within a known finite horizon; residents are not.
There is no resident saving plan, strategic application, expectation formation,
endogenous income, service production, policy commitment, information asymmetry,
endogenous quota choice, bargaining or empirical parameter identification. A
full owner-household equilibrium, robust selection comparisons and calibrated
population dynamics remain separate scientific gaps.

Tests, exact deviation checks and independent finite-state comparisons establish
software/mathematical consistency under the declared assumptions. They do not
supply causal institutional rankings, empirical validation, infinite-horizon
stability, evolutionary stability, new Lean theorems or whole-society validation.
