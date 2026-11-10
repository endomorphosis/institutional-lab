# Persistent residents across bilateral policy changes

The opt-in `institutional_lab.bilateral_resident_dynamics` module addresses a
boundary of the [one-period bilateral game](BILATERAL_POLICY_COMPETITION.md) and
its repeated-episode extensions: residents no longer reset to their original
locations with fresh moving funds. Each person's location and remaining liquid
resources carry forward. They can return or move repeatedly, paying on each
admitted move. A jurisdiction can empty and subsequently receive residents.

This is an **explicit policy-path simulation**, not a dynamic equilibrium or
forward-looking migration model. No policy sequence is selected. Individual
identities are fixed; population composition changes by migration, not birth,
death, arrival, replacement, household formation or labor transitions. Nothing
changes the previous games, integrated engine, defaults or empirical inputs.

## Interface and timing

Call `simulate_bilateral_residents(residents, *, policies, admission_slots,
extraction_gains, exposures=(1,1), policy_biases=(0,0), owner_discounts=(1,1))`.

- Supply 1–16 resident dictionaries, including populations initially entirely in
  one jurisdiction. Each has `id`, `origin`, `utility`, `owner_net_receipts`,
  `moving_cost`, `liquid_resources`, `departure_allowed`, `admissible`, `priority`.
- IDs are unique 1–64-character ASCII alphanumeric/underscore/hyphen strings.
  Origin is integer 0 or 1. Priorities are unique integers in [0,1,000,000]; lower
  wins. Input ordering does not matter and input objects are not mutated.
- Utility has two destination rows `(R_utility, X_utility)` with X no higher
  than R. Utilities can be signed. Moving cost and initial liquidity are
  nonnegative. Permission flags must be booleans. They apply to the **current**
  origin and alternative destination on every move, including returns, rather
  than solely the initial departure.
- `policies` is an explicit list/tuple of 0–64 strings `RR`, `RX`, `XR` or `XX`.
  No calendar duration is attached to a period. An empty list validates inputs
  and reports unchanged locations/resources and zero cumulative accounts.
- `admission_slots` is two integers in [0,16]. Each is a **gross inbound quota
  renewed every period**, not a destination occupancy cap. Outbound movement
  does not free extra slots. There is no net-population constraint.
- Extraction gains are two nonnegative per-period enterprise increments from
  X. Exposures and owner discounts are exact values in [0,1]. Private X policy
  biases can be signed. All remain fixed through the supplied path.

Each period observes the supplied policy pair, then follows this ordering:

1. Each resident compares staying at their **current** location with the other
   location's current utility less their moving cost. Only strict improvement
   creates demand; ties stay. Future policies and future options are ignored.
2. Demand becomes eligible only when current funds cover the cost and both
   permission flags hold. Each destination separately admits eligible applicants
   in fixed priority order up to its quota. Movements are simultaneous.
3. Only admitted movers change location and pay cost. Rejected applicants stay
   and pay nothing. A person can move at most once in a period.
4. Utilities and owner receipts are evaluated at the post-movement locations.
   All locations and remaining funds carry into the next period.

Reports retain demand, eligibility, admitted and rejected applicants, unused
quotas, before/after locations and funds, and each person's cumulative costs,
move count and utility. `unaffordable_to`, `departure_blocked_to` and
`admission_blocked_to` refer only to residents who want to move. These lists can
**overlap**; they are not additive decompositions of failed moves.

## Financial and utility accounts

`owner_net_receipts` contains each resident's signed **per-period**,
destination-specific net contribution after movement. The module deliberately
rejects `owner_net_pv`: repeatedly receiving an already-discounted capital value
would double-count its future stream. No automatic conversion from PV to a flow
is supplied. Testing one-period numeric compatibility with the old evaluator
checks arithmetic, not an economic equivalence of flows and capital values.

For owner i in period t:

`receipts = sum of current residents' owner_net_receipts[i]`

`payoff = exposure[i] * (receipts + extraction_gain_if_X) + private_bias_if_X`

Discounted totals use `sum_t delta[i]^(t-1) * payoff[i,t]`, with the first
period undiscounted even when delta is zero. Undiscounted totals are separate.
There is no terminal capital value. Extraction is stipulated available even if
the jurisdiction is empty. This is a restrictive separate enterprise increment,
**not** a tax on resident income or a population-scaled revenue mechanism.
Amounts must be specified without overlap among receipts, extraction and bias.

For each resident separately:

`remaining funds + cumulative moving spending = initial liquid resources`

`period utility = current-location policy utility - cost if admitted`

Funds cannot become negative. Costs are charged again on return moves. There is
no income, saving, borrowing, replenishment, receipt from an owner or automatic
liquidity reset. Cost affects both the liquidity and utility scales using the
stipulated conversion; that conversion is not measured. Spending leaves the
modeled resident balance, without a modeled recipient or economy-wide financial
conservation claim. Cumulative utility assumes the same person's period utility
is intertemporally comparable. Different residents' utilities are never summed
or used to impose a common welfare ranking.

All non-integer-field numeric inputs must be integers or `Fraction`, not floats,
booleans or numeric strings. Input numerators/denominators are bounded by 128
bits; computed dynamic accounts by 8,192 bits. Oversized computation raises
`ValueError`, with no partial report. Output exact quantities use rational
strings. The normalized input digest identifies scenario content, not executable
identity, authentication, prospective registration or empirical provenance.

There is no serialized checkpoint/resume API. A new call can use prior final
locations and parsed remaining funds when those values satisfy the fresh-input
128-bit limit. Its cumulative accounts restart at zero and its discount origin
restarts at period one. To join two compatible calls, add individual accounts
and multiply the suffix's discounted owner totals by `delta^prefix_length`
before adding. Derived balances exceeding the input limit are not automatically
accepted as new inputs, even though the original run may report them.

## Retained constructed comparisons

```sh
python3 -m validation.bilateral_resident_dynamics.run_checks --output runs/resident-paths.json
python3 -m unittest tests.test_bilateral_resident_dynamics tests.test_bilateral_resident_dynamics_examples -v
```

The runner refuses existing outputs and empirical/historical paths. Nine
scenarios, including unfavorable and empty-period cases, are retained in
`validation/bilateral_resident_dynamics/examples.json`.

The base example starts one resident in each jurisdiction. Both have utility 4
under R and 0 under X in either destination, moving cost 1, initial funds 1,
permission to leave and enter, and priorities 0 then 1. Owner receipts are 4
from their initially local resident and 1 from the other resident; extraction
adds 3 per X period. With quotas (2,2) and path `XR, RX, XR, RX`:

- Resident 0 moves to jurisdiction 1 in period one, spending all their funds.
  In period two they strictly prefer to move back but cannot afford it.
- Resident 1 moves to jurisdiction 0 in period two. Each person moves just once
  and ends in the other's initial jurisdiction. Their separate cumulative
  utilities are 7 and 11; owner payoff totals are 9 and 14.
- Giving each resident four moving-cost units instead permits 4 and 3 moves.
  Both end in jurisdiction 0; individual utility totals are 12 and 13 and owner
  totals are 16 each. This is an assumed-resource comparison, not an estimated
  causal effect of transfers or a welfare recommendation.

With initial funds 2 and quotas (1,1), `XR, RX, RR` returns both residents to
their initial jurisdictions. Reordering to `RX, XR, RR` leaves both swapped.
The same policy multiset and same final restraint policy therefore need not
identify the endpoint population. The first resident's higher admission priority
breaks the symmetry; rejected residents keep their funds. No stationary
population or order-independent response can be inferred from these examples.

## Scientific boundary

This increment supplies a persistent population/budget mechanism under stated
rules, not an empirical fit or a new scientific assay. Residents are myopic,
even when the full future policy path is supplied to the simulator. They do not
save moving funds strategically, bargain or anticipate future congestion.
Owners do not optimize policies against the changing population. Quotas,
utilities, per-period receipts and eligibility are stipulated, not calibrated
from CPS, ACS or SHED. Endogenous tax bases, recurring resident income, age,
health, public services and population entry/exit remain unresolved.

Exact accounting tests and independent path checks are software/mathematical
verification, not new Lean theorems, causal evidence, equilibrium selection or
whole-society validation. The reset-game repeated-policy conclusions remain
conditional on their original assumptions; this simulator neither extends nor
refutes their equilibrium proofs.
