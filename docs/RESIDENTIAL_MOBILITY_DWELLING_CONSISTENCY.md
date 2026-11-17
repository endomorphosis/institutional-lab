# Reusing known geography for stable dwelling identities

The observation layer already requires a dwelling identifier to retain the
same geography across people and waves. Missing fields nevertheless remain
missing in its original records. The opt-in `dwelling_consistency.evaluate`
diagnostic now measures how much uncertainty disappears when it reuses
**already supplied facts for exactly the same dwelling identifier**.

It neither invents an address nor treats similarly named houses, counties or
societies as identical. Stable dwelling identity is a caller-supplied modeling
assumption. This diagnostic does not independently verify that assumption or
whether real geography is stable during the interval.

## Procedure

1. Run the original annual observer, including all calendar, coverage, birthday,
   resurrection and stable-geography validation. Conflicting supplied facts are
   rejected, not resolved by choosing the first or latest record.
2. Within the two supplied rosters, collect nonmissing region/state/county facts
   for each exact nonmissing dwelling ID.
3. Build separate frozen snapshot copies, filling only missing geography fields
   from that ID's collected facts. Keep dwelling IDs, birthdays, person records,
   alive status, housing type and dates unchanged.
4. Revalidate the derived snapshots and compute the existing conservative
   [roster-membership bounds](RESIDENTIAL_MOBILITY_ROSTER_BOUNDS.md) both before
   and after propagation.
5. Check that each resulting pooled interval is contained in its original
   interval whenever a nonempty resolved cohort is possible. If the resolved
   cohort cannot be nonempty, shares are undefined rather than zero.

The output retains both aggregate reports and counts how many records and
region/state/county fields were filled in each wave. It does not emit person
or dwelling identifiers, modified rosters or an evaluator payload. Original
snapshots and earlier reports remain unchanged. Unmatched or missing dwelling
IDs and unknown birthdays remain unresolved.

A fact from the current wave may fill a prior-wave field because the same
stable dwelling ID asserts a shared location. **This is retrospective logical
consistency, not a prospective prediction or a no-lookahead estimator.** It
must not be described as independent new evidence.

## Synthetic example

```python
from datetime import date
from empirical.residential_mobility.observe import Residence, Resident, Snapshot, DOMESTIC
from empirical.residential_mobility.dwelling_consistency import evaluate

known = Residence(DOMESTIC, "dwelling-a", "county", "state")
partial = Residence(None, "dwelling-a")
birth = date(2000, 1, 1)
records = (Resident("known", birth, known), Resident("partial", birth, partial))
previous = Snapshot(date(2023, 6, 1), records)
current = Snapshot(date(2024, 6, 1), records)
result = evaluate(previous, current)
print(result["supplied_metadata_bounds"]["changed_residence_share_bounds"])
print(result["propagated_metadata_bounds"]["changed_residence_share_bounds"])
```

Initially only one adult is known domestic; the other is an optional cohort
member. The conservative changed-residence envelope is [0,1/2]. Because both
records share the same supplied stable dwelling ID, the missing location is
already constrained by the known record. After propagation, both adults are
known domestic and stayed in that dwelling: the interval becomes [0,0]. Three
geography fields are filled in one record per wave. This is a constructed
consistency illustration, not an empirical result or a learned migration rule.

## Verification and limits

```sh
python3 -m unittest empirical.tests.test_dwelling_consistency -v
```

Tests check conflict rejection, cross-wave reuse, exact-key-only propagation,
no birthday filling, idempotence, unchanged input snapshots, field-erasure
cases, aggregate-only output and resolution to an empty eligible universe.
These are executable checks, not a new Lean proof.

The conservative outer envelopes need not be sharp or jointly attainable;
propagating known geography does not solve every cross-person completion
constraint. Other unobserved people, uncertain birthdays and unsupported
geographic assumptions remain outside what this procedure resolves.
Household-only coverage stays household-only. No benchmark is automatically
exported, no observer gate is bypassed, and no sampling confidence interval,
ACS equivalence, causal institutional effect or simulator calibration is
established. No existing estimator, model default or empirical report changes.
