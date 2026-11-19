# Calendar endpoint provenance gate

This increment does not build a second endpoint classifier. The existing
`observe.py` already joins annual person/dwelling endpoints with current-resident
age eligibility; `world_observer.py` already records actual integrated-engine
rosters with caller-supplied dates and geography. The remaining distinction is
whether those dates and dwellings were native observations or an assumed
conversion of abstract ticks, sites or household identities.

`empirical.residential_mobility.provenance.audit_bundle` adds an explicit,
fail-closed envelope around the existing observation/export pipeline. Supply
pairs of immutable `Snapshot` records, an explicit `Provenance`, and the existing
`benchmark_use` declaration. References must identify the source, clock,
geography and population documentation. Clock basis must be `native_calendar`
and dwelling basis `stable_physical_dwelling` to proceed. `unknown`,
`assumed_tick_mapping` or `assumed_site_mapping` produce blockers, no observations
and no evaluator payload. There is deliberately no ticks-per-year argument.

This is **declaration-level readiness, not evidence authentication**. A caller
can lie about a basis or provide an uninformative reference. The code cannot
prove a physical dwelling is real, dates are valid observations, or an engine
represents the target population. References are retained, not fetched; content
hashes identify inputs, not scientific validity. A hypothetical calendar-native
model can pass this gate without becoming empirically calibrated. The current
integrated engine has no native calendar or dwelling geography, so its assumed
`WorldObserver` metadata must not be labeled native to bypass this gate. The
older low-level APIs remain available for explicitly synthetic scenarios; this
new opt-in API does not retroactively enforce a repository-wide security policy.

## Exact input lineage

Each pair carries two SHA-256 hashes over canonical JSON of the complete
snapshots, including dates, coverage, person IDs, birth dates, alive/housing
status, missing values and residence geography. Person rows are sorted by stable
ID, so roster ordering does not change a hash. Pair order remains as supplied.
No raw resident records are copied into output. Hashes are not anonymization:
low-entropy known inputs can be guessed, so real personal-data deployments need
separate privacy controls. Caller references can themselves contain sensitive
information and should use appropriate non-sensitive identifiers.

After this gate passes, the existing observer still refuses descriptive export
for household-only coverage, missing baseline/age/geography, missing age bins or
anything other than one cross-section in each calendar month. Contradictory
histories and non-anniversary dates still raise errors. A passing export retains
`benchmark_use`, including `used_for_tuning` or `unknown`; it never establishes a
holdout, independent samples, survey weighting or ACS design compatibility.
`scientific_validity_established` and `institutional_exit_identified` remain false.

## Tested falsifiable fixture

A synthetic June 2023/June 2024 pair contains an adult returning to dwelling A,
a deceased resident, a child turning exactly one and moving A to B, an infant,
and a current adult lacking a prior record. The observer counts two classified
person-observations: one same-house and one within-county. The deceased and
infant are excluded; the adult arrival is unresolved rather than a nonmover.
The return's intermediate dwelling B is not an additional annual endpoint move.
This preserves the distinction established in `ENDPOINT_EVENT_IDENTIFICATION.md`:
annual endpoints do not identify event counts, feasible exit or institutional
switches. Complete synthetic monthly age coverage exercises the allowed export
path; deleting one baseline blocks it. Changing a clock or dwelling basis blocks
both complete and incomplete data rather than manufacturing a conversion.

Run `python3 -m unittest empirical.tests.test_endpoint_provenance -v`.
These fixtures are software checks, not held-out historical targets or measured
behavior. No simulator defaults, existing adapters or frozen reports change.
