# Repeated policy plans with credible reversion

The opt-in `institutional_lab.policy_repeated_game` module computes exact patience
ranges for a bounded class of repeated policy plans. It asks whether two fixed
rulers would follow a constant policy profile when any publicly observed deviation
causes permanent reversion to a specified **pure stage Nash** profile.

The [one-period bilateral model](BILATERAL_POLICY_COMPETITION.md),
[independent mixed solver](POLICY_MIXED_EQUILIBRIA.md) and
[correlated solver](POLICY_CORRELATED_EQUILIBRIA.md) are unchanged. This is a
separate repeated **reset game**, not a resident-stock or fiscal dynamics model.
No empirical data, discount estimate, new Lean theorem or causal institutional
ranking is supplied.

## Fixed episode and public monitoring assumptions

The same two owners choose R (restraint) or X (extraction) simultaneously in each
of infinitely many episodes. Both actions are perfectly observed publicly after
each choice. A plan starts in its target state. It remains there only if the
realized profile matches its prescribed target; any other profile permanently
switches to punishment. The punishment state is absorbing, including after
further deviations. Owners maximize geometrically discounted sums of bounded
cardinal episode utilities, with fixed and potentially different discounts
`0 <= delta_i < 1`. Discount one is outside this discounted model.

In the bilateral bridge, residents observe the realized policies and use the
original deterministic movement continuation within each episode. Their cohort,
origins, liquidity, costs, admission quotas and all other inputs reset exogenously
before the next episode. This **does not** model repeated movement by households
whose locations or wealth persist. Owners and their public history persist, but
resident and financial states do not evolve.

The original owner payoff includes future net PV. The bridge treats that entire
single-episode payoff as a stipulated cardinal utility score in the repeated
game. It does not add the same continuing asset's net PV as new cash each period,
claim a recurring fiscal ledger, or estimate an additional financial return.
Inter-episode patience is distinct from the discounting already inside net PV.
A literal dynamic asset/resident interpretation would require a different model.

No independent enforcement device is assumed to compel the rulers. Credibility
is checked through individual incentives, conditional on the prescribed public
strategy. This does not establish how such a plan is agreed upon, monitored,
selected or made renegotiation-proof. Resident application remains the original
non-strategic continuation. Subgame-perfect claims below concern the two-owner
reduced game, not a game of strategic resident agents.

## Exact incentive domains

For owner i, write c for its target stage payoff, d for the stage payoff from
switching only its own action against the other's target action, and p for its
punishment stage payoff. Obedience in the target state requires

`c / (1 - delta_i) >= d + delta_i * p / (1 - delta_i)`.

Because `delta_i < 1`, this is equivalent to

`(c - d) + delta_i * (d - p) >= 0`.

The implementation solves this linear inequality exactly on `[0,1)`. A positive
slope can yield a lower bound; a negative slope can yield an upper bound. A zero
slope yields either the entire domain or an empty domain. Equality is permitted,
including a singleton `{0}`, but a singleton `{1}` is empty in this model.

The punishment profile must be weakly stage Nash. In the absorbing punishment
state, a deviation cannot change future play, so this condition is necessary and
sufficient for punishment-state incentives. At every target history the displayed
inequality is necessary and sufficient against a one-shot deviation. The standard
one-shot deviation argument for a discounted finite-action game with bounded
payoffs then establishes subgame perfection of this specified two-state plan if
both owners satisfy their domains. This is a mathematical derivation, **not a Lean
proof** or evidence that the assumptions hold politically.

Every target is paired with every pure stage Nash punishment, including a target
identical to punishment. Infeasible plans remain visible. These are all pairs in
this family, **not all subgame-perfect equilibria**. A game without pure stage
Nash has no plan in this family; mixed punishments or other repeated equilibria
can still exist.

With heterogeneous patience, the permitted pair is the Cartesian product of the
two owners' intervals. If either interval is empty the pair is infeasible. For a
common discount, intersect the intervals. Individually nonempty intervals can be
disjoint, so heterogeneous feasibility need not imply common-discount feasibility.
No discount, probability over plans or equilibrium-selection rule is invented.

## API and reproducibility

`solve_repeated_policy_game(payoffs)` requires exactly RR, RX, XR and XX keys,
each with a two-element tuple or list of signed Python integers or `Fraction`
values. Floats, booleans, numeric strings and malformed schemas are rejected.
Inputs and checked intermediate numerator/denominator sizes have an 8,192-bit
budget; excessive growth raises `ValueError` rather than returning partial plans.
Inputs are not mutated and input ordering has no effect.

The report returns normalized payoffs and their digest,
`pure_nash_punishment_profiles`, and `plans`, ordered first by target in
RR/RX/XR/XX order, then by punishment in that order. Each plan contains:

- `owner_incentive_constraints`: each owner's unilateral deviation profile,
  target/deviation/punishment payoffs, linear slack intercept and slope, and
  `discount_interval` (or null when empty).
- `sustainable_for_some_discount_pair`: whether both individual domains exist.
- `common_discount_interval` and `sustainable_for_some_common_discount`.

Every interval has exact-string `lower` and `upper` plus explicit inclusion
flags. A feasible pair does not mean every patience pair is feasible. The digest
identifies normalized payoff content, not executable code, authentication or
preregistration. Weak indifference is retained; stability and robustness to noise
are not claimed.

`evaluate_bilateral_repeated_competition(residents, *, admission_slots,
extraction_gains, exposures=(1,1), policy_biases=(0,0))` returns the unchanged
`continuation`, the new `repeated_game`, and
`plan_resident_target_minus_punishment_stage_utilities`. The last list is aligned
with `plans` and gives each resident's own target-minus-punishment episode utility.
It is descriptive even for infeasible plans. It does not aggregate utility across
people, assume resident discounts or compare repeated utility against a different
population path. Limitations in the preserved `continuation` describe that
original one-period report, not the new reset-game analysis.

```sh
python3 -m validation.policy_repeated_game.run_checks --output runs/repeated-policy.json
python3 -m unittest tests.test_policy_repeated_game tests.test_policy_repeated_examples -v
```

The runner refuses existing outputs and empirical/historical destinations,
including resolved symlink aliases. Its retained `examples.json` contains the
six unchanged bilateral scenarios and four clearly separated abstract controls.

## Conditional results and a collusion boundary

In the **valuable incoming residents** bilateral scenario, one-period restraint
RR is the unique pure Nash profile: owners get `(4,4)`; joint extraction XX gives
`(7,7)`, but either owner can deviate from XX to restraint and receive 8. A plan
that plays XX until a deviation and then RR forever is sustainable for each owner
with `delta_i >= 1/4`. For a common discount, the exact domain is `[1/4,1)`.

Each resident receives 0 per episode under XX and 4 under RR. Thus, in this
constructed reset game, repeated owner interaction can sustain extraction despite
the one-period competitive incentive for restraint. It is a possible owner
collusion pattern conditional on monitoring, coordination and patience, not a
prediction, empirical frequency or social welfare ranking. In particular,
restraint reversion is credible but not renegotiation-proofness tested.

In **reciprocal coordination**, both RR and XX are stage Nash. RR gives owners 4,
a unilateral deviation gives 3, and XX gives 7. Consequently the specific plan
RR with reversion to XX requires `delta_i <= 1/4`: a sufficiently patient owner
would pay the immediate cost of deviation to induce the better continuation.
This does **not** mean patient rulers cannot sustain RR. The RR-with-RR plan
remains sustainable for every discount in `[0,1)`. More patience need not support
every choice of purported punishment.

The abstract prisoner's dilemma control has RR=(3,3), RX=(0,5), XR=(5,0), XX=(1,1).
RR with XX punishment requires each discount at least 1/2. The abstract tempting
punishment control yields an upper bound of 1/3. A third control requires one
owner's discount at least 2/3 and the other's at most 1/3, illustrating feasible
heterogeneous patience with no common discount. Matching pennies has no pure
punishment and an empty family, not an assertion of no repeated equilibrium.

Positive owner-specific payoff rescaling and translation preserve these domains.
Positive exposure scaling therefore preserves them when private bias is zero.
Zero exposure and zero bias yield all 16 plans with the entire discount domain.
These are conditional model outcomes, not empirical evidence or new formal proofs.
No dependency, integrated-engine default, source snapshot, historical evidence or
forecast-packet implementation is changed.
