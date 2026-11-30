# Policy competition with two active destinations

This opt-in exact model removes one boundary of the existing
[shared-exit game](SHARED_EXIT_GAME.md): the receiving destination no longer has
a fixed, passive policy. Both jurisdictions simultaneously choose restraint `R`
or extraction `X`; residents observe both policies before a single movement
round. All four profiles and all pure ruler Nash profiles are retained.

This is a constructed finite game, not an empirical institutional comparison,
an estimated migration model, a new scientific assay, a new Lean theorem or an
extension of the integrated society engine. Existing defaults, empirical inputs
and historical evidence do not change.

## Inputs and timing

Use `institutional_lab.bilateral_policy_competition.evaluate_bilateral_competition`.
It accepts 2–16 resident dictionaries and these keyword arguments:

- `admission_slots`: two integers from 0 to 16. These are **gross inbound
  quotas**, not net occupancy capacities. An outward departure does not free an
  additional slot. No total post-movement population cap is imposed.
- `extraction_gains`: two nonnegative immediate enterprise gains from X.
- `exposures`: two residual-claim exposures in [0,1], default (1,1).
- `policy_biases`: two signed private utility increments from X, default (0,0).

Each resident has exactly these fields:

- `id`: unique ASCII identifier of at most 64 alphanumeric/underscore/hyphen
  characters; `origin`: initial jurisdiction 0 or 1.
- `utility`: two jurisdiction rows, each `(utility_under_R, utility_under_X)`.
  X cannot improve stipulated utility in either row. Jurisdiction amenities and
  person-specific home preferences can differ. Utilities can be signed.
- `owner_net_pv`: two signed, destination-specific net future enterprise values
  if that resident settles in jurisdiction 0 or 1. They are fixed across policies,
  already discounted and net of service costs. Negative values are allowed.
- `moving_cost` and `liquid_resources`: nonnegative exact numbers on a common
  stipulated liquidity scale. Moving cost also enters that resident's declared
  utility scale. This conversion is an assumption, not a measured exchange rate.
- `departure_allowed` and `admissible`: booleans; the latter concerns the sole
  alternative destination. Liquidity, legal departure and admission eligibility
  remain separate from willingness.
- `priority`: unique integer from 0 to 1,000,000. Lower wins admission.

All quantities other than identifiers, flags and bounded integer fields require
Python integers or `Fraction`, not floats, booleans or numeric strings. Exact
inputs have a 128-bit numerator/denominator ceiling. Aggregates are checked
against an 8,192-bit budget. Both initial jurisdictions must be represented.
Input order does not change the result and input objects are not mutated.

For every policy pair, a resident wants the other destination only if its utility
there, less moving cost, is **strictly** greater than utility at its origin.
Ties stay. An applicant must also have enough liquidity, permitted departure and
admissibility. Each destination admits the first eligible applicants by priority
up to its own quota. Rejected applicants stay and pay no moving cost. Two-way
flows are simultaneous; both directions can occur under heterogeneous utilities.

This is a deterministic movement rule, not a solved strategic application game.
Applications are costless, with no alternative destination, strategic reporting,
congestion utility or applicant choice over priority. Quotas, utilities, legal
permissions and costs remain stipulated and policy-independent except for the
supplied utility rows. No endogenous border, enforcement or investment decision
is claimed.

## Owner accounting and deviation checks

For owner i, at any policy profile:

`future_PV = retained_residents_PV + incoming_residents_PV`

`payoff = exposure * (future_PV + extraction_gain_if_X) + private_bias_if_X`.

The baseline initial-resident PV equals retained PV plus lost PV. Incoming
residents are valued at the **receiving** jurisdiction, not by transferring the
origin's valuation. Receipts can differ across destinations. PV is not a
conserved resource or common welfare measure.

The extraction gain is a separate immediate enterprise increment stipulated
available under X, even if all initial residents later leave. It is not a tax
rate multiplied by final population. Do not include the same extraction,
service cost, sanction or private benefit in multiple terms. Exposures apply to
both enterprise gains and receipts, while private bias is unscaled. These
cardinal owner payoff units need not match residents' utilities.

For each owner at each profile, the report recomputes the **entire** outcome
after its unilateral policy switch. Its payoff gain decomposes into exposure
times the changes in retained PV, incoming PV and immediate extraction, plus
private bias change. A fixed passive-destination comparison can miss the
incoming-resident component and the opponent's policy dependence.

A profile is pure Nash exactly when both unilateral gains are nonpositive.
Strict pure Nash requires both negative. Ties remain visible. Empty pure sets
remain empty: there is no default selection, assertion that no mixed equilibrium
exists, or continuation through an invented outcome. Mixed equilibria are not
computed; even a list of strict pure equilibria is not a complete Nash set.
Nothing establishes coordination, dynamic commitment, coalition-proofness or ESS.

## Retained synthetic examples

Run from the checkout root:

```sh
python3 -m validation.bilateral_policy_competition.run_checks --output runs/bilateral-policy.json
python3 -m unittest tests.test_bilateral_policy_competition tests.test_bilateral_competition_examples -v
```

The runner rejects existing outputs and paths inside empirical or historical
trees. `validation/bilateral_policy_competition/examples.json` retains all six
explicit constructed scenarios, not a selected population or statistical sample.
The input digest identifies normalized scenario content; it is not proof of
external authentication, preregistration or executable implementation identity.

In the central example each jurisdiction starts with one resident. Utility is
4 under R and 0 under X, in either destination. Moving cost and liquidity are 1,
each destination admits one resident, and each owner gains 3 from X. An initial
resident has future net PV 4 at home but only 1 to the other owner. Owner payoffs
are (4,4) at RR, (5,3) at RX, (3,5) at XR and (7,7) at XX.

**Both RR and XX are strict pure equilibria.** A lone extractor loses its
resident to a restrained neighbor. At XX neither resident has a better outside
option, and a unilateral switch to R gains an incoming value of only 1 while
forgoing extraction gain 3. Residents each receive utility 4 at RR but 0 at XX.
These are individual comparisons, not a sum of interpersonal utilities or a
claim that the high-extraction equilibrium is empirically likely. A mixed
policy equilibrium also exists in this example and is outside the solver's scope.

Changing only incoming PV from 1 to 4 makes RR the unique pure equilibrium:
attracting the other resident then outweighs extraction. Closing both admission
quotas instead makes XX the unique pure equilibrium. Adding private X bias 4
also makes XX unique. Halving both exposures without private bias preserves the
two pure equilibria; zero exposure with zero private bias makes all four profiles
weak equilibria, none strict.

These examples isolate how rival policy, receiving-owner incentives, admission
and financial exposure alter this particular conditional game. They neither
estimate those quantities from SHED/CPS nor establish an actual regime ranking,
causal effect, empirical probability, whole-society validity or formal refinement.

The [overlapping financial claims exercise](PORTFOLIO_POLICY_COMPETITION.md)
holds the continuation fixed while adding explicit rival residual claims.
