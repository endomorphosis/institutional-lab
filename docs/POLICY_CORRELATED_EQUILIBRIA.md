# Correlated policy recommendations

The opt-in `institutional_lab.policy_correlated_equilibria` module computes the
complete correlated-equilibrium set of a stipulated two-ruler/two-policy game.
It is separate from the [independent mixed solver](POLICY_MIXED_EQUILIBRIA.md).
The [bilateral resident movement model](BILATERAL_POLICY_COMPETITION.md) is
unchanged. No mediator is added to the integrated engine.

This asks what joint policy lotteries are compatible with each ruler following
its own private recommendation. It does not establish that a coordinating device
exists, is trustworthy, is affordable or will choose a particular lottery.
Results are exact conditional model outcomes, not measured political behavior,
empirical validation, a causal institutional ranking or a new Lean theorem.

## Information and timing

An exogenous trusted device draws a policy profile RR, RX, XR or XX from a known
distribution. It privately sends each ruler **only that ruler's own recommended
action**. Each ruler can choose whether to obey after receiving that message,
without seeing the other recommendation. Residents observe the **realized**
policies before their unchanged one-round movement decision.

Owner payoffs are stipulated cardinal utilities over outcomes. Resident utilities
are also interpreted on each resident's own cardinal scale when reporting their
expected values. Neither risk preferences nor the device's information structure
are estimated. Resident utilities are not summed or compared between people.

Revealing the whole profile publicly before rulers choose actions is a different
protocol: a recommended non-Nash pure profile would then permit a profitable
unilateral deviation. Private recommendations can correlate rulers' actions;
independent mixed Nash restricts profile probabilities to product distributions.
Convex combinations of correlated equilibria remain correlated equilibria, but
need not be independent mixed Nash equilibria.

The implementation imposes recommendation-contingent correlated-equilibrium (CE)
constraints. Coarse correlated equilibrium normally changes deviation timing to
before recommendations, but **with exactly two actions per ruler its inequalities
coincide with these CE inequalities**. No strict CE-versus-coarse-CE distinction
is claimed for this model.

## Exact polytope and completeness

Let `w[p]` be the probability of profile p. The four probabilities are nonnegative
and sum to one. For each owner i and recommendation a, let `p_flip_i` replace
that owner's action with its only alternative. The obedience condition is

`sum over p with p[i]=a: w[p] * (u_i(p) - u_i(p_flip_i)) >= 0`.

These are four separate inequalities. They are unconditional probability-weighted
slacks, not gains conditional on receiving the recommendation. A recommendation
with probability zero has slack zero and creates no conditional requirement.
There is no division by a zero recommendation probability.

Alongside the four nonnegativity constraints, this gives eight halfspaces in the
three-dimensional normalized probability simplex. Every vertex has three active
inequalities independent of normalization, even when the whole feasible set has
lower dimension. The solver tries all 56 triples, solves the four equations with
exact Gaussian elimination, rejects singular systems and infeasible solutions,
and deduplicates and lexicographically sorts the remaining rational points.

The feasible polytope is bounded. **Its full set is the convex hull of the listed
vertices**, not just those vertices. Two or more vertices imply a continuum; four
vertices of the zero-payoff simplex do not mean only four equilibria. The
completeness argument is mathematical documentation, not a Lean proof. Independent
software oracles and regression tests validate the implementation, not its
real-world assumptions.

## APIs and outputs

`solve_correlated_policy_game(payoffs)` accepts exactly RR, RX, XR and XX keys.
Each value is a two-element list or tuple of Python integers or `Fraction`
objects. It rejects floats, booleans, numeric strings and malformed schemas.
Signed payoffs are permitted. Input and checked intermediate numerator and
denominator sizes have an 8,192-bit limit; excessive arithmetic growth raises
`ValueError` rather than producing a partial equilibrium set. A game accepted by
the independent mixed solver can still exceed this solver's arithmetic budget.

The report contains:

- The normalized payoff table, its content digest and all eight inequalities.
- `vertices`, each with exact `profile_probabilities`, `expected_owner_payoffs`,
  four `obedience_slacks`, `binding_constraints` and an
  `is_independent_distribution` flag. Independence uses the exact determinant
  identity `w[RR]*w[XX] == w[RX]*w[XR]`.
- `owner_payoff_ranges`, each with an attained minimum and maximum and every
  vertex index attaining each endpoint. Indices refer to the returned sorted
  vertex list. These are coordinatewise feasible ranges, not simultaneous
  guarantees: two owners' maxima need not be attained by the same distribution.
- `has_continuum` and explicit assumptions and limitations.

All convex mixtures of endpoint-attaining vertices also attain that endpoint.
The lists of attaining vertex indices do not purport to enumerate every
attaining distribution. No distribution over equilibria is selected. Rational
values are serialized as strings. Input order has no effect and inputs are not
mutated. The payoff digest is a content identity, not authentication,
preregistration or a hash of executable code.

`evaluate_bilateral_correlated_competition(residents, *, admission_slots,
extraction_gains, exposures=(1,1), policy_biases=(0,0))` preserves the original
bilateral `continuation` and adds `correlated_set`. It also returns
`vertex_resident_expected_net_utilities`, aligned with the vertex list, and
`resident_expected_net_utility_ranges` for each fixed resident ID. The ranges
come from linear expectations under the existing realized-policy continuation;
resident strategic application, alternative movement timing and social welfare
aggregation are not introduced. Limitations within `continuation` refer to that
unchanged pure-only report, not to the new correlated solver.

## Reproducible constructed examples

```sh
python3 -m validation.policy_correlated_equilibria.run_checks --output runs/correlated-policy.json
python3 -m unittest tests.test_policy_correlated_equilibria tests.test_policy_correlated_examples -v
```

The runner refuses existing output files and empirical/historical destinations.
The retained `validation/policy_correlated_equilibria/examples.json` contains all
six unchanged bilateral scenarios and two separately labeled abstract games.

For the reciprocal bilateral example, the CE set has five vertices: RR, XX, the
independent mixed equilibrium with profile weights `(4/9,2/9,2/9,1/9)`, and two
genuinely correlated vertices. One has weights `(4/7,0,2/7,1/7)` and owner payoffs
`(29/7,33/7)`; the other swaps the asymmetric profiles and payoffs. Every convex
combination is retained implicitly. Each owner's feasible payoff range is [4,7],
while each resident's own expected net utility ranges from 0 to 4. XX maximizes
both owners' payoffs and minimizes both residents' utilities in this example.
That disagreement is a conditional incentive result, not a social ranking.

The valuable-incoming-resident scenario has only RR; closed admission and private
extraction bias each have only XX. Halving positive financial exposure without
private bias preserves the correlated set and halves owner payoffs. Zero
exposure and zero bias make every joint distribution feasible: the entire
probability simplex, which includes nonproduct recommendations.

The abstract matching-pennies control has exactly one CE distribution, uniform
on all four profiles. The abstract chicken control uses RR=(6,6), RX=(2,7),
XR=(7,2), XX=(0,0). Its private-recommendation vertex `(1/2,1/4,1/4,0)` gives each
owner 21/4, versus 14/3 at its independent mixed equilibrium. That is not a claim
that the same device strictly improves on every pure equilibrium or that these
payoffs arise from the bilateral resident examples.

No example solves mediator selection, coalitional deviations, repeated games,
dynamic stability or evolutionary stability. No empirical source, forecast
packet implementation, historical evidence, dependency or default is changed.

The separate [noisy hint exercise](POLICY_HINT_OBEDIENCE.md) relaxes the
assumption that rulers see only their own recommendation. It holds the
movement continuation fixed and isolates the information effect.
