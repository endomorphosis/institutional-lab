# Complete mixed policy equilibria

The opt-in `institutional_lab.policy_mixed_equilibria` module completes the
two-action ruler equilibrium calculation for the existing
[bilateral policy-competition model](BILATERAL_POLICY_COMPETITION.md). It retains
all independent mixed and pure Nash equilibria, including degenerate continua,
without selecting one. Existing pure-only reports remain unchanged.

These are exact solutions to stipulated finite games, not estimated behavior,
empirical institutional comparisons, a new scientific assay or a new Lean proof.

## Timing and expected utility

Each ruler independently randomizes between restraint R and extraction X. Let
`p = Pr(owner 0 chooses X)` and `q = Pr(owner 1 chooses X)`. Realized policies are
publicly observed **before** residents make their single movement decision under
the unchanged liquidity, permission, eligibility and gross-admission constraints.
The four policy-profile probabilities are `(1-p)(1-q), (1-p)q, p(1-q), pq` in
RR, RX, XR, XX order. The movement rule is evaluated at each realized profile;
applying it to averaged policy utilities would define a different game.

Rulers maximize expected cardinal payoff, assuming the stipulated payoff scale
is utility over the lottery's outcomes. Risk attitudes are not estimated. Mixed
probabilities are model strategies, not observed frequencies, sampling errors or
uncertainty intervals. This calculation does not solve correlated equilibrium,
resident strategic applications, repeated interactions, equilibrium selection,
coordination, dynamic stability or ESS.

## Exact support representation

For owner 0, the gain from X instead of R is

`delta0(q) = (1-q)*(u0(XR)-u0(RR)) + q*(u0(XX)-u0(RX))`.

For owner 1, it is

`delta1(p) = (1-p)*(u1(RX)-u1(RR)) + p*(u1(XX)-u1(XR))`.

A ruler playing only R needs its delta to be nonpositive; one playing only X
needs it to be nonnegative. A ruler using both policies needs delta exactly zero.
Each owner has exactly three nonempty supports: R, X and RX. For each of their
nine support pairs, the solver intersects the owner's probability domain
`{0}`, `{1}` or `(0,1)` with the other owner's corresponding affine best-response
constraint. A nonempty result is a Cartesian product of rational intervals.
This enumerates every support pair; their union is the full Nash set. Distinct
supports are disjoint, including at endpoints.

Each `equilibrium_cells` record has:

- `supports`: policies assigned positive probability by each ruler.
- `extraction_probability_intervals`: two intervals, each with exact `lower`,
  `upper`, `lower_closed` and `upper_closed` fields.
- `dimension`: 0 for a point, 1 for a line interval, 2 for an area.
- `point_outcome`, only when dimension is 0: the exact strategy probabilities,
  four profile probabilities and expected owner payoffs.

Positive-dimensional cells are represented in full, without a chosen midpoint
or an implicit probability distribution over their equilibria. A point cell need
not be an isolated equilibrium: it can be a boundary point of a continuum.
Cell count is neither equilibrium count nor a relative likelihood. No empty pure
set is treated as absence of mixed equilibrium.

The support argument explains the implementation mathematically but is not a
machine-checked Lean theorem. Regression tests and independent enumeration
checks are software validation, not evidence that the stipulated institutions
or behavioral assumptions describe the world.

## APIs and limits

`evaluate_bilateral_mixed_competition(residents, *, admission_slots,
extraction_gains, exposures=(1,1), policy_biases=(0,0))` accepts the same inputs
as the pure bilateral API and returns:

- `continuation`: its unchanged report of all four realized policy outcomes.
  Its limitations describe the pure-only continuation, not the new Nash solver.
- `nash_set`: the complete pure and mixed policy equilibrium set.

`solve_two_policy_game(payoffs)` can also solve a stipulated payoff table with
exactly RR, RX, XR and XX keys. Each value must be a two-element list or tuple of
Python integers or `Fraction` values. Floats, booleans, numeric strings and extra
fields are rejected. Utilities can be signed. Inputs and intermediate checked
arithmetic have an 8,192-bit numerator/denominator limit; excessive rational
growth raises `ValueError` rather than returning partial results. This can
reject a bilateral instance whose continuation alone fits its budget. Normalized
exact numbers are serialized as rational strings. Input order has no effect;
input objects are not mutated. No dependencies or model defaults are changed.

The payoff digest covers the normalized table, not an externally authenticated
or preregistered game, implementation identity or the entire continuation.

## Constructed examples

Run from the checkout root:

```sh
python3 -m validation.policy_mixed_equilibria.run_checks --output runs/mixed-policy.json
python3 -m unittest tests.test_policy_mixed_equilibria tests.test_policy_mixed_examples -v
```

The runner refuses existing outputs and empirical/historical output paths. Its
retained `validation/policy_mixed_equilibria/examples.json` covers all six
unchanged bilateral examples and two separately labeled abstract game controls.

For the reciprocal-competition example, owner payoffs are (4,4) at RR, (5,3)
at RX, (3,5) at XR and (7,7) at XX. In addition to the two strict pure equilibria,
there is a mixed equilibrium with **p = q = 1/3**. The profile probabilities are
4/9, 2/9, 2/9 and 1/9, and each owner's expected payoff is 13/3. This completes
the Nash set but gives no reason to predict which equilibrium is selected.

Increasing incoming-resident PV to 4 gives only RR, including after mixed
strategies are considered. Closed admission or private extraction bias gives
only XX. Halving both financial exposures with no private bias preserves the
strategies while halving owner payoffs. At zero exposure and zero bias, **every
pair (p,q) in the unit square is Nash**: four corner cells, four open edges and
the open interior represent the continuum exactly, not nine equilibria.

The matching-pennies control has no pure equilibrium and a unique mixed point
(1/2,1/2). The boundary-continuum control has owner 1 indifferent everywhere
and owner 0's extraction gain equal to `2q-1`; its equilibrium set consists of
`p=0, q<=1/2`, `p=1, q>=1/2` and `q=1/2, 0<=p<=1`. These controls test algebraic
edge cases and are not claimed to arise from the six resident scenarios.

None of these conditional results estimates preferences, validates migration,
provides a causal regime ranking, establishes whole-society validity or alters
the preserved empirical, historical or formal evidence.
