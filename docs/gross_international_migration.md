# Explicit gross international migration scenarios

`GrossInternationalMigration` is opt-in scenario forcing, **not an observed gross
migration calibration**. Net Census totals cannot identify separate arrivals,
departures or opposing age/sex profiles. ACS cross-sections do not supply them
here. No rates, motives or political mechanisms are invented.

```python
from institutional_lab.empirical_demography import GrossInternationalMigration, project_months
incoming = {s: [0.] * 101 for s in ('male', 'female')}
outgoing = {s: [0.] * 101 for s in ('male', 'female')}
incoming['female'][30] = 120.  # assumed persons per year, not a probability
outgoing['male'][20] = 120.
scenario = GrossInternationalMigration(
    annual_incoming=incoming, annual_outgoing=outgoing,
    allocation_basis='Synthetic opposing age/sex profiles, not fitted data',
    provenance={'source': 'illustrative assumption', 'reference_period': 'scenario year'})
# profile must have enough actual male age-20 residents at every departure boundary.
result = project_months(profile, months=12, gross_migration=scenario)
```

Both arrays require male/female source-denominator categories and 101 bins:
ages 0 through 99 and terminal 100+. Cells are finite nonnegative annual persons,
not normalized weights or per-person hazards. Zero arrays are valid. Input
containers are detached from the caller, and nested mutations after validation
are detected at projection/export. Provenance and allocation basis are explicit
assertions, not independently verified evidence. Optional observation dates have
the same validation as net forcing; scenario application does not establish
matched-period validity.

This increment exposes a Python API only, with no new CLI surface.

Net and gross arguments are mutually exclusive. Omitting both leaves existing
closed-population behavior and report schema unchanged; existing `migration=`
continues unchanged. `gross_migration=` adds separate incoming/outgoing/net
cumulative totals and age-sex ledgers, including detached monthly snapshots.
Requested totals and applied-minus-requested diagnostics are in `gross_migration`.
The accounting identity is `final = initial + births - deaths + incoming - outgoing`.
Equal gross totals can change composition at zero net and can subsequently change
births/deaths because the arriving and departing people differ in age/source sex.

With k substeps per year, each boundary receives annual persons / (2*k): one
half before and one half after each demographic substep. Departures occur before
arrivals and remove proportional shares of **actual** within-age resident masses.
An arrival cannot finance a departure at that same boundary. Every cell, total
population and cumulative incoming/outgoing ledger is checked before boundary
mutation; infeasible removal or numerical overflow raises rather than clipping
or moving a deficit to another age/sex bin. Atomicity applies to each boundary,
not rollback of an entire multi-month projection. Resident masses are private to
the projector and no input profile is mutated.

Arrivals are uniform among within-year midpoint subcohorts; 100+ uses the existing
memoryless tail approximation. Start-half arrivals receive that substep's
mortality/fertility exposure; end-half arrivals do not. Start-half departures
receive none that substep, while end-half departures have already been exposed.
Existing age-boundary survival/fertility handling is retained. Source sex is a
statistical denominator, not gender or individual gestational capacity.

Tests use synthetic persons and validate accounting and numerical behavior, not
human-data fit, independent predictive validity, external migration mechanisms
or a whole-society model. No existing baseline/default is changed automatically.

```sh
python -m unittest tests.test_empirical_gross_migration tests.test_empirical_migration -v
```

## Month-specific annualized schedules

`GrossMigrationSchedule(start_date, flows)` supplies a detached, sealed sequence
of `GrossInternationalMigration` inputs. Pass it through the separate
`gross_migration_schedule=` keyword. It is mutually exclusive with both net and
fixed-gross forcing. No CLI surface or baseline/default changes are introduced.

```python
from institutional_lab.empirical_demography import GrossMigrationSchedule
from dataclasses import replace
# Reuse the illustrative scenario above for the first month only.
no_flows = {s: [0.] * 101 for s in ('male', 'female')}
quiet = GrossInternationalMigration(no_flows, no_flows,
    'Synthetic no-flow month', {'source': 'assumption', 'reference_period': 'second scenario month'})
schedule = GrossMigrationSchedule('2024-07-01', [scenario, quiet])
result = project_months(profile, months=2, gross_migration_schedule=schedule)
```

The explicit ISO `YYYY-MM-DD` start must match the projection start. The sequence
must contain exactly one flow for each requested month, up to 1200, with no
repetition, truncation or interpolation. A zero-month projection requires an
empty sequence. All flow types, payload seals and cumulative requested totals
are validated before the projection advances. Later mutations to a schedule's
nested flow arrays are detected; caller-owned original arrays/flows are detached.

Each entry remains **annualized persons/year**, not persons/month: 120 annualized
persons applied for one month requests 10 persons, not 120. During that month,
each of its k/12 demographic substeps applies annual persons/(2*k) at both
boundaries, retaining departures-before-arrivals and atomic boundary feasibility
checks. A month-boundary end-half belongs to the ending month's input; the next
start-half belongs to the next input. Months are equal 1/12-year intervals, **not
unequal Gregorian day lengths**. The start date anchors the scenario, not a daily
calendar integration scheme.

The gross report retains the full sealed schedule, requested totals summed as
each month's annualized flow divided by 12, and applied-minus-requested totals.
Monthly history includes that month's exact flow input and provenance plus
cumulative incoming/outgoing/net age-sex ledgers. Missing months are never filled
with inferred rates. Different pulses change resident exposure and therefore
can change modeled births/deaths, even with equal total requested migration.
Schedules remain explicit scenario assumptions, not measured time-varying gross
migration calibration, Census net-flow decomposition, or political mechanisms.
