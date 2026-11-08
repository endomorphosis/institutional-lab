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
