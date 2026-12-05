# Receiving-site admission ceilings

A formal right to leave does not tell a household which destinations will
admit it. The [frozen admission-only experiment](REGIME_ADMISSION_EXIT_RESULTS.md)
held physical capacity fixed but applied the **same** policy ceiling at every
site. The opt-in adapter below can put a policy constraint at one receiving
site and not the others. It creates a testable distinction between aggregate
receiving capacity and the destinations that an individual household can use.

> Engine API, not a new scientific result. Neither the existing scalar policy
> nor the integrated default changes.

## Configuration and contract

```python
from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.migration_destination_admission import DestinationAdmissionWorld

world = DestinationAdmissionWorld(
    seed=0,
    config=IntegratedConfig(group_capacity=16, exit_enabled=True),
    destination_admission_ceilings=(None, 10, 11),
)
```

Entries follow **physical destination indices** 0, 1 and 2, not regime
labels, destination rankings, or the origin of the household. Use one
integer from zero through the configured physical capacity, or None to use
the native rule only. The vector is copied at construction and is persistent.
The entirely unset vector preserves the native opening hash and report. An
explicit active vector binds the ordered site assignment (including None)
to the opening digest and logs configured and effective limits in the report.
A configured physical-limit entry and a missing additional ceiling can give
the same quote but remain distinct provenance. The scalar adapter's report
and digest format are not changed.

The engine first runs the existing native quote, including physical
capacity and private and public liquidity. Only a quote that passed
can be vetoed when occupied plus incoming exceeds the receiving site's
effective ceiling. Equality passes. A policy rejection retains the
existing policy-capacity reason and quote fields; the native migration
event already carries destination. A rejection neither consumes the
moving fee nor moves the household. There is no eviction if the site
already exceeds its policy ceiling, no conversion into a birth limit,
and no change to the queue order or origin-side barriers.

The inherited migration loop can try a lower-ranked destination after a
veto. This is not an admission guarantee: that other destination must
remain comparable, desirable, funded and feasible at decision time.
The policy can affect the later path if a different household or site
moves; unchanged quote inputs are required for any claim of local parity.

## Verification

**Engine controls.** With physical cap 16, both candidate sites occupied by
10 people, and one otherwise eligible arrival, the vectors (16, 10, 11)
and (16, 11, 10) have the same sum, but the eligible destination swaps.
A separate fixture controls the two destination scores and verifies that
a first-choice policy veto can be followed by a regular second-choice
commit, charging exactly one transport fee. Other controls check native
denial precedence, no-option parity and uniform-vector versus scalar
behavior in the tested trajectory. These are bounded software tests,
not outcome comparisons.

**Lean 4.** [Quote-level proofs](../lean/DestinationAdmission.lean) show
that a site's capacity predicate is unchanged when its own limit and its
load are fixed, and certify the equal-sum counterexample. This formalizes
the local non-transferability of slots, not the dynamics of occupation,
preferences, institutions, or the whole engine.

**Evidence boundary.** No empirical admission probabilities or end-of-window
residence patterns were fitted. There is no new panel or result about
neomonarchy. A later prospective comparison should separately balance
receiving-site vector placement and regime placement, retain availability
of alternatives and actual rerouting, and distinguish event counts from
people and surviving founder endpoints. A matched sum of ceilings is
a control, not a matched probability of exit.

```sh
python3 -m unittest discover -s tests -p test_destination_admission_ceiling.py -v
```

The [Newport administrative benchmark](NEWPORT_ADMISSION_NUMBERS.md) presents
published numbers and actual reported allocations side by side. It distinguishes
a nominal admission number from a hard modeled ceiling without treating
unfilled places elsewhere as observed rerouting.
