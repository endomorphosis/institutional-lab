# Count-pooled mobility bounds across observation waves

`wave_bounds.aggregate(snapshot_pairs, benchmark_use=...)` extends the
[roster-completion envelopes](RESIDENTIAL_MOBILITY_ROSTER_BOUNDS.md) to multiple
modeled annual endpoint observations. It pools **counts before dividing**, not
wave-level percentages or interval endpoints. This supports the existing
monthly observation workflow while retaining its export restrictions.

## What is pooled

For wave t, let Nt be its known eligible person-observations and Ut its optional
members. For a category or changed-residence event, the known cohort has count
bounds Lt and Ht. The pooled envelope is

- N = sum Nt, U = sum Ut, L = sum Lt, H = sum Ht.
- Lower share = L/(N+U).
- Upper share = (H+U)/(N+U).

The eligible pooled denominator ranges from N to N+U. Shares are conditional
on a nonempty completed cohort; if N+U=0 they are null. The report includes
per-wave reports, aggregate count bounds, optional/excluded person-observation
counts and chronologically sorted observation dates.

A person appearing in twelve waves contributes twelve person-observations,
not one unique resident. **No independence assumption** or sampling SE is made.
Unknown birthdays, locations and shared dwelling facts can couple completions
across waves. Summing independent per-wave outer bounds relaxes those couplings
and may therefore produce wider-than-attainable, nonsharp bounds. Category
bounds need not be jointly attainable as a single vector of shares.

## Why not average percentages?

In a synthetic first wave, one of one eligible residents changed residence.
In a second wave, zero of nine changed. Count pooling gives **1/10**, while
an equal-wave average gives **1/2**. These answer different questions; this
function deliberately reports the pooled person-observation proportion.
It does not claim that person-observation pooling reproduces ACS survey
weights, interview timing or the appropriate target for every research design.

With incomplete data, the same distinction applies: denominator uncertainty
must be pooled with numerator count bounds before ratio calculation. Averaging
interval endpoints is not this estimator.

## Input validation and unchanged export gates

```python
from empirical.residential_mobility.wave_bounds import aggregate
report = aggregate(snapshot_pairs, benchmark_use="unknown")
print(report["pooled_person_observations"])
print(report["changed_residence_share_bounds"])
print(report["original_export_blockers"])
```

Inputs are pairs of validated `Snapshot` objects. Each pair must be exactly
one calendar year apart, and current observation dates must be unique. The
original aggregation validator checks person/dwelling consistency across **all
waves**, not only inside pairs. This diagnostic additionally requires the
same declared coverage population in every wave; household-only and broader
coverage are not silently pooled.

An incomplete-year or household-only series may still receive a diagnostic,
but retains the original export blockers. `original_export_eligible` reports
only whether the original observer's syntactic gates passed. It is not evidence
of representativeness, benchmark independence or scientific validity. The
function emits no evaluator payload and does not turn interval completions
into observed category counts. The explicit `benchmark_use` declaration is
retained, not inferred from the series.

No birthdays, geography or missing prior records are imputed. The optional
stable-dwelling diagnostic is not silently applied. Original snapshots,
observation logic, prior empirical reports and simulator parameters remain
unchanged. Returned reports contain aggregate data, not person identifiers.

## Verification and interpretation limits

```sh
python3 -m unittest empirical.tests.test_wave_bounds -v
```

Tests cover count pooling versus equal-wave averaging, pooled numerator and
denominator uncertainty, repeated persons, relaxed two-wave completions,
empty/optional-only cohorts, global conflicts, duplicate dates, mixed coverage
and preservation of the original complete-month export status.

These are conservative missing-information envelopes for modeled rosters,
not confidence intervals, independent-run Monte Carlo uncertainty or survey
sampling bounds. No causal institutional claim, calibrated migration hazard,
ACS-equivalent estimator, new Lean result or whole-society validation follows.
