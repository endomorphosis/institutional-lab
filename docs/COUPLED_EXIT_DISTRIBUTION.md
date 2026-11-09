# Exact finite-horizon probabilities for coupled relocation

The prior two seeded paths did not exhibit a second relocation. This separate
assessment enumerates the full conditional process, rather than choosing more
seeds or treating a small sample as comparative evidence.

`exact_distribution(residents, destination_capacity=..., gains_per_resident=...,
initial_profile='HH', epsilon=Fraction(1,10), ticks=10)` retains the same coupled
timing: recompute myopic utilities on current origin rosters/free slots, select one
owner uniformly, explore or best respond with uniform ties, then realize shared
relocation. No original resident or destination slot is reset.

## Exact finite state calculation

Canonical resident order is fixed strict priority order, independent of caller
iteration order. A state is `(remaining_mask, joint_policy)`. With no destination
releases, occupancy is initial resident count minus mask population count. A
resident's original owner/value is fixed, so the mask contains all necessary
roster information. Destination arrival order is not retained because it has
no effect on eligibility, capacity or future decisions under these assumptions.

For each state, branch over two owners and two actions with exact rational
probabilities. Realize simultaneous moves and merge identical next states.
Counterfactual tables are cached by remaining mask. No empirical probability
estimation or random sampling occurs. Maximum work is bounded by four residents,
twenty ticks and at most 64 mask-policy states. Epsilon has at most a 32-bit
denominator; existing input PV budgets remain and derived fractions are checked
against 12000 bits before serialization. No integer conversion limit is disabled.

Output includes exact terminal state and destination occupancy distributions,
each resident's moved probability, expected remaining count by owner, and expected
cumulative removed owner PV. Probability mass and expected stock conservation
are checked. Empty populations, zero capacity and zero ticks are valid. Invalid
inputs are rejected before enumeration; no external mask state can be supplied.

## What the seed-free result changes

Same two synthetic U/E residents, gain 40 per current resident, initial HH and
epsilon 1/10 as before. Neither fiscal rewards nor joint fixture assumptions are
empirically identified; only the CPS transition fit has verified source provenance.
SHED is not used. With two destination slots:

| Updates | P(owner 1 E moved) | P(both residents moved) |
|---:|---:|---:|
|10|.2236703791|.2230562242|
|20|.3973123198|.3973107431|

Thus the extra relocation absent from the two example paths is not particularly
rare under the stipulated process. With one slot, owner 1's move probability is
.049951171875 at 10 updates and approaches .05; simultaneous capacity competition
changes who can leave. These are exact conditional scenario probabilities, not
empirical uncertainty bounds, confidence intervals or causal capacity effects.

The independent fixture algebra gives owner 0/owner 1 move hazards .475/.025 while
both remain. With two slots, moved probabilities are `1-.525^h` and `1-.975^h`,
and both-moved probability `1-.525^h-.975^h+.5^h`. With one slot they are
`.95*(1-.5^h)` and `.05*(1-.5^h)`. These formulas are tests, not the implementation.

Owner PV is not resident welfare or destination benefit. Fixed labels are counted
once, not repeatedly charged as fiscal cash. Ticks lack calendar calibration.
There is no fixed-four-state stationary law: shrinking populations change the
process. No causal institution ranking or whole-society validity is claimed.

## Reproduction and verification

```
python -m empirical.v24.coupled_exit_distribution --output /tmp/distribution.json
python -m unittest discover -s tests -p test_coupled_exit_distribution.py
```

Retained report: `validation/coupled_exit_distribution/stress_assessment.json`.
Source/upstream hashes, no-overwrite and empirical input-tree protection remain.
Tests independently enumerate unmerged tiny branch paths, check analytical
hazards, horizons 0/1, probability/value/count conservation, monotone moved events,
seeded simulator outcome support, canonical ordering, empty states, strict bounds,
and controlled result-budget rejection under a deliberately reduced test cap.
The latter exercises the guard rather than claiming valid standard-sized fixtures
naturally exceed 12000 bits. Prior reports/defaults remain unchanged.
