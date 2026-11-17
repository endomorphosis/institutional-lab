# Conservative bounds for incomplete modeled residence endpoints

The [calendar observation layer](../empirical/residential_mobility/OBSERVATION.md)
refuses to label missing history as a nonmove, and blocks ACS export when any
endpoint is unresolved. The new opt-in `endpoint_bounds.bounds(previous,
current)` diagnostic quantifies some remaining information **without changing
that observer, its export gate, or simulation behavior**.

## Conditional denominator

Include every current living resident whose current region is known domestic
and whose known birth date establishes age one or older, including those with
missing prior endpoints. Report each age bin and the pooled cohort. Unknown
current regions and unknown ages are counted separately as unassigned potential
cohort members; they may conceal additional eligible residents. **The reported
shares do not bound the entire roster when those members exist.** Dead people,
known current residents abroad and known infants stay excluded as before.

For each included person, form an outer set of categories consistent with the
supplied endpoint facts. A missing prior record or unknown prior region permits
all five categories. A known foreign/Puerto Rico/island-area prior endpoint
identifies `from_abroad`. Domestic geography can restrict the possibilities:
known different states identify `different_state` even without dwelling IDs;
a known shared dwelling identifies `same_house`; known distinct dwellings
exclude it. County IDs are interpreted within state, not globally.

For category c, count people whose only possible category is c for the lower
bound, and those whose possible set contains c for the upper bound. Divide by
the fixed conditional cohort size. For changed residence, lower-bound people
whose sets exclude `same_house`; upper-bound those with any nonsame-house
possibility. Empty cohorts have null share bounds, not a fabricated zero rate.
Counts are integers; share endpoints are exact rational strings.

These are conservative **coordinatewise outer bounds**, not necessarily sharp
bounds or a jointly attainable vector of category shares. Shared dwelling and
person constraints may prevent independently chosen completions. The diagnostic
does not propagate missing metadata from other persons or waves. It preserves
all existing history checks, including stable dwelling geography, birth-date
consistency, no resurrection and exact calendar spacing.

## Reproducible synthetic example

```python
from datetime import date
from empirical.residential_mobility.observe import Residence, Resident, Snapshot, DOMESTIC
from empirical.residential_mobility.endpoint_bounds import bounds

a = Residence(DOMESTIC, "dwelling-a", "county", "state")
b = Residence(DOMESTIC, "dwelling-b", "county", "state")
birth = date(2000, 1, 1)
previous = Snapshot(date(2023, 6, 1), (
    Resident("fixed", birth, a), Resident("move", birth, a)))
current = Snapshot(date(2024, 6, 1), (
    Resident("fixed", birth, a), Resident("move", birth, b),
    Resident("missing-history", birth, b)))
print(bounds(previous, current)["pooled"])
```

The denominator is three, not two. One person definitely stayed, one definitely
changed residence, and one lacks history. The changed-residence share is bounded
by **1/3 and 2/3**. The original observer still reports two resolved observations
and one missing prior residence. This constructed example is not measured data.

The returned `original_observation` preserves those existing diagnostics; it
contains aggregates, not person IDs. A category that this separate diagnostic
can logically constrain does not silently become an accepted ACS observation.
There is no evaluator payload or benchmark-export shortcut.

## Verification and interpretation

```sh
python3 -m unittest empirical.tests.test_endpoint_bounds -v
```

Tests cover all 1,280 field-erasure combinations over the supplied complete
endpoint fixtures, missing histories, fully observed collapse, empty cohorts,
unknown ages/regions, geography restrictions and existing rejection checks.
They establish finite executable checks, not formal verification of all
possible metadata completions.

This diagnostic can be applied to snapshots captured by `WorldObserver`, but
its household-only coverage remains household-only. These bounds concern
missing endpoint information in a modeled roster, not sampling confidence
intervals, ACS uncertainty, calibrated migration hazards, causal institutional
effects or empirical validation. Monthly repeated observations remain repeated
persons, not independent samples. No earlier empirical report, estimator,
simulation parameter or Lean theorem changes.

A separate [roster-membership envelope](RESIDENTIAL_MOBILITY_ROSTER_BOUNDS.md)
now extends pooled sensitivity to residents whose unknown region or age may
change cohort membership. It preserves this diagnostic's conditional results
and does not convert them into benchmark-eligible observations.

## Joint category-count diagnostics

[Joint endpoint bounds](RESIDENTIAL_MOBILITY_JOINT_BOUNDS.md) check a complete
integer histogram against all category-subset constraints in the independent
candidate-set relaxation. This can reject combinations that pass every marginal
interval, without claiming globally consistent residence-history completion.
