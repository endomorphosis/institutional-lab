# Calendar residence observation adapter

`observe.py` converts **modeled person rosters and explicit residence endpoints**
into the five B07001 categories. It is an observation layer, not a migration
choice model, household-formation model, calibration, or integrated-engine
geographic extension. It never reads ACS counts to generate simulated counts.
The existing descriptive evaluator reads verified ACS evidence only after an
eligible observation has been produced.

## Inputs and units

- `Residence(region, dwelling, county, state)` separates stable dwelling identity
  from household identity. A household can change membership without moving;
  a household can move without changing its membership. Dwelling IDs must be
  globally unique across supplied snapshots and retain their geographic meaning.
  County IDs are scoped within state. These are caller-supplied geographic
  identities, not verified FIPS codes or an inferred crosswalk.
- `Resident(person, birth_date, residence, alive=True, housing='household')`
  describes a person, not a weighted household. Group quarters use
  `housing='group_quarters'`. Birth dates are calendar dates, never tick ages.
- `Snapshot(observed_on, residents, coverage='households_only')` contains an
  immutable tuple of records, with unique person IDs. Declare
  `household_and_group_quarters` only when that population is actually covered.
  The declaration does not independently establish coverage or representative
  sampling. Domestic residents mean the 50 states and DC.
- `observe_year_apart(previous, current)` joins stable person IDs one calendar
  year apart. Only currently living domestic residents aged at least one are
  counted. Deaths and current abroad residents are excluded; persons absent at
  the current endpoint are not counted. Immigrants need a prior endpoint record,
  which can be abroad. Missing histories are not inferred from arrivals.

Completed age is calculated at the current observation. A February 29 birth
advances its completed-year age on March 1 in nonleap years. A February 29
observation uses February 28 of the previous year as its lookback endpoint.
This explicit anniversary convention is not an exact reproduction of ACS date
editing or interview procedures.

## Endpoint rules

The same dwelling at both endpoints means `same_house`, even if the person moved
away and returned in between. Different domestic dwellings are classified by
county and state. County name/ID equality across different states is not a
same-county match. Prior `foreign_country`, `puerto_rico`, or `us_island_area`
residence maps to `from_abroad`; the current endpoint must be domestic.

`None` marks unknown geography or age. Missing history, unknown current universe,
and insufficient endpoint geography are reported as unresolved. They are never
filled with ACS frequencies or silently treated as nonmovers. Some incomplete
geography still identifies a category: a stable same dwelling identifies
`same_house`, and known different states identify `different_state` without
county IDs. Contradictory dwelling geography or birth dates, duplicate people,
resurrection, and invalid dates are rejected. These consistency checks apply
across all supplied monthly waves, not just inside each annual pair. Overlapping
snapshots on the same date must have identical rosters and coverage. Person and
dwelling identifiers are global across the whole aggregation; separate simulated
replicates need separate namespaces and are not implicitly pooled.

Strict treatment of missing modeled history is an intentional completeness
requirement. ACS itself allocates some missing responses. This adapter does not
replicate ACS imputation, survey weighting, sampling, or uncertainty estimation.

## Descriptive export

`aggregate_observations(snapshot_pairs, benchmark_use='unknown')` always returns
counts and diagnostics. It supplies `evaluator_payload` only when all of these
conditions hold:

1. Exactly one observation date in each month of a single calendar year.
2. Every snapshot declares household **and** group-quarters coverage.
3. No unresolved current resident's age, universe, or endpoint.
4. Positive counts in each of the 15 ACS age bins.

Otherwise `evaluator_payload` is `None`, and `export_blockers` explains why.
Household-only counts and a single annual snapshot remain useful modeled
observations, but are not silently relabeled as compatible with the evaluator's
broader contract. A complete export can be passed to `evaluate(payload)`.

The monthly convention provides distributed observation timing, **not** ACS
representativeness or exact survey-design equivalence. A resident can recur in
multiple monthly cross-sections. Export counts are therefore person-observations,
not distinct people, and the evaluator's `simulated_population` is their sum.
No independence or precision is inferred from that sample size. Output diagnostics
contain aggregate counts, not person IDs, birth dates, or dwelling identifiers.
The inputs still require the caller to implement and audit a truthful roster.

The included tests generate synthetic endpoint histories without copying ACS
counts. Their successful evaluator round trip establishes software compatibility,
not calibrated migration, prediction, causal effects, or an ESS result.

## Integrated-engine boundary

`IntegratedSocietyWorld` currently uses abstract ages/ticks, three sites, and
custodial household groupings. It does not supply birth dates, calendar survey
waves, physical dwelling/county/state geography, national group-quarters coverage,
or complete abroad histories. This adapter deliberately does not turn those
sites into US states, treat guardian IDs as houses, or equate ticks with years.
A future empirical engine needs explicit state and an independently justified
observation design before it can emit compatible input. No current simulation
parameter, policy, or migration frequency is tuned by this adapter.

Run the offline observation and comparison tests:

```sh
python3 -m unittest empirical.tests.test_residential_mobility_observation \
  empirical.tests.test_residential_mobility_evaluation -v
```

## Opt-in integrated-world recorder (November 8 increment)

`world_observer.WorldObserver(world, namespace='replicate-1')` now reads actual
living persons from an `IntegratedSocietyWorld` between completed ticks. Call
`capture(calendar_date, birth_dates={pid: date_or_None}, placements={pid:
Placement(current_society, Residence(...))})` with metadata for exactly the
current living roster. It returns an immutable `Snapshot` and retains
`(tick, snapshot)` pairs. These snapshots can be used by `observe_year_apart`.

The caller must explicitly maintain birth dates and physical dwelling locations,
including after births, deaths and moves. A missing birth date or geography can
be `None`, preserving unresolved diagnostics. A placement whose society no
longer matches the person is rejected, as are incomplete or extra roster entries,
changed birth dates, contradictory stable dwelling geography, captures during a
step, and non-increasing ticks/dates. Rejected captures do not change history.
Replicate namespaces keep person IDs distinct. Dwelling identifiers still must
be globally unique across independently pooled scenarios.

This is instrumentation, not a new demographic or migration model. Dates are
caller-declared scenario assumptions; no tick-to-year ratio, birthdays, counties,
or physical housing units are invented. It does not read the model's abstract
age as completed years. It records household-only coverage, so integrated-engine
observations **cannot pass the national ACS coverage gate**. The recorder cannot
verify truthful input geography, national representativeness, real-time duration,
or whether the model's biological events are realistic at the chosen calendar
spacing. It does not mutate the world, calibrate policy response, or establish
high-fidelity human-society validity. Deaths are excluded from current snapshots;
this recorder is not a complete vital-events register.

The engine exposes a private completion flag for this recorder. It is cleared
before attempting a step and set only after successful final audit. Exceptions
in opening, settlement or audit leave capture disabled, even when the tick
number has not advanced. This does not roll back a failed simulation step or
repair its state; resume from a known valid world instead.

## Incomplete-endpoint sensitivity

An opt-in [endpoint-bounds diagnostic](../../docs/RESIDENTIAL_MOBILITY_ENDPOINT_BOUNDS.md)
retains known-domestic, known-age eligible residents with missing prior history
in a conditional denominator and reports conservative category-share bounds.
It does not impute observations or relax this layer's benchmark-export gates.
Unknown current region/age and household-only coverage remain explicit limits.

The [multi-wave bounds aggregator](../../docs/RESIDENTIAL_MOBILITY_WAVE_BOUNDS.md)
pools count bounds and uncertain eligible denominators across waves, rather
than averaging percentages. It retains global history validation and existing
export blockers; repeated person-observations are not independent samples.

## Provenance envelope (November 19 increment)

`provenance.audit_bundle` reuses this observer while requiring explicit source,
clock, geography and population references. It refuses assumed tick/year and
site/dwelling conversions and hashes the exact supplied snapshots. This is only
caller-declared readiness, not source authentication or empirical validation;
all existing coverage and completeness blockers remain in force. See
[`ENDPOINT_PROVENANCE.md`](../../docs/ENDPOINT_PROVENANCE.md).

## Prospective monthly alternative

The separate [`sipp_mobility` fixture](../sipp_mobility/README.md) defines a
January-adult monthly residence-ID/flag target motivated by official SIPP
measurement documentation. It does not change this ACS endpoint contract,
ingest SIPP respondents, identify all move events, or convert simulator ticks
into months. Missing followup and ID/flag disagreements remain explicit.
