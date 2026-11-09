# Shared-capacity policy games under asynchronous noisy best response

This opt-in integration preserves the asymmetric two-owner game rather than
mapping it into a symmetric Moran model. The four states are HH, HD, DH, DD.
At each update, choose one owner uniformly. With probability epsilon, that owner
explores uniformly between H and D; otherwise it chooses an exact best response
to the other owner's current action, breaking payoff ties uniformly. The other
owner's action stays fixed.

`revision_model(residents, capacity=..., extraction_gains=..., epsilon=Fraction(1,10))`
recomputes the validated exact shared-capacity game internally, so no caller's
mutable precomputed best-response report is trusted. Best responses compare
actual unilateral policy payoffs including joint allocation spillovers. Cardinal
payoff magnitudes otherwise drop out of this rule: multiplying all owner values
and gains by the same positive factor leaves the transition law unchanged.
Exploration changes policy choices, not the resident demand/eligibility rule.

For 0<epsilon<=1, each single-owner policy flip is possible and each state has a
self loop. The finite chain is irreducible and aperiodic. The API solves the
stationary equations by exact bounded rational Gaussian elimination and verifies
normalization, positivity and pi P = pi. Noise 1 and all-payoff-tie cases have
uniform stationary law. Epsilon is exact, with a denominator limited to 32 bits;
linear-algebra fractions are capped at 512 bits. No float rationalization occurs.

## Conditional capacity contrast

The source-linked runner reuses the prior two synthetic residents and gain 40:
owner 0 has the higher-priority U-valued resident, owner 1 the E-valued resident.
Only the labor transition fit is empirically sourced; ownership, affordability,
demand, priority, net rewards, gain and exploration are scenario assumptions.
SHED is not used. With illustrative epsilon 1/10:

| Shared slots | HH | HD | DH | DD |
|---:|---:|---:|---:|---:|
|1|.026125|.023875|.068875|.881125|
|2|.047500|.002500|.902500|.047500|

All-D stationary probability is 88.1125% with one slot versus 4.75% with two;
DH has 90.25% with two slots. Neither profile is permanently absorbing because
exploration continues.

This extends the earlier DD versus DH pure-Nash contrast to ongoing noisy policy
revision. It is not a causal claim about real destination capacity or observed
institutional behavior. Owner PV is not resident welfare. The same resident
fixture is reevaluated counterfactually at each update: residents are **not**
actually removed cumulatively, and a 12-period loss is not repeatedly charged to
a fiscal ledger. There is no second discount. Updates are not calendar months.

## Seeded simulation and its limits

`simulate_revision(model, initial_profile='HH', updates=10000, seed=17)` uses a
local `random.Random` instance and exact integer row weights. `randrange` samples
an integer denominator, avoiding tiny-probability underflow. Output occupancy
counts include the initial state plus every update, so their denominator is
updates+1. The terminal profile and model hash are retained.

Updates are bounded to 0..100000, seed to an unsigned 64-bit integer. The sampler
validates profile order/schema, four nonnegative exact rational rows summing to 1,
and absence of double-owner flips. Rational strings must be bounded plain digits
or digits/digits before Fraction construction, rejecting scientific exponents.
Row sampling denominators are at most 64 bits. Supplied metadata/stationary-law
claims are **not** independently authenticated by this sampler; reconstruct the
model with `revision_model` for guaranteed payoff-derived provenance.

The runner supplies two reproducible 10000-update paths per capacity, starting HH
and DD with different declared seeds. These are finite correlated sample paths,
not empirical estimates, IID confidence intervals or guaranteed convergence
certificates. The stationary law remains the exact conditional reference.

```
python -m empirical.v24.shared_exit_revision --output /tmp/revision.json
python -m unittest discover -s tests -p test_shared_exit_revision.py
```

Retained report: `validation/shared_exit_revision/stress_assessment.json`.
Source verification, prior-game hashes, exact model reconstruction and no-overwrite
/input-tree guards are retained. Tests independently derive transitions from
payoffs, verify stationary identities, noise/tie invariance, positive payoff
scaling, seed reproducibility, global RNG preservation, bounds/malicious tokens,
report reproduction and historical artifact preservation. No old default,
empirical source, report or Lean theorem is changed.
