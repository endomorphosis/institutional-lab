# Mobility bounds with uncertain cohort membership

The [endpoint-completion diagnostic](RESIDENTIAL_MOBILITY_ENDPOINT_BOUNDS.md)
bounds shares conditional on current residents known to be domestic and at
least one year old. Unknown current region or age may hide additional eligible
people. `roster_bounds.bounds(previous, current)` now supplies a separate,
conservative **pooled roster-completion envelope**, rather than mistaking those
conditional shares for bounds covering the whole roster.

## Partition and denominator

Each current record belongs to exactly one group:

- Definitely excluded: dead; otherwise known currently abroad; otherwise known
  younger than one. A known infant is excluded even if its region is unknown.
- Known eligible: alive, known domestic, known age at least one.
- Optional eligible: remaining records with unknown region, age or both.

The report separates region-only, age-only and both-unknown records, with no
double counting. It retains the original endpoint report unchanged. Its new
exclusion partition can differ from that report's diagnostic precedence: the
old observer flags an infant with unknown region as unresolved region, whereas
this envelope knows the infant cannot enter the age-one-plus cohort.

Let N be the known eligible count and U the optional count. Eligible population
is bounded by N and N+U. Each optional resident may be outside the cohort or an
eligible member of any endpoint category in this deliberately relaxed model.
It does not infer a birthday, domestic address or migration category.

## Exact ratio envelope

If the known cohort's event count lies between L and H, report

- Lower share: `L/(N+U)`.
- Upper share: `(H+U)/(N+U)`.

For m included optional members and y event cases among them, the completed
share is `(x+y)/(N+m)`, where L ≤ x ≤ H, 0 ≤ y ≤ m ≤ U and H ≤ N. Its minimum
under this relaxation occurs at x=L, m=U, y=0; its maximum at x=H, m=U, y=U.
Thus adding optional members does not justify dividing the same numerator by
an arbitrarily chosen population or summing incompatible category maxima.

If N=0 and U>0, the cohort may be empty. Share bounds [0,1] are explicitly
**conditional on a nonempty completion**. If N+U=0, share bounds are null, not
zero. With U=0, the prior conditional bounds are preserved exactly. The same
formula is applied separately to every category and to changed residence.

These are coordinatewise outer bounds, not necessarily sharp for real records
or jointly attainable category vectors. Optional records' existing endpoint
and shared-identity restrictions are deliberately relaxed. No age-specific
roster-completion bounds are reported, because unknown ages can also change
bin membership.

## Synthetic illustration and use

The earlier example has one known stayer, one known mover and one eligible
resident with missing history: N=3 and changed count in [1,2], giving [1/3,2/3].
Add one living person with known adult age but unknown current region: U=1.
The new pooled envelope becomes **[1/4,3/4]**, with cohort size in [3,4].
This is constructed missing-information sensitivity, not a measured result.

```python
from empirical.residential_mobility.roster_bounds import bounds
report = bounds(previous_snapshot, current_snapshot)
print(report["cohort_size"])
print(report["changed_residence_share_bounds"])
```

Inputs are the same validated `Snapshot` objects used by the observer. The
report retains aggregates only, not person identifiers. Neither this function
nor the endpoint diagnostic emits an evaluator payload or relaxes the ACS
coverage, complete-endpoint or monthly-observation gates.

## Verification and boundaries

```sh
python3 -m unittest empirical.tests.test_roster_bounds -v
```

Tests enumerate all binary event/non-event/nonmember completions for known
and optional counts from zero through three and every known-count interval.
They also check explicit roster completions, overlapping unknown flags,
known-infant exclusion, empty denominators, preserved conditional reports,
invalid counts and existing history validation. These finite executable tests
are not a new Lean proof.

This bounds incomplete **modeled roster information**, not survey sampling
error or unobserved people absent from the supplied roster. Household-only
coverage stays household-only; repeated observations remain repeated people.
No sampling confidence interval, ACS comparison, empirical calibration,
individual exit hazard, causal institutional finding or simulator change is
claimed. All previous empirical reports and observation behavior remain intact.

An opt-in [stable-dwelling consistency diagnostic](RESIDENTIAL_MOBILITY_DWELLING_CONSISTENCY.md)
compares these envelopes before and after reusing geography already supplied
for identical dwelling IDs. It keeps original snapshots and these reports
unchanged and does not provide prospective evidence or automatic export.

[Lean count-envelope proofs](ROSTER_ENVELOPE_FORMAL_BRIDGE.md) now establish
the lower/upper cross-multiplied inequalities under the stated count constraints,
including the positive-denominator implication needed for ratio interpretation.
They do not formally verify the Python roster partition or empirical inputs.
