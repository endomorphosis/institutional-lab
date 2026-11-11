# Joint terminal locations, moving funds and admission events

`institutional_lab.bilateral_joint_distribution.analyze_bilateral_joint_distribution`
solves the existing [two-resident joint admission game](BILATERAL_JOINT_RESIDENTS.md)
and follows **that one selected equilibrium** forward. It reports the exact joint
law of terminal locations and liquid resources, rather than inferring independent
outcomes from each resident's marginal. The underlying solver, equilibrium
selectors, legacy defaults, source data and previous fixtures are unchanged.

The separate [individual utility-risk audit](BILATERAL_JOINT_UTILITY.md) now
retains cumulative discounted utility when histories share the same physical
endpoint. It leaves this terminal-state report unchanged.

This closes a diagnostic gap: shared policies and admission competition can
create dependence between residents. Mean population and mean spending alone
cannot describe concentration or liquidity risk. These are stipulated model
outcomes, not measured migration risk, empirical uncertainty, fairness scores,
causal comparisons or general institutional rankings.

## Input and probability contract

The public function accepts `residents` and the same keyword configuration as
`solve_bilateral_joint_residents`: horizon 0–4, two fixed inbound quotas, owner
gains/exposures/biases/discounts, resident discount and both profile-selection
orders. It solves internally; it does not accept a saved report as verified
evidence. All existing validation rules apply. Fresh numeric inputs must be exact
integers or fractions, not floats, numeric strings or booleans. Derived exact
arithmetic retains the 8,192-bit limit and raises rather than returning a partial
report. Input records and the global random state are not mutated.

Resident arrays, location strings and affordability strings follow the report's ASCII
`resident_order`, not priority or input-list order. Priorities only determine
admission. At public state s in elapsed period t, each outgoing edge has mass

`Pr(s at t) * Pr(owner profile | s) * Pr(application profile | s, owner profile)`.

Independent randomization applies within each stage's selected Nash equilibrium.
Resident applications are conditional on the observed owner profile. It is not
valid to multiply the residents' unconditional terminal marginals. Contributions
from different histories, policies and application profiles are added when they
reach the same successor state. Each transition reduces remaining time by one.

All solved states are retained with their unconditional mass at their own time,
including zero-probability off-path states. Positive-mass edges alone appear in
`periods`. State mass sums to one **within each elapsed period**, so pooling
`state_probabilities` across all periods sums to H+1, not one. Terminal records
retain joint locations **and** funds, since return moves can leave the same
locations with different balances. Zero-horizon input produces one terminal
state, no events and zero flow payoffs.

## Outputs and reconciliation

- `terminal_states`: positive-mass terminal state, probability, individual
  jurisdictions, remaining liquid resources, total moving expenditure and
  one-additional-move cost affordability.
- `terminal_location_probabilities`: probabilities of 00, 01, 10 and 11.
  `terminal_same_jurisdiction_probability` is Pr(00)+Pr(11).
- `terminal_jurisdiction_one_covariance`: Pr(11) minus the product of the two
  jurisdiction-one marginals. This is dependence of binary location indicators,
  not covariance of utilities or an estimated population statistic.
- `moving_expenditure_variances` and `moving_expenditure_covariance`: exact
  undiscounted cumulative-spending moments across selected-equilibrium paths.
- `terminal_affordability_probabilities`: a two-bit law in which bit i is one
  iff terminal funds i cover that resident's stipulated moving cost. Zero-cost
  moves are affordable with zero funds. Permission, admission quotas and desire
  to move are not tested. No move beyond the horizon is predicted, and this is
  not a measure of actual entrapment.
- `expected_accounts`, with period breakdowns: separate per-person application,
  admission, rejection and spending counts/amounts; undiscounted net utilities;
  discounted resident objectives; and discounted owner objectives. The owner
  payoff array follows jurisdiction order, whereas resident arrays follow ID.
  Event counts may exceed one through repeat applications or return moves; they
  are not probabilities of ever applying, being rejected, or moving.
- `reconciliation`: exact checks against backward induction for owner and
  resident objectives, undiscounted utility, spending, final funds and location
  marginals; plus individual funds conservation, application resolution and
  cost-times-admission-count identities. Any discrepancy raises an error.

Owner and resident discount exponents begin at zero. Moving costs enter resident
utility and liquid funds once per admitted move. Rejected applications remain
distinct events but consume no funds. No interpersonal utility sum or fairness
threshold is introduced. The input hash links the same normalized game inputs;
it is not authentication, code identity or evidence of empirical provenance.

## Constructed witnesses

The existing `mixed_owners_scarce` example has terminal locations 00 with
probability 5/56 and 11 with probability 51/56. Both jurisdiction-one marginals
are 51/56, yet the residents always finish together. The exact covariance is
255/3136. Multiplying marginals would incorrectly assign positive probability to
split locations. The second resident has zero moving cost, so spending dependence
is different from location dependence.

Two further deliberately selected synthetic examples show that no covariance
sign is universal. Full inputs are retained in the report and runner:

- `negative_location_dependence`: locations 00, 01, 10, 11 have probabilities
  1/3, 2/5, 4/15, 0, respectively; location covariance is −8/75.
- `correlated_moving_expenditure`: location covariance is 39/6400 but spending
  covariance is 53/1280. Its terminal states include (00, funds 3 and 3) with
  probability 19/20 and (00, funds 3 and 1) with probability 1/40. Collapsing by
  location alone would lose the effect of a return move on liquidity.

A third additional fixture, `reachable_resident_mixing`, selects owner policy XR
at the root and has no pure resident equilibrium there. Each resident applies
with probability 1/2, giving four first-period application edges of mass 1/4.
The terminal law is 00 with probability 1/2 and 10 with probability 1/2. Resident
objectives are (9/2, 10), owner objectives (1/4, 0), and expected moving
expenditures (1, 1). Thus the checks exercise mixing on the actual path, not only
an unreachable off-path subgame.

These fixtures were found by deterministic scenario exploration, not sampled
from an observed population or used as independent empirical evidence.

## Reproduce and interpret

```sh
python3 -m validation.bilateral_joint_distribution.run_checks --output runs/joint-distribution.json
python3 -m unittest tests.test_bilateral_joint_distribution -v
```

The runner refuses overwrites and empirical/historical output paths. Its 19
scenarios cover the prior 16 equilibrium examples plus the two dependence
witnesses and the reachable-mixing case. Tests independently enumerate unmerged paths and reconstruct
allocation, spending and payoff accounting, including 48 additional seeded
bounded fixtures. They also check identity order, rejected events, zero horizons,
zero-cost affordability, input immutability, limits and CLI guards.

The forward law is conditional on exactly two residents, fixed quotas and
priority, stipulated payoffs and the existing stage-equilibrium selectors.
Changing those assumptions can change the entire distribution. No full dynamic
equilibrium correspondence, private-information model, pathwise utility
distribution, calibrated parameters, causal policy ranking, new Lean theorem or
whole-society validation is claimed.
