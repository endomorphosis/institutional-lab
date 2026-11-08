# Empirical society baseline increment

This increment supplies an empirically anchored U.S. national demographic,
household and economic baseline. It is **not a validated causal whole-society
model**, and it does not calibrate the earlier integrated engine's politics,
conflict, food, cultural or hypothetical inherited-behavior mechanisms.

## Run from the source checkout

```sh
python -m institutional_lab.empirical_society --output runs/empirical-baseline.json
python -m institutional_lab.empirical_society --household-closure --output runs/aggregate-closure.json
python -m institutional_lab.empirical_society --retrospective --output runs/retrospective.json
```

Defaults are 12 numerical months, 12 steps/year, 2024 demographic inputs and
previously observed migration reused as a constant scenario rate. Each numerical
month is 1/12 year, not actual calendar-day arithmetic. `--migration none`
preserves the v0.20 no-migration projection. `--no-pums` explicitly omits the
separately measured joint household profile. Data directories can be supplied
using `--demography-root` and `--data-root`; they are source-tree inputs, not
implicitly downloaded resources. Output must be outside input data directories.
The standalone module is the supported source entry point; no empirical-society subcommand is added to the restored legacy CLI.

## What is actually connected

1. **Demography and migration:** signed net international migration enters the
   demographic substep ledger. New mass survives and contributes exposure and
   births through the same demographic operator. Half-step timing and a supplied
   age/source-sex allocation are explicit. The default population-share allocation
   is an assumption, not an observed migrant-age distribution. Negative flows
   that would exceed available cohort mass fail instead of silently clipping.
2. **Published household marginals:** ACS type/size household counts, household
   resident population and group-quarters population are retained separately.
   The source ACS total is 340,110,990 versus the Census July population of
   340,110,988. Similar totals do not establish compatible weighting or periods.
3. **Measured household joint distribution:** 2024 ACS public-use housing
   microdata supply household-weighted reported size × family/nonfamily type ×
   adjusted-income bins. The 640 cells preserve the observed association instead
   of inventing size-income independence. Household weights are distinct from
   person weights; no individual households or person memberships are generated.
4. **Economics:** full-sample ACS income-bin proportions and civilian age-16+
   employment-status rates are anchored. A restricted lognormal income curve
   is fitted as an optional descriptive approximation. Employment remains an
   observed cross-section, not a labor-demand or wage transition model.
5. **Optional aggregate closure:** `--household-closure` scales household marginals
   with demographic population, and scales income category counts with household
   count. It separately scales the PUMS joint by household count without changing
   reported occupancy. This is static reweighting, not observed household
   formation, income mobility or a validated economic response.

## Important incompatibility retained

Forcing full-sample ACS household-count and person-population tables to agree
would require effective 7+ occupancy about **10.7567 for family households** and
**9.0854 for nonfamily households**. These are algebraic closure coefficients,
not observed physical occupancy estimates.

Direct PUMS household-weighted reported sizes instead give approximately
**7.80391 family** and **9.04219 nonfamily** for 7+ households. The nonfamily tail
has only 284 sample records and reported size is limited to documented public support 1–20; no precision
claim is made from a deterministic repeat. PUMS occupied-household weight is
132,737,145 versus published household count 132,737,146. But summing reported
persons × household weights gives **325,953,443 roster slots**, not the
**331,722,429 person-weighted household residents**. The **−5,768,986** discrepancy
is retained. The official PUMS verification controls confirm the person-weighted
total, so this is not silently treated as a missing file part.

Accordingly, a measured household-weighted joint exists, while a unique
person-weighted household microstructure and causal household transitions remain
unidentified. The runtime never increases reported household sizes to close the
person-population control.

## Unfavorable model checks remain visible

The income curve uses B19001 bins only. B19013 median and B19083 Gini are excluded
from its fit. Its median is about **$77,621** versus **$81,604** observed, and Gini
about **0.47906** versus **0.4809**. These are same-year cross-statistic checks,
not independent future validation. Despite the close Gini, the fitted under-$10k
share is only **1.199% versus 5.133% observed**. Negative incomes and the open
upper tail limit a positive lognormal approximation. Observed shares remain the
default; fitted distribution means/tails are not observations or calibrated
resource stocks. No confidence interval is inferred from survey estimate counts.

The July 2023→July 2024 retrospective comparison uses fixed calendar-2023 rates,
revised Vintage2024 starting population and a fixed assumed migration-age profile.
Prior-period migration persistence underestimates the endpoint by about 566,008;
using known target-period migration reduces that difference to about 73,855.
The latter uses outcome-period information and is a conditional reconstruction.
A simple prior absolute-population-change reference underestimates by 515,847,
so the prior-migration demographic case does **not** beat it. These extra simple
references were added after observing the A/B outputs and are labeled retrospective,
not preregistered. Discrepancies in births, deaths and endpoint stock are retained
and decomposed rather than absorbed into migration or tuned away.

## Provenance and verification

- `empirical/v21/README.md` and `manifest.json`: exact official sources, table
  cells, retained excerpt hashes, extraction contracts and units.
- `empirical/v21/pums/`: aggregated public-use evidence, official verification
  controls, source dictionary and reproduction script. The large original ZIP
  is not bundled; local derivative checks do not claim to re-extract that ZIP.
- `docs/EMPIRICAL_SOCIETY_PROTOCOL.md`: assessment choices and scientific gates.
- `validation/empirical_society/`: generated checks and discrepancy reports.

Hash verification establishes snapshot consistency, not a government signature.
Source margins of error are retained; covariance between estimates is not
fabricated. Numerical convergence is not empirical predictive uncertainty.

## Integration boundary and next gates

The full v0.19 integrated source and legacy CLI have now been restored alongside
these v0.20–v0.22 components. Historical component-only evidence and recovery
notes remain unchanged; those checks are not full-monorepo verification. Run
`make check` in the current source root for the aggregate validation workflow.
The independent [CPS labor component](../empirical/v22/README.md) adds monthly
E/U/N transitions but is not joined to ACS households or demographic age states.
It loses all reported aggregate 2024 benchmark comparisons. No empirical
component is coupled to the synthetic integrated society engine, and causal
whole-society validity remains false.

Next: reconcile physical/person-weighted household
state using appropriate person records and longitudinal evidence, calibrate
household/labor/income transitions, and connect dated cause-specific hazards and
resource units without double-counting. Institutional and conflict responses
require independent evidence and identification; these accounting links do not
justify causal regime rankings or inherited behavioral claims.

## Opt-in gross migration integration

The baseline now accepts `gross_migration=GrossInternationalMigration(...)` or
`gross_migration_schedule=GrossMigrationSchedule(...)`. Both require explicit
`migration_mode='none'`: default sourced net persistence is never silently
replaced. The two gross inputs are mutually exclusive. With neither supplied,
existing default/net behavior and report content remain unchanged.

The demographic operator retains its validated age/source-sex mass arrays,
mutation seals, fixed or month-specific annualized units, exact schedule length,
matching July 1 projection start, and departures-before-arrivals at each half-step.
The baseline propagates resulting births, deaths and final population into its
existing **optional** household and income closures. With closure disabled those
outputs remain absent. No extra household formation or income behavior is added.

The projection contains full input provenance and separate incoming/outgoing/net
ledgers. The baseline adds the canonical scenario payload hash and integration
status. Employment, observed household calibration and measured PUMS evidence are
unchanged. If enabled, the scaled PUMS joint uses the same final household-count
scaling as before; it is not a migrant-specific or person-weighted joint model.

### Strict JSON scenario input and CLI

Use `--gross-migration-scenario PATH` with **`--migration none`**. A gross scenario
cannot be combined with `--retrospective`; historical assessments stay unchanged.
Gross-scenario output must be a new file, cannot overwrite its input, and cannot
be inside demographic or v21 input directories. Existing non-scenario CLI behavior
is unchanged. The CLI hashes the exact same input bytes it parsed.

The versioned constructor-input schema is
`institutional-lab/society-gross-migration-input/v1`. A fixed scenario contains
exactly `schema`, `kind: "fixed"`, and `flow`. A schedule contains exactly `schema`,
`kind: "schedule"`, `start_date`, and ordered `flows`. Each flow contains exactly
`annual_incoming`, `annual_outgoing`, `allocation_basis`, and `provenance`.
Incoming/outgoing each require male/female arrays of 101 nonnegative finite annual
persons (ages 0–99 and 100+). Provenance requires source and reference_period strings;
optional observation dates follow the demographic metadata contract. Schedule
entries remain annualized persons/year, not persons per month, with exactly one
entry for each requested equal 1/12-year month. No repeat/truncation is allowed.

Duplicate JSON keys, unknown structural fields, nonfinite numbers and invalid
flow types are rejected. This input schema is deliberately distinct from the
sealed output `to_dict()` schemas: checksum/report fields are not accepted as
constructor inputs. Source provenance is an assertion, not authentication or
observed gross migration calibration. No gross flows are inferred from Census
net totals or ACS marginals.

```sh
python -m institutional_lab.empirical_society \
  --gross-migration-scenario examples/empirical_society/zero_net_gross_pulse.json \
  --migration none --household-closure \
  --output runs/society-gross-pulse.json
```

The example supplies synthetic annualized 12,000 female-age-25 arrivals and 12,000
male-age-80 departures in each of the first six months, followed by six zero-flow
months. Thus total arrivals and departures are each 6,000 and net migration is zero.
Against a no-migration projection with the same retained demographic inputs,
12-month configuration and optional closure:

| Modeled difference | Gross pulse minus no migration |
|---|---:|
| Births | +402.669 |
| Deaths | −250.330 |
| Final population | +652.999 |
| Algebraically scaled households | +254.850 |

The compact retained contrast is
`validation/empirical_society_gross/synthetic_contrast.json`. These fractional
expected-mass effects demonstrate composition changing resident fertility and
mortality exposure despite zero net migration. Household/income closure responds
**only to resulting population mass**, not directly to migrant age-specific
household size, household formation, employment or income selection. Fixed income
shares are rescaled, not shifted through income mobility. This is not observed
migrant composition, physical-household reconstruction, causal economics,
political motive calibration or whole-society validation.

```sh
python -m unittest tests.test_empirical_society_gross -v
```
